//! Proba lui Î14 în Rust (runda a unsprezecea, partea 3): `pachet_kronos::bpe::antreneaza` față de
//! `module/tokenizer_bpe.antreneaza_din_frecvente` (Kronos `df6b791`): varianta (a) — frecvențe reale, bucățile atinse în
//! ordine crescătoare — față de funcția Kronos cu `sorted(unde.pop(…))`; varianta (b) — frecvențe întregi — față de
//! funcția Kronos neschimbată. Tabelele se refac aici cu același generator ca `../proba/valori_bpe.py`
//! (`random.Random(1411)`, `pyrandom`); `tests/aur/bpe/valori.txt` are sumele lipirilor scoase din Python.

use pachet_kronos::bpe::{self, Reguli};
use pachet_kronos::pyrandom::PyRandom;
use pachet_kronos::sha256::sha256_hex;

#[test]
fn lipirile_ca_la_kronos_in_ambele_variante() {
    let aur = std::fs::read_to_string(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/bpe/valori.txt")).unwrap();
    let mut asteptat = aur.lines();
    let mut r = PyRandom::new(1411);
    let (mut n, mut diferite_in_python) = (0, 0);
    for (reguli, nume, litere, cazuri, fixe) in [
        (Reguli::Gpt2, "gpt2", "abcde ", 200, 0),
        (Reguli::Ws, "ws", "ab1 2", 40, 1100),
        (Reguli::Cod, "cod", "ab \t", 40, 21),
    ] {
        let lit: Vec<char> = litere.chars().collect();
        for caz in 0..cazuri {
            let mut bucati = std::collections::BTreeSet::new();
            let k = r.randint(50, 400).unwrap();
            for _ in 0..k {
                let l = r.randint(2, 9).unwrap();
                let w: String = (0..l).map(|_| lit[r.choice(lit.len())]).collect();
                bucati.insert(w);
            }
            let mut greutati = Vec::new();
            for _ in 0..3 {
                let a = r.randint(1, 40).unwrap() as f64;
                let b = r.randint(1_000_000, 100_000_000).unwrap() as f64;
                greutati.push(a / b * 1e9);
            }
            let mut reale: Vec<(String, f64)> = Vec::new();
            for w in &bucati {
                let mut v = 0.0;
                for g in &greutati {
                    v += r.randint(1, 50).unwrap() as f64 * g;
                }
                reale.push((w.clone(), v));
            }
            let intregi: Vec<(String, i64)> = bucati.iter().map(|w| (w.clone(), r.randint(1, 50).unwrap())).collect();
            let marime = (256 + 1 + fixe + r.randint(20, 120).unwrap()) as usize;
            let a = bpe::antreneaza(&reale, marime, 1, reguli).unwrap();
            let b = bpe::antreneaza(&intregi, marime, 1, reguli).unwrap();
            for (fel, v) in [("reale", &a), ("intregi", &b)] {
                let linie = asteptat.next().unwrap();
                let c: Vec<&str> = linie.split(' ').collect();
                assert_eq!((c[0], c[1].parse::<usize>().unwrap(), c[2]), (nume, caz, fel), "ordinea cazurilor");
                assert_eq!(c[3].parse::<usize>().unwrap(), marime, "{} {}", nume, caz);
                assert_eq!(c[4].parse::<usize>().unwrap(), v.len(), "{} {} {}: câte lipiri", nume, caz, fel);
                assert_eq!(c[5], sha256_hex(bpe::text_imbinari(v).as_bytes()), "{} {} {}", nume, caz, fel);
                if c[6] == "0" {
                    diferite_in_python += 1;
                }
                n += 1;
            }
        }
    }
    assert!(asteptat.next().is_none());
    assert_eq!((n, diferite_in_python), (560, 13));
}

#[test]
fn lipirile_fixe() {
    let n = bpe::imbinari_numere();
    assert_eq!((n.len(), n[0], n[99], n[100], n[1099]), (1100, (48, 48), (57, 57), (256, 48), (355, 57)));
    let s = bpe::imbinari_spatii();
    assert_eq!((s.len(), s[0], s[1], s[14], s[15], s[16], s[21]), (22, (32, 32), (256, 32), (269, 32), (9, 9), (271, 9), (276, 9)));
    assert!(bpe::antreneaza::<i64>(&[], 256 + 1 + 1099, 1, Reguli::Ws).is_err());
    let v = bpe::antreneaza(&[(String::from("aaab"), 3i64), (String::from("ab"), 5)], 256 + 1 + 3, 1, Reguli::Gpt2).unwrap();
    assert_eq!(v, vec![(97, 98), (97, 97), (257, 256)]); // (a,b)=8; apoi (a,a)=3 și (a,256)=3: egalitate → perechea mai mică
}
