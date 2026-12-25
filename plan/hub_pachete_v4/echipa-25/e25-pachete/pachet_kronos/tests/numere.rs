//! Proba de aur a verigii 4 (runda a patra): textul cu numere din crate (`numere::text_numere`) are aceeași mărime și
//! același SHA-256 ca textul scris de unealta lui Kronos `unelte/numere_ws.py` (Python 3.12.3), pe toate cazurile din
//! `tests/aur/numere.txt` (scos cu `tests/aur/valori_numere.py`). Cazul de 260 MB (cel real, sămânța 0) rulează doar
//! cu `cargo test --release -- --ignored`.

use pachet_kronos::numere;
use pachet_kronos::sha256::Sha256;

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{:02x}", x)).collect()
}

fn cazuri() -> Vec<(u64, i128, usize, String)> {
    let t = include_str!("aur/numere.txt");
    t.lines()
        .filter(|l| !l.starts_with('#') && !l.trim().is_empty())
        .map(|l| {
            let p: Vec<&str> = l.split_whitespace().collect();
            (p[0].parse().unwrap(), p[1].parse().unwrap(), p[2].parse().unwrap(), p[3].to_string())
        })
        .collect()
}

fn verifica(octeti: u64, samanta: i128, marime: usize, suma: &str) {
    let t = numere::text_numere(octeti, samanta);
    let mut h = Sha256::new();
    h.actualizeaza(t.as_bytes());
    assert_eq!((t.len(), hex(&h.termina())), (marime, suma.to_string()), "octeti={} samanta={}", octeti, samanta);
}

#[test]
fn numere_identice_cu_python() {
    let c = cazuri();
    assert!(c.len() >= 9);
    for (octeti, samanta, marime, suma) in c.iter().filter(|c| c.0 <= 10_000_000) {
        verifica(*octeti, *samanta, *marime, suma);
    }
}

#[test]
#[ignore]
fn numere_260_mb_identice_cu_python() {
    let c = cazuri();
    let mare: Vec<_> = c.iter().filter(|c| c.0 == numere::NUMERE_OCTETI).collect();
    assert_eq!(mare.len(), 1, "cazul de 260 MB lipsește din numere.txt");
    let (octeti, samanta, marime, suma) = mare[0];
    verifica(*octeti, *samanta, *marime, suma);
}

#[test]
fn bucati_mici() {
    assert_eq!(numere::in_litere_ro(21), "douăzeci și unu");
    assert_eq!(numere::in_litere_ro(345), "trei sute patruzeci și cinci");
    assert_eq!(numere::in_litere_ro(200), "două sute");
    assert_eq!(numere::in_litere_ro(0), "zero");
    assert_eq!(numere::in_litere_en(345), "three hundred forty-five");
    assert_eq!(numere::in_litere_en(100), "one hundred");
    assert_eq!(numere::ordinal_en(112), "112th");
    assert_eq!(numere::ordinal_en(21), "21st");
    assert_eq!(numere::cu_de(101, "mere"), "101 mere");
    assert_eq!(numere::cu_de(120, "mere"), "120 de mere");
    assert_eq!(numere::mii_ro(12345678), "12.345.678");
    assert_eq!(numere::capitalize("șase"), "Șase");
    let z = numere::Zi::din_1900(51_000);
    assert_eq!(z.iso(), "2039-08-20");
}
