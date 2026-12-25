//! Runda a paisprezecea: `aduna_pachet` pe perechi mici făcute aici, bune și stricate fiecare într-un fel.
//! Dosarul vechi = pachetul bun al lui `tests/noapte.rs` (modelul mic 2 × 32: „noaptea A”); pachetul întreg al lui „B” = același
//! dosar cu rețeta mutată pe 3 × 32 și un start de forma aceea, cu sumele refăcute; dosarul nou = doar cele 3 fișiere ale lui
//! Kronos (`reteta.json`, `start_f32.kgr`, `SHA256SUMS`). O pereche bună trebuie să dea exact pachetul întreg al lui B.

mod noapte_comun;

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};
use std::process::Command;

use noapte_comun::{citeste_json, pachet_bun, refa_sume, reteta_mica, start};
use pachet_kronos::pyjson;
use pachet_kronos::sha256::sha256_hex;

/// Sumele tuturor fișierelor dintr-un dosar (și ale subdosarelor, cu „/”).
fn sume(d: &Path) -> BTreeMap<String, String> {
    let mut m = BTreeMap::new();
    if !d.exists() {
        return m;
    }
    for e in std::fs::read_dir(d).unwrap() {
        let e = e.unwrap();
        let n = e.file_name().into_string().unwrap();
        if e.file_type().unwrap().is_dir() {
            for (k, v) in sume(&e.path()) {
                m.insert(format!("{}/{}", n, k), v);
            }
        } else {
            m.insert(n, sha256_hex(&std::fs::read(e.path()).unwrap()));
        }
    }
    m
}

struct Pereche {
    vechi: PathBuf,
    nou: PathBuf,
    /// Pachetul întreg al lui B (ce trebuie să iasă).
    intreg: PathBuf,
    iesire: PathBuf,
}

impl Drop for Pereche {
    fn drop(&mut self) {
        for d in [&self.vechi, &self.nou, &self.intreg, &self.iesire] {
            let _ = std::fs::remove_dir_all(d);
        }
    }
}

fn pereche(nume: &str) -> Pereche {
    let vechi = pachet_bun(&format!("aduna_vechi_{}", nume));
    let intreg = pachet_bun(&format!("aduna_intreg_{}", nume));
    let mut r = citeste_json(&intreg.join("reteta.json"));
    reteta_mica(&mut r, 3, 4, 32, None);
    std::fs::write(intreg.join("reteta.json"), pyjson::scrie(&r)).unwrap();
    std::fs::write(intreg.join("start_f32.kgr"), start(3, 4, 32, 16, 64, false)).unwrap();
    refa_sume(&intreg, &[]);
    let nou = std::env::temp_dir().join(format!("aduna_nou_{}_{}", std::process::id(), nume));
    let _ = std::fs::remove_dir_all(&nou);
    std::fs::create_dir_all(&nou).unwrap();
    for f in ["reteta.json", "start_f32.kgr", "SHA256SUMS"] {
        std::fs::copy(intreg.join(f), nou.join(f)).unwrap();
    }
    let iesire = std::env::temp_dir().join(format!("aduna_iesire_{}_{}", std::process::id(), nume));
    let _ = std::fs::remove_dir_all(&iesire);
    Pereche { vechi, nou, intreg, iesire }
}

fn ruleaza(p: &Pereche, extra: &[&str]) -> (i32, String) {
    let voc: &[&str] = if extra.contains(&"--vocabular") { &[] } else { &["--vocabular", "64"] };
    let o = Command::new(env!("CARGO_BIN_EXE_aduna_pachet")).arg(&p.vechi).arg(&p.nou).arg(&p.iesire).args(extra).args(voc).output().unwrap();
    (o.status.code().unwrap_or(-1), String::from_utf8_lossy(&o.stdout).into_owned())
}

#[test]
fn perechea_buna_da_pachetul_intreg_la_octet() {
    let p = pereche("bun");
    let (inainte_v, inainte_n) = (sume(&p.vechi), sume(&p.nou));
    let (c, out) = ruleaza(&p, &["--forma", "3x32"]);
    println!("{}", out);
    assert_eq!(c, 0, "{}", out);
    assert!(out.contains("BUN: 6 fișiere puse laolaltă, la octet"), "{}", out);
    assert!(out.contains("din cel vechi 3 (FORMAT.md, ferestre.bin, index.json)"), "{}", out);
    assert!(out.contains("rămân neatinse și nu intră: SHA256SUMS, reteta.json, start_f32.kgr"), "{}", out);
    // la octet: ieșirea = pachetul întreg al lui B (fiecare fișier comparat întreg, nu doar suma)
    let mut n = 0;
    for e in std::fs::read_dir(&p.intreg).unwrap() {
        let e = e.unwrap();
        assert_eq!(std::fs::read(e.path()).unwrap(), std::fs::read(p.iesire.join(e.file_name())).unwrap(), "{:?}", e.file_name());
        n += 1;
    }
    assert_eq!(n, 6);
    assert_eq!(sume(&p.iesire), sume(&p.intreg));
    assert_eq!((sume(&p.vechi), sume(&p.nou)), (inainte_v, inainte_n), "intrările nu se ating");
    // ieșirea trece și `verifica_noapte`
    let o = Command::new(env!("CARGO_BIN_EXE_verifica_noapte")).arg(&p.iesire).args(["--forma", "3x32", "--vocabular", "64"]).output().unwrap();
    assert_eq!(o.status.code(), Some(0), "{}", String::from_utf8_lossy(&o.stdout));
    // a doua oară, în aceeași ieșire: refuzat, nimic schimbat
    let dupa = sume(&p.iesire);
    let (c, out) = ruleaza(&p, &["--forma", "3x32"]);
    assert_eq!(c, 1, "{}", out);
    assert!(out.contains("există și nu e goală"), "{}", out);
    assert_eq!(sume(&p.iesire), dupa);
}

#[test]
fn perechi_bune_si_in_alte_forme() {
    // ieșirea există deja, goală
    let p = pereche("goala");
    std::fs::create_dir_all(&p.iesire).unwrap();
    let (c, out) = ruleaza(&p, &["--forma", "3x32"]);
    assert_eq!(c, 0, "{}", out);
    assert_eq!(sume(&p.iesire), sume(&p.intreg));
    // sumele scrise cu „ *” și FORMAT.md dat și de Kronos (același)
    let p = pereche("stea");
    let s = std::fs::read_to_string(p.nou.join("SHA256SUMS")).unwrap().replace("  ", " *");
    std::fs::write(p.nou.join("SHA256SUMS"), &s).unwrap();
    std::fs::copy(p.vechi.join("FORMAT.md"), p.nou.join("FORMAT.md")).unwrap();
    let (c, out) = ruleaza(&p, &["--forma", "3x32"]);
    assert_eq!(c, 0, "{}", out);
    assert!(out.contains("FORMAT.md: e și în dosarul vechi, la fel; îl iau din cel nou"), "{}", out);
    assert!(out.contains("din cel vechi 2 (ferestre.bin, index.json)"), "{}", out);
    assert_eq!(std::fs::read_to_string(p.iesire.join("SHA256SUMS")).unwrap(), s, "SHA256SUMS copiat neschimbat");
}

/// Fiecare stricare, cu argumentele în plus și bucata de text pe care trebuie s-o aibă un refuz.
#[test]
fn perechile_stricate_sunt_refuzate_fara_sa_scrie_nimic() {
    type Strica = fn(&Pereche) -> Vec<&'static str>;
    let forma: Vec<&str> = vec!["--forma", "3x32"];
    let cazuri: Vec<(&str, Strica, &str)> = vec![
        ("nou_fara_start", |p| {
            std::fs::remove_file(p.nou.join("start_f32.kgr")).unwrap();
            vec![]
        }, "dosarul nou nu are start_f32.kgr"),
        ("nou_fara_reteta", |p| {
            std::fs::remove_file(p.nou.join("reteta.json")).unwrap();
            vec![]
        }, "dosarul nou nu are reteta.json"),
        ("nou_fara_sume", |p| {
            std::fs::remove_file(p.nou.join("SHA256SUMS")).unwrap();
            vec![]
        }, "dosarul nou nu are SHA256SUMS"),
        ("sume_doar_ale_lui", |p| {
            // SHA256SUMS cu doar cele 2 fișiere ale lui Kronos (greșeala de care avertizează B-PORNIRE.md)
            let s: String = std::fs::read_to_string(p.nou.join("SHA256SUMS")).unwrap().lines()
                .filter(|l| l.ends_with("reteta.json") || l.ends_with("start_f32.kgr")).map(|l| format!("{}\n", l)).collect();
            std::fs::write(p.nou.join("SHA256SUMS"), s).unwrap();
            vec![]
        }, "ferestre.bin lipsește din SHA256SUMS"),
        ("vechi_ferestre_altele", |p| {
            let mut f = std::fs::read(p.vechi.join("ferestre.bin")).unwrap();
            let n = f.len();
            f[n - 1] ^= 1;
            std::fs::write(p.vechi.join("ferestre.bin"), f).unwrap();
            refa_sume(&p.vechi, &[]); // dosarul vechi e la el întreg, dar altul decât cel cerut
            vec![]
        }, "ferestre.bin: dosarul vechi are alt fișier"),
        ("vechi_stricat_fata_de_sumele_lui", |p| {
            let mut f = std::fs::read(p.vechi.join("ferestre.bin")).unwrap();
            let n = f.len();
            f[n - 1] ^= 1;
            std::fs::write(p.vechi.join("ferestre.bin"), f).unwrap();
            vec![]
        }, "ferestre.bin: dosarul vechi e stricat"),
        ("vechi_fara_index", |p| {
            std::fs::remove_file(p.vechi.join("index.json")).unwrap();
            vec![]
        }, "cere index.json, dar nu e nici în dosarul nou, nici în cel vechi"),
        ("nou_fisier_in_plus", |p| {
            std::fs::write(p.nou.join("Thumbs.db"), "pus de Windows").unwrap();
            vec![]
        }, "Thumbs.db e în dosarul nou, dar nu e în SHA256SUMS cel nou"),
        ("nou_subdosar", |p| {
            std::fs::create_dir(p.nou.join("vechi")).unwrap();
            vec![]
        }, "dosarul nou are subdosarul „vechi”"),
        ("start_nou_stricat", |p| {
            let mut f = std::fs::read(p.nou.join("start_f32.kgr")).unwrap();
            let n = f.len();
            f[n - 1] ^= 1;
            std::fs::write(p.nou.join("start_f32.kgr"), f).unwrap();
            vec![]
        }, "start_f32.kgr (dosarul nou): suma"),
        ("reteta_veche_cu_start_nou", |p| {
            // Kronos a pus rețeta veche (2 straturi) lângă startul nou (3), cu sumele refăcute
            std::fs::copy(p.vechi.join("reteta.json"), p.nou.join("reteta.json")).unwrap();
            let mut s = String::new();
            for f in ["FORMAT.md", "ferestre.bin", "index.json"] {
                s.push_str(&format!("{}  {}\n", sha256_hex(&std::fs::read(p.vechi.join(f)).unwrap()), f));
            }
            for f in ["reteta.json", "start_f32.kgr"] {
                s.push_str(&format!("{}  {}\n", sha256_hex(&std::fs::read(p.nou.join(f)).unwrap()), f));
            }
            std::fs::write(p.nou.join("SHA256SUMS"), s).unwrap();
            vec![]
        }, "modelul e 2 × 32, noaptea cere 3 × 32"),
        ("forma_implicita_16x768", |_| vec!["--forma-lipsa"], "noaptea cere 16 × 768"),
        ("iesire_nevida", |p| {
            std::fs::create_dir_all(&p.iesire).unwrap();
            std::fs::write(p.iesire.join("nota.txt"), "a mea").unwrap();
            vec![]
        }, "există și nu e goală"),
        ("iesire_in_vechi", |_| vec!["--iesire-in-vechi"], "e (sau stă în)"),
        ("acelasi_dosar", |_| vec!["--nou-e-vechi"], "dosarul vechi și cel nou sunt același dosar"),
        ("sume_stricate", |p| {
            let s = std::fs::read_to_string(p.nou.join("SHA256SUMS")).unwrap().replacen("  ", " ", 1);
            std::fs::write(p.nou.join("SHA256SUMS"), s).unwrap();
            vec![]
        }, "dosarul nou: SHA256SUMS: rând stricat"),
    ];
    for (nume, strica, asteptat) in cazuri {
        let mut p = pereche(nume);
        let mut extra = strica(&p);
        let mut args: Vec<&str> = forma.clone();
        if extra.first() == Some(&"--forma-lipsa") {
            args.clear();
            extra.clear();
        }
        if extra.first() == Some(&"--iesire-in-vechi") {
            p.iesire = p.vechi.join("B");
            extra.clear();
        }
        if extra.first() == Some(&"--nou-e-vechi") {
            p.nou = p.vechi.clone();
            extra.clear();
        }
        args.extend(extra);
        let (inainte_v, inainte_n, inainte_i) = (sume(&p.vechi), sume(&p.nou), sume(&p.iesire));
        let (c, out) = ruleaza(&p, &args);
        assert_eq!(c, 1, "{}: trebuia refuzat\n{}", nume, out);
        assert!(out.lines().any(|l| l.starts_with("  REFUZ") && l.contains(asteptat)), "{}: niciun refuz cu „{}”\n{}", nume, asteptat, out);
        assert!(out.contains("N-am scris nimic."), "{}: {}", nume, out);
        assert_eq!((sume(&p.vechi), sume(&p.nou), sume(&p.iesire)), (inainte_v, inainte_n, inainte_i), "{}: s-a schimbat ceva", nume);
        if nume != "iesire_nevida" {
            assert!(!p.iesire.exists(), "{}: ieșirea nu trebuia făcută", nume);
        }
    }
}

#[test]
fn dosare_care_nu_exista_si_folosirea() {
    let o = Command::new(env!("CARGO_BIN_EXE_aduna_pachet")).args(["/nu/exista/a", "/nu/exista/b", "/tmp/nu_conteaza_aduna"]).output().unwrap();
    assert_eq!(o.status.code(), Some(1));
    assert!(!Path::new("/tmp/nu_conteaza_aduna").exists());
    let o = Command::new(env!("CARGO_BIN_EXE_aduna_pachet")).arg("/doar/unul").output().unwrap();
    assert_eq!(o.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&o.stdout).contains("folosire: aduna_pachet"));
}
