//! Părțile care trebuie să scrie exact ca Python 3.12, față de valorile scoase din Python (`tests/aur/python.txt`,
//! făcut de `../proba/valori_python.py`): `repr` și `format(x, "g")` pe numere reale, `json.dumps(…, ensure_ascii=False,
//! indent=1)` pe texte și structuri, `random.Random(samanta)` (`getrandbits`, `randint`, `sample`).

use std::fs;
use std::path::Path;

use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::pyrandom::PyRandom;

fn randuri() -> Vec<String> {
    let t = fs::read_to_string(Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/python.txt")).unwrap();
    assert!(t.starts_with("# Python 3.12"));
    t.lines().skip(1).map(String::from).collect()
}

fn real(h: &str) -> f64 {
    let b: Vec<u8> = (0..8).map(|i| u8::from_str_radix(&h[2 * i..2 * i + 2], 16).unwrap()).collect();
    f64::from_le_bytes(b.try_into().unwrap())
}

fn din_hex(h: &str) -> String {
    let b: Vec<u8> = (0..h.len() / 2).map(|i| u8::from_str_radix(&h[2 * i..2 * i + 2], 16).unwrap()).collect();
    String::from_utf8(b).unwrap()
}

#[test]
fn repr_si_g_ca_python() {
    let (mut n_repr, mut n_g) = (0, 0);
    for r in randuri() {
        let mut p = r.splitn(3, ' ');
        let (fel, h, asteptat) = (p.next().unwrap(), p.next().unwrap(), p.next().unwrap());
        match fel {
            "repr" => {
                assert_eq!(pyjson::repr_f64(real(h)), asteptat, "repr {}", h);
                n_repr += 1;
            }
            "g" => {
                assert_eq!(pyjson::format_g(real(h)), asteptat, "g {}", h);
                n_g += 1;
            }
            _ => {}
        }
    }
    assert!(n_repr > 900 && n_g > 900, "{} {}", n_repr, n_g);
}

#[test]
fn json_dumps_ca_python() {
    let mut n = 0;
    for r in randuri() {
        let mut p = r.splitn(3, ' ');
        let (fel, a, b) = (p.next().unwrap(), p.next().unwrap_or(""), p.next().unwrap_or(""));
        match fel {
            "text" => {
                let mut out = String::new();
                pyjson::text(&din_hex(a), &mut out);
                assert_eq!(out, din_hex(b));
                n += 1;
            }
            "struct" => {
                let v = json::citeste(&din_hex(a)).unwrap();
                assert_eq!(pyjson::scrie(&v), din_hex(b));
                n += 1;
            }
            _ => {}
        }
    }
    assert_eq!(n, 11 + 11);
}

fn nr(s: &str) -> u128 {
    s.parse().unwrap()
}

#[test]
fn random_ca_python() {
    let (mut bits, mut ri, mut sm) = (0, 0, 0);
    for r in randuri() {
        let p: Vec<&str> = r.split(' ').collect();
        match p[0] {
            "bits" => {
                let mut g = PyRandom::new(p[1].parse().unwrap());
                for (k, v) in [1, 5, 31, 32, 33, 50, 63, 64].iter().zip(&p[2..]) {
                    assert_eq!(g.getrandbits(*k), nr(v), "sămânța {} k {}", p[1], k);
                }
                bits += 1;
            }
            "randint" => {
                let mut g = PyRandom::new(p[1].parse().unwrap());
                let iv: [(i64, i64); 7] = [(0, 0), (0, 1), (5, 9), (-3, 3), (2714, 3701), (0, 1 << 33), (10, 10 + (1 << 40))];
                for ((a, b), v) in iv.iter().zip(&p[2..]) {
                    assert_eq!(g.randint(*a, *b).unwrap(), v.parse::<i64>().unwrap(), "sămânța {}", p[1]);
                }
                ri += 1;
            }
            "sample" => {
                let mut g = PyRandom::new(p[1].parse().unwrap());
                let (n, k): (u64, u64) = (p[2].parse().unwrap(), p[3].parse().unwrap());
                let s = g.sample(n, k).unwrap();
                let asteptat: Vec<u64> = if p[4].is_empty() { vec![] } else { p[4].split(',').map(|x| x.parse().unwrap()).collect() };
                assert_eq!(s, asteptat, "sămânța {} n {} k {}", p[1], n, k);
                assert_eq!(p[5], "dupa");
                assert_eq!(g.getrandbits(32), nr(p[6]), "după sample, sămânța {} n {} k {}", p[1], n, k);
                sm += 1;
            }
            _ => {}
        }
    }
    assert_eq!((bits, ri, sm), (10, 10, 140));
}

#[test]
fn cai_ca_pathlib() {
    assert_eq!(pyjson::cale_posix("lucru/laborator/P3_natural/"), "lucru/laborator/P3_natural");
    assert_eq!(pyjson::cale_posix("lucru//./x"), "lucru/x");
    assert_eq!(pyjson::cale_posix("lucru\\pachet_os\\S174"), "lucru/pachet_os/S174");
    assert_eq!(pyjson::cale_posix("/tmp/a/"), "/tmp/a");
    assert_eq!(pyjson::nume_cale("lucru/bucati/conv_be12"), "conv_be12");
    assert!(pyjson::egal_python(&Json::Int(60), &Json::Real(60.0)));
    assert!(pyjson::egal_python(&Json::Bool(true), &Json::Int(1)));
    assert!(!pyjson::egal_python(&Json::Nul, &Json::Bool(false)));
}
