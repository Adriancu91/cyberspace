//! Runda a paisprezecea (2): desfacerea zstd scrisă de noi (`pachet_kronos::zstd`, RFC 8878) față de cadrele făcute de
//! biblioteca de referință (zstd 1.6.0, prin `zstandard` 0.26.0; `proba/valori_zstd.py`): fiecare cadru dă originalul
//! (mărimea și SHA-256 din `tests/aur/zstd/zstd.tsv`); tăieturile și stricăciunile dau eroare, fără panică.

use std::path::{Path, PathBuf};

use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::zstd;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/zstd")
}

fn vectori() -> Vec<(String, Vec<u8>, usize, String)> {
    std::fs::read_to_string(aur().join("zstd.tsv")).unwrap().lines().map(|l| {
        let c: Vec<&str> = l.split('\t').collect();
        (c[0].to_string(), std::fs::read(aur().join(format!("{}.zst", c[0]))).unwrap(), c[1].parse().unwrap(), c[2].to_string())
    }).collect()
}

#[test]
fn xxh64_vectori_publici() {
    // din specificația / depozitul public xxHash: XXH64 al șirului gol, sămânța 0
    assert_eq!(zstd::xxh64(b"", 0), 0xEF46_DB37_51D8_E999);
}

#[test]
fn cadrele_bibliotecii_de_referinta() {
    let v = vectori();
    assert_eq!(v.len(), 14);
    for (n, c, m, s) in &v {
        let o = zstd::desface(c).unwrap_or_else(|e| panic!("{}: {}", n, e));
        assert_eq!((o.len(), sha256_hex(&o)), (*m, s.clone()), "{}", n);
    }
}

#[test]
fn taieturile_si_stricaciunile() {
    for (n, c, _, s) in vectori() {
        // orice tăietură: eroare (cadrul nu se mai termină)
        let pasi = (c.len() / 97).max(1);
        for k in (0..c.len()).step_by(pasi) {
            assert!(zstd::desface(&c[..k]).is_err(), "{}: tăiat la {} trebuia refuzat", n, k);
        }
        // un octet schimbat: niciodată panică; la cadrele cu sumă, niciodată alt text primit
        let cu_suma = c.len() > 5 && c[4] & 4 != 0;
        for k in (4..c.len()).step_by(pasi) {
            let mut x = c.clone();
            x[k] ^= 0x5a;
            if let Ok(o) = zstd::desface(&x) {
                if cu_suma && !n.starts_with("doua_cadre") {
                    assert_eq!(sha256_hex(&o), s, "{}: octetul {} schimbat, primit alt text", n, k);
                }
            }
        }
    }
    assert!(zstd::desface(b"").is_err());
    assert!(zstd::desface(b"PAR1").is_err());
}
