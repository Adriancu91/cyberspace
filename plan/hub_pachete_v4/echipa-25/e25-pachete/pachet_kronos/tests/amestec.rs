//! Proba de aur a verigii 5 (runda a patra): amestecul W2 din crate (`amestec::scrie_amestecul`) are același
//! `antrenare.txt` și același `info.json` (SHA-256) ca unealta lui Kronos `unelte/pregateste_amestec_ws.py`, pe cele
//! 3 cazuri din `tests/aur/amestec/` (scoase cu `tests/aur/proba_aur_4.py`, Python 3.12.3). Plus `inceputul` pe toate
//! tăieturile a trei texte mici și `round(x, 4)` pe 3.012 valori.
//!
//! Fișierul de numere nu e în hub (260 MB): îl dă `numere::text_numere` (veriga 4, dovedită în `tests/numere.rs`).
//! Amestecul citește doar începutul lui, deci aici se dă primul 1.000.000 de octeți (verificat: mai mult decât cere
//! oricare caz); `toata_sursa` iese la fel, fiindcă și fișierul întreg e mai mare decât ce se ia.

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use pachet_kronos::amestec;
use pachet_kronos::numere;
use pachet_kronos::pyjson;
use pachet_kronos::sha256::Sha256;

fn sha(b: &[u8]) -> String {
    let mut h = Sha256::new();
    h.actualizeaza(b);
    h.termina().iter().map(|x| format!("{:02x}", x)).collect()
}

fn aur() -> &'static Path {
    Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/amestec"))
}

#[test]
fn amestecul_identic_cu_python() {
    let sume = fs::read_to_string(aur().join("sume.txt")).unwrap();
    let mut linii = sume.lines();
    let antet: Vec<&str> = linii.next().unwrap().split_whitespace().collect();
    // fișierul de numere al unealtei = cel din veriga 4 (260.001.094 octeți, aceeași sumă ca în tests/aur/numere.txt)
    assert_eq!(antet[1..], ["numere", "260001094", "263097d3dd98c71e50289a1421efcf54bd6bb27ac6b96a527da3ddf4e035a8a4"]);
    let numere_inceput = numere::text_numere(1_000_000, 0).into_bytes();
    let mut cate = 0;
    for l in linii {
        let p: Vec<&str> = l.split_whitespace().collect();
        let (caz, marime, s_antrenare, s_info) = (p[0], p[1].parse::<usize>().unwrap(), p[2], p[3]);
        let dosar = aur().join(caz);
        let mut fisiere: BTreeMap<String, Vec<u8>> = BTreeMap::new();
        for (_, _, sursa, _) in amestec::AMESTEC.iter() {
            if *sursa == "numere" {
                continue;
            }
            if let Ok(b) = fs::read(dosar.join(sursa.replace('/', "_"))) {
                fisiere.insert(amestec::cale_sursa(sursa), b);
            }
        }
        fisiere.insert(amestec::cale_sursa("numere"), numere_inceput.clone());
        let a = amestec::scrie_amestecul(&|c: &str| fisiere.get(c).cloned()).unwrap();
        assert_eq!(a.antrenare.len(), marime, "{}", caz);
        assert_eq!(sha(&a.antrenare), s_antrenare, "{}: antrenare.txt", caz);
        let info_py = fs::read_to_string(dosar.join("info.json")).unwrap();
        assert_eq!(a.info_json, info_py, "{}: info.json", caz);
        assert_eq!(sha(a.info_json.as_bytes()), s_info, "{}", caz);
        assert!(a.antrenare.len() < 900_000, "numerele date ca început ajung");
        cate += 1;
    }
    assert_eq!(cate, 3);
}

#[test]
fn inceputul_identic_cu_python() {
    let tabel = fs::read_to_string(aur().join("inceputul.txt")).unwrap();
    let mut cate = 0;
    for l in tabel.lines() {
        let p: Vec<&str> = l.split_whitespace().collect();
        let text = fs::read(aur().join(format!("inceput_{}.txt", p[0]))).unwrap();
        let octeti: usize = p[1].parse().unwrap();
        assert_eq!(amestec::inceputul(&text, octeti).len(), p[2].parse::<usize>().unwrap(), "{} {}", p[0], octeti);
        cate += 1;
    }
    assert!(cate > 500);
}

#[test]
fn round_identic_cu_python() {
    let tabel = fs::read_to_string(aur().join("round.txt")).unwrap();
    let mut cate = 0;
    for l in tabel.lines() {
        let (x, r) = l.split_once(' ').unwrap();
        let x: f64 = x.parse().unwrap();
        assert_eq!(pyjson::repr_f64(amestec::round_python(x, 4)), r, "round({}, 4)", x);
        cate += 1;
    }
    assert_eq!(cate, 3012);
}
