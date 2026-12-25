//! Proba de aur: pachetele scrise de crate față de cele scrise de unealta lui Kronos (`unelte/pachet_os.py`, rulată de
//! `../proba/proba_aur.py` cu PyTorch 2.14.1+cpu). Fiecare caz din `tests/aur/pachete/<caz>/caz.txt` are parametrii și
//! sumele SHA-256 ale fișierelor ieșite din unealtă; la cazurile mici sunt și fișierele întregi.

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::{format_md, sha256, tragere, Ferestre, Grupa, Parametri, Randuri, Tragere, GRUPE};

struct Caz {
    nume: String,
    p: Parametri,
    t: Tragere,
    sume: Vec<(String, String)>,
    intreg: bool,
}

fn din_hex(s: &str) -> f64 {
    let s = s.strip_prefix("0x").unwrap();
    let (m, e) = s.split_once('p').unwrap();
    let e: i64 = e.parse().unwrap();
    let (i, f) = m.split_once('.').unwrap_or((m, "0"));
    if i == "0" {
        return 0.0;
    }
    let mut f = String::from(f);
    while f.len() < 13 {
        f.push('0');
    }
    f64::from_bits((((e + 1023) as u64) << 52) | u64::from_str_radix(&f, 16).unwrap())
}

fn cazuri() -> Vec<(PathBuf, Caz)> {
    let radacina = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/pachete");
    let mut dosare: Vec<PathBuf> = fs::read_dir(&radacina).unwrap().map(|e| e.unwrap().path()).filter(|p| p.is_dir()).collect();
    dosare.sort();
    dosare
        .into_iter()
        .map(|d| {
            let text = fs::read_to_string(d.join("caz.txt")).unwrap();
            let mut v = std::collections::HashMap::new();
            let mut grupe = vec![Grupa::default(); GRUPE.len()];
            let mut sume = Vec::new();
            for l in text.lines() {
                let (cheie, rest) = l.split_once(' ').unwrap();
                match cheie {
                    "grupa" => {
                        let mut x = rest.split(' ');
                        let g = x.next().unwrap();
                        let i = GRUPE.iter().position(|n| *n == g).unwrap();
                        grupe[i].intervale = x.filter(|s| !s.is_empty()).map(|s| {
                            let (a, b) = s.split_once(':').unwrap();
                            (a.parse().unwrap(), b.parse().unwrap())
                        }).collect();
                    }
                    "sha256" => {
                        let (n, s) = rest.split_once(' ').unwrap();
                        sume.push((n.to_string(), s.to_string()));
                    }
                    _ => {
                        v.insert(cheie.to_string(), rest.to_string());
                    }
                }
            }
            let n = |k: &str| -> u64 { v[k].parse().unwrap() };
            let p = Parametri { samanta: n("samanta"), pasi: n("pasi"), adunare: n("adunare") as u32, lot: n("lot") as u32,
                                context: n("context") as u32, k: n("k") as u32 };
            let naturale: Vec<f64> = v["naturale"].split(',').map(din_hex).collect();
            let t = if v["amestec"] == "-" {
                Tragere::Uniform { simboluri_total: n("simboluri_total") }
            } else {
                let ponderi = tragere::citeste_amestec(&v["amestec"], &GRUPE, Some(&naturale)).unwrap();
                Tragere::PeGrupe { grupe, ponderi }
            };
            (d, Caz { nume: v["nume"].clone(), p, t, sume, intreg: v["intreg"] == "1" })
        })
        .collect()
}

fn suma(nume: &str, c: &Caz) -> String {
    c.sume.iter().find(|(n, _)| n == nume).unwrap().1.clone()
}

#[test]
fn ferestre_bin_identic_la_octet_cu_unealta() {
    let toate = cazuri();
    assert_eq!(toate.len(), 7);
    for (d, c) in &toate {
        let f = pachet_kronos::ferestre(&c.p, &c.t).unwrap();
        let b = f.scrie().unwrap();
        assert_eq!(sha256::sha256_hex(&b), suma("ferestre.bin", c), "cazul {}", c.nume);
        if c.intreg {
            assert_eq!(b, fs::read(d.join("ferestre.bin")).unwrap(), "cazul {}", c.nume);
        }
    }
}

#[test]
fn format_md_identic_la_octet_cu_unealta() {
    for (d, c) in &cazuri() {
        let b = format_md(Randuri::Linux);
        assert_eq!(sha256::sha256_hex(&b), suma("FORMAT.md", c), "cazul {}", c.nume);
        if c.intreg {
            assert_eq!(b, fs::read(d.join("FORMAT.md")).unwrap());
        }
    }
}

#[test]
fn format_md_ca_in_pachetele_reale_din_windows() {
    // Suma din hub `integrare/kronos/PACHET_OS.md` (toate pachetele: S160, S171, S174, S181), 1.262 de octeți.
    let b = format_md(Randuri::Windows);
    assert_eq!(b.len(), 1262);
    assert_eq!(sha256::sha256_hex(&b), "4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60");
}

#[test]
fn citirea_si_sumele_pachetelor_unealtei() {
    for (d, c) in cazuri().iter().filter(|(_, c)| c.intreg) {
        let fb = fs::read(d.join("ferestre.bin")).unwrap();
        let f = Ferestre::citeste(&fb).unwrap();
        assert_eq!(f.scrie().unwrap(), fb);
        pachet_kronos::verifica_ferestre(&f, Some(&c.p), Some(1_350_000_000)).unwrap();
        let fm = fs::read(d.join("FORMAT.md")).unwrap();
        let rj = fs::read(d.join("reteta.json")).unwrap();
        let ss = fs::read(d.join("SHA256SUMS")).unwrap();
        let rest = pachet_kronos::verifica_sume(&ss, &[("ferestre.bin", &fb), ("FORMAT.md", &fm), ("reteta.json", &rj)]).unwrap();
        assert!(rest.is_empty());
        // SHA256SUMS scris de crate din aceleași trei fișiere = cel al unealtei.
        let al_meu = pachet_kronos::sha256sums(&[("reteta.json", &rj), ("ferestre.bin", &fb), ("FORMAT.md", &fm)], Randuri::Linux);
        assert_eq!(al_meu, ss, "cazul {}", c.nume);
        // Un octet schimbat se vede.
        let mut stricat = fb.clone();
        let n = stricat.len();
        stricat[n - 1] ^= 1;
        assert!(pachet_kronos::verifica_sume(&ss, &[("ferestre.bin", &stricat)]).is_err());
    }
}
