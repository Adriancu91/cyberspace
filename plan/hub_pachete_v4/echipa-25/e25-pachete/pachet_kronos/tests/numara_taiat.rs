//! Runda a treisprezecea: `numara_taiat` (tabelul tăiat `MEMNUMv2` direct din pachet, fără felii).
//! Proba: același fișier la octet ca `numarari::uneste` (crate-ul lui e25-memoria) peste feliile lui `numara`
//! (care, în runda a douăsprezecea, au ieșit identice cu `numara` a lui Kronos), pentru mai multe tăieri, margini,
//! bugete (1 interval … câte un simbol pe interval) și mărimi de citire.

use std::path::{Path, PathBuf};

use pachet_kronos::bucati;
use pachet_kronos::kfe1::Ferestre;
use pachet_kronos::numara::{self, Param, Vederi};
use pachet_kronos::numara_taiat::{self, InMemorie, Taieri};

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn caz(pachet: &str, sir: &str) -> (Vec<i64>, u64, Vec<u16>) {
    let pi = aur().join("pachet_intreg");
    let fe = Ferestre::citeste(&std::fs::read(pi.join("pachete").join(pachet).join("ferestre.bin")).unwrap()).unwrap();
    let d = pi.join("bucati").join(sir);
    let ix = bucati::citeste_index(&std::fs::read(d.join("index.json")).unwrap()).unwrap();
    let mut s = Vec::new();
    for b in &ix.bucati {
        for x in bucati::simboluri(&std::fs::read(d.join(&b.fisier)).unwrap(), ix.tip).unwrap() {
            s.push(x as u16);
        }
    }
    (fe.inceputuri.clone(), (fe.context + fe.k) as u64, s)
}

const CAZURI: [(&str, &str); 6] = [("s219_10", "w2conv"), ("s219_12_5", "w2conv"), ("s219_50", "w2conv"),
    ("amestec", "w2_amestec_be12"), ("natural", "w2_amestec_be12"), ("uniform", "w2_amestec_be12")];

const TAIERI: [&str; 12] = ["-", "s3", "t", "s3,t", "s2,t", "p8", "s3,p8,t", "s1,p2", "s4,p1,t", "p8,m", "s3,p4,t,m", "m"];

fn ale_lor(t: Taieri) -> numarari::Taieri {
    numarari::Taieri { singur_de_la: t.singur_de_la, primele: t.primele, trepte: t.trepte, masa: t.masa }
}

/// Tabelul prin felii (`numara::felii` + `numarari::uneste`).
fn prin_felii(s: &[u16], ved: &Vederi, p: Param, t: Taieri, poz: u64) -> Vec<u8> {
    let f = numara::felii(s, ved, p, poz).unwrap();
    let mut surse: Vec<&[u8]> = f.iter().map(|x| &x.octeti[..]).collect();
    numarari::uneste(&mut surse, ale_lor(t)).unwrap()
}

/// Tabelul direct, tăiat (`numara_taiat`).
fn direct(s: &[u16], ved: &Vederi, p: Param, t: Taieri, buget: u64, bucata: usize) -> (Vec<u8>, numara_taiat::Rezultat) {
    let mut m = InMemorie::default();
    let mut sir: &[u16] = s;
    let r = numara_taiat::numara_taiat(&mut sir, s.len() as u64, ved, p, t, buget, bucata, &mut m).unwrap();
    let f = numara_taiat::lipeste(&r, &m).unwrap();
    assert_eq!(f.len() as u64, r.octeti_fisier());
    (f, r)
}

#[test]
fn trepte_ca_la_e25_memoria() {
    assert_eq!(numara_taiat::TREPTE[..], numarari::v2::TREPTE[..]);
    for n in (1u32..100_000).chain([1 << 20, 3_000_000, 31_000_000, 40_000_000, u32::MAX]) {
        assert_eq!(numara_taiat::cod_treapta(n), numarari::v2::cod_treapta(n), "n = {}", n);
    }
}

#[test]
fn regula_din_text() {
    assert_eq!(Taieri::din_text("s3,p8,t").unwrap(), Taieri { singur_de_la: 3, primele: 8, trepte: true, masa: false });
    assert!(Taieri::din_text("p8,m").unwrap().masa);
    assert_eq!(Taieri::din_text("-").unwrap(), Taieri::default());
    for rau in ["s5", "s0", "p0", "x", "t2", "s", ""] {
        assert!(Taieri::din_text(rau).is_err(), "„{}” trebuia refuzat", rau);
    }
}

#[test]
fn ca_unirea_feliilor_pe_pachetele_uneltei_kronos() {
    for (pachet, sir) in CAZURI {
        let (inc, l, s) = caz(pachet, sir);
        let ved = Vederi::noi(&inc, l).unwrap();
        for margine in [0u64, numara::MARGINE_S229] {
            let p = Param { v: 16384, k: 4, margine };
            for tt in TAIERI {
                let t = Taieri::din_text(tt).unwrap();
                let asteptat = prin_felii(&s, &ved, p, t, 64);
                numarari::Tabel2::deschide_verificat(&asteptat).unwrap();
                for (buget, bucata) in [(u64::MAX, 1 << 16), (1000, 7), (1, 1), (50, 333)] {
                    let (f, r) = direct(&s, &ved, p, t, buget, bucata);
                    assert!(f == asteptat, "{} margine {} tăierea {} buget {}: diferă", pachet, margine, tt, buget);
                    if buget == 1 {
                        assert!(r.intervale.len() > 100, "{}: {} intervale", pachet, r.intervale.len());
                    }
                }
            }
        }
    }
}

/// Un șir mic cu multe repetări (vocabular 12) și ferestre care se suprapun: aici „văzut o dată” și „primele” taie mult.
fn sintetic(n: usize, seed: u64) -> (Vec<u16>, Vec<i64>) {
    let mut x = seed;
    let mut r = || {
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        x
    };
    let mut s = Vec::with_capacity(n);
    for _ in 0..n {
        let a = r() % 100;
        // repartiție înclinată: 0 e foarte des, 11 rar
        s.push(match a { 0..=29 => 0, 30..=49 => 1, 50..=64 => 2, 65..=74 => 3, 75..=81 => 4, 82..=87 => 5,
            88..=91 => 6, 92..=94 => 7, 95..=96 => 8, 97 => 9, 98 => 10, _ => 11 });
    }
    let inc: Vec<i64> = (0..n / 6).map(|_| (r() % (n as u64 - 30)) as i64).collect();
    (s, inc)
}

#[test]
fn ca_unirea_feliilor_pe_siruri_sintetice() {
    for (n, seed, l) in [(3000usize, 1u64, 16u64), (20_000, 7, 30), (500, 3, 5)] {
        let (s, inc) = sintetic(n, seed);
        let ved = Vederi::noi(&inc, l).unwrap();
        for k in 1..=4usize {
            for margine in [0u64, 13] {
                let p = Param { v: 12, k, margine };
                for tt in TAIERI {
                    let t = Taieri::din_text(tt).unwrap();
                    if t.singur_de_la > k as u32 {
                        continue;
                    }
                    let asteptat = prin_felii(&s, &ved, p, t, 997);
                    for (buget, bucata) in [(u64::MAX, 4096), (n as u64 / 3, 100), (1, 3)] {
                        let (f, _) = direct(&s, &ved, p, t, buget, bucata);
                        assert!(f == asteptat, "n {} k {} margine {} tăierea {} buget {}: diferă", n, k, margine, tt, buget);
                    }
                }
            }
        }
    }
}

#[test]
fn fara_ferestre_si_simbol_prea_mare() {
    let s: Vec<u16> = (0..100).map(|i| (i % 7) as u16).collect();
    let ved = Vederi::noi(&[], 10).unwrap();
    let p = Param { v: 7, k: 4, margine: 0 };
    let asteptat = prin_felii(&s, &ved, p, Taieri::default(), 10);
    let (f, r) = direct(&s, &ved, p, Taieri::default(), 5, 10);
    assert!(f == asteptat);
    assert_eq!(r.n, 0);
    // un simbol ≥ V e refuzat, nu numărat
    let ved = Vederi::noi(&[0, 50], 10).unwrap();
    let mut m = InMemorie::default();
    let mut sir: &[u16] = &s;
    assert!(numara_taiat::numara_taiat(&mut sir, 100, &ved, Param { v: 6, k: 4, margine: 0 }, Taieri::default(), 9, 8, &mut m).is_err());
}

#[test]
fn programul_scrie_acelasi_fisier() {
    // `numara_pachet --taiat` pe un pachet al uneltei Kronos, cu un buget mic (multe intervale), față de unirea feliilor
    let pi = aur().join("pachet_intreg");
    let out = std::env::temp_dir().join(format!("numara_taiat_prog_{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&out);
    let st = std::process::Command::new(env!("CARGO_BIN_EXE_numara_pachet"))
        .args(["--pachet", pi.join("pachete/natural").to_str().unwrap(), "--sir",
               pi.join("bucati/w2_amestec_be12").to_str().unwrap(), "--iesire", out.to_str().unwrap(),
               "--taiat", "s3,p8,t", "--ram-mb", "1", "--margine-s229"])
        .output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    let (inc, l, s) = caz("natural", "w2_amestec_be12");
    let ved = Vederi::noi(&inc, l).unwrap();
    let p = Param { v: 16384, k: 4, margine: numara::MARGINE_S229 };
    let asteptat = prin_felii(&s, &ved, p, Taieri::din_text("s3,p8,t").unwrap(), 100);
    let scris = std::fs::read(out.join("tabel.memnum2")).unwrap();
    assert!(scris == asteptat);
    let m = std::fs::read_to_string(out.join("manifest.json")).unwrap();
    assert!(m.contains("\"regula\": \"s3,p8,t\""));
    // nu rămân fișiere temporare
    let rest: Vec<_> = std::fs::read_dir(&out).unwrap().map(|e| e.unwrap().file_name().into_string().unwrap()).collect();
    assert_eq!(rest.len(), 2, "{:?}", rest);
    std::fs::remove_dir_all(&out).unwrap();
}
