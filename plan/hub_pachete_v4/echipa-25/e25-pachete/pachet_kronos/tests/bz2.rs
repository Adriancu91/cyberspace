//! Proba dezarhivării bzip2 (runda a zecea): ieșirea identică la octet cu `bzcat` (bzip2 1.0.8) pe vectorii din
//! `tests/aur/bz2/` (făcuți de `../proba/vectori_bz2.sh`) și pe fluxurile Wikipedia din `tests/aur/wikitext/`;
//! arhivele stricate trebuie refuzate.

use pachet_kronos::bz2::{self, Eroare};
use pachet_kronos::sha256::sha256_hex;
use std::fs;
use std::path::Path;

fn aur() -> &'static Path {
    Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur"))
}

#[test]
fn vectorii_ca_bzcat() {
    let v = fs::read_to_string(aur().join("bz2/vectori.txt")).unwrap();
    let mut n = 0;
    for r in v.lines() {
        let c: Vec<&str> = r.split(' ').collect();
        let a = fs::read(aur().join(format!("bz2/{}.bz2", c[0]))).unwrap();
        let o = bz2::dezarhiveaza(&a).unwrap_or_else(|e| panic!("{}: {:?}", c[0], e));
        assert_eq!(o.len().to_string(), c[1], "{}", c[0]);
        assert_eq!(sha256_hex(&o), c[2], "{}", c[0]);
        n += 1;
    }
    assert_eq!(n, 14);
}

#[test]
fn fluxurile_wikipedia_ca_bzcat() {
    // mărimea și SHA-256 ale ieșirii lui `bzcat` pe fiecare flux (PROVENIENTA.md)
    for (f, l, s) in [
        ("s_721546425", 423_242usize, include_str!("aur/wikitext/s_721546425.sha256")),
        ("s_859237686", 996_874, include_str!("aur/wikitext/s_859237686.sha256")),
    ] {
        let a = fs::read(aur().join(format!("wikitext/{}.bz2", f))).unwrap();
        let o = bz2::dezarhiveaza(&a).unwrap();
        assert_eq!(o.len(), l, "{}", f);
        assert_eq!(sha256_hex(&o), s.trim(), "{}", f);
    }
}

#[test]
fn bloc_cu_bloc_ca_toata_odata() {
    let a = fs::read(aur().join("bz2/x_lipite.bz2")).unwrap();
    let mut d = bz2::Decodor::nou(bz2::Felie::noua(&a));
    let mut o = Vec::new();
    let mut k = 0;
    while d.bloc_urmator(&mut o).unwrap() {
        k += 1;
    }
    assert_eq!(o, bz2::dezarhiveaza(&a).unwrap());
    assert_eq!((d.fluxuri, d.blocuri, k), (3, 5, 5)); // unu (1 bloc), gol (0), text la nivelul 1 (4 blocuri)
}

#[test]
fn stricate_refuzate() {
    let a = fs::read(aur().join("bz2/x_text_9.bz2")).unwrap();
    // CRC-ul blocului (octeții 10–13, imediat după semnătura de 6 octeți)
    let mut b = a.clone();
    b[11] ^= 0x01;
    assert_eq!(bz2::dezarhiveaza(&b), Err(Eroare::CrcBloc(0)));
    // un octet din mijlocul datelor: orice eroare, dar nu ieșire
    let mut n_err = 0;
    for p in [200usize, 5_000, 15_000, 21_000] {
        let mut b = a.clone();
        b[p] ^= 0x10;
        if bz2::dezarhiveaza(&b).is_err() {
            n_err += 1;
        }
    }
    assert_eq!(n_err, 4);
    // tăiată
    assert_eq!(bz2::dezarhiveaza(&a[..a.len() - 3]), Err(Eroare::Scurt));
    // antet greșit, coadă după flux
    assert_eq!(bz2::dezarhiveaza(b"BZx9"), Err(Eroare::Antet));
    let mut c = a.clone();
    c.extend_from_slice(b"gunoi");
    assert_eq!(bz2::dezarhiveaza(&c), Err(Eroare::Coada));
}

#[test]
fn crc_ca_bzip2() {
    // CRC-ul unui bloc e scris în arhivă: blocul unic al lui x_unu ("a")
    let a = fs::read(aur().join("bz2/x_unu.bz2")).unwrap();
    let crc = u32::from_be_bytes([a[10], a[11], a[12], a[13]]);
    assert_eq!(bz2::crc32(b"a"), crc);
}
