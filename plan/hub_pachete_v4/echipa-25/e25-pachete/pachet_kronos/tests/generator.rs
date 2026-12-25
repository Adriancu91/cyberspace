//! Generatorul crate-ului față de valorile scoase din PyTorch 2.14.1+cpu (`tests/aur/generator.txt`, făcut de
//! `../proba/valori_generator.py`): randint (și pragul la care ia 64 de biți), rand float64, multinomial cu înlocuire.

use pachet_kronos::generator::{Mt19937, PRAG_64};

const AUR: &str = include_str!("aur/generator.txt");

/// `float.hex()` din Python → f64 (doar numere normale sau zero, cum dă `rand`).
fn din_hex(s: &str) -> f64 {
    let (semn, s) = match s.strip_prefix('-') {
        Some(r) => (1u64 << 63, r),
        None => (0, s),
    };
    let s = s.strip_prefix("0x").expect("0x");
    let (m, e) = s.split_once('p').expect("p");
    let e: i64 = e.parse().unwrap();
    let (intreg, frac) = m.split_once('.').unwrap_or((m, "0"));
    if intreg == "0" {
        assert!(frac.bytes().all(|c| c == b'0'), "subnormal: {}", s);
        return f64::from_bits(semn);
    }
    assert_eq!(intreg, "1");
    let mut f = String::from(frac);
    while f.len() < 13 {
        f.push('0');
    }
    let frac = u64::from_str_radix(&f, 16).unwrap();
    f64::from_bits(semn | (((e + 1023) as u64) << 52) | frac)
}

/// Grupele trase de `multinomial(p, n, replacement=True)` (n ≥ 2), cu regula din `tragere.rs`, și generatorul după.
fn multinomial(g: &mut Mt19937, p: &[f64], n: usize) -> Vec<usize> {
    let mut s = 0.0;
    let mut c: Vec<f64> = p.iter().map(|x| { s += x; s }).collect();
    for x in c.iter_mut() { *x /= s; }
    *c.last_mut().unwrap() = 1.0;
    (0..n).map(|_| { let u = g.f64_0_1(); c.partition_point(|&x| x < u) }).collect()
}

#[test]
fn versiunea_pytorch() {
    assert_eq!(AUR.lines().next(), Some("torch 2.14.1+cpu"));
}

#[test]
fn randint_ca_pytorch() {
    let mut n = 0;
    for l in AUR.lines().filter(|l| l.starts_with("randint ")) {
        let x: Vec<u64> = l.split(' ').skip(1).map(|v| v.parse().unwrap()).collect();
        let (s, r, c) = (x[0], x[1], x[2] as usize);
        let mut g = Mt19937::new(s);
        let ale_mele: Vec<u64> = (0..c).map(|_| g.randint(r)).collect();
        assert_eq!(&ale_mele[..], &x[3..], "sămânța {}, intervalul {}", s, r);
        n += 1;
    }
    assert!(n >= 100, "{} rânduri", n);
}

#[test]
fn pragul_randint() {
    // Sub prag o tragere de 32 de biți, de la prag în sus una de 64: rândurile 2^28 − 1 și 2^28 din aur trec doar așa.
    assert_eq!(PRAG_64, 1 << 28);
    assert!(AUR.lines().any(|l| l.starts_with("randint 5 268435455 ")));
    assert!(AUR.lines().any(|l| l.starts_with("randint 5 268435456 ")));
}

#[test]
fn rand_float64_ca_pytorch() {
    for l in AUR.lines().filter(|l| l.starts_with("rand64 ")) {
        let x: Vec<&str> = l.split(' ').skip(1).collect();
        let s: u64 = x[0].parse().unwrap();
        let mut g = Mt19937::new(s);
        for (i, v) in x[2..].iter().enumerate() {
            assert_eq!(g.f64_0_1().to_bits(), din_hex(v).to_bits(), "sămânța {}, al {}-lea", s, i);
        }
    }
}

#[test]
fn multinomial_ca_pytorch() {
    let mut n = 0;
    for l in AUR.lines().filter(|l| l.starts_with("multinomial ")) {
        let (st, dupa) = l.split_once(" | ").unwrap();
        let x: Vec<&str> = st.split(' ').skip(1).collect();
        let s: u64 = x[0].parse().unwrap();
        let cate: usize = x[1].parse().unwrap();
        let p: Vec<f64> = x[2].split(',').map(din_hex).collect();
        let vrut: Vec<usize> = x[4..].iter().map(|v| v.parse().unwrap()).collect();
        let mut g = Mt19937::new(s);
        assert_eq!(multinomial(&mut g, &p, cate), vrut, "sămânța {}, ponderile {:?}, n {}", s, p, cate);
        for v in dupa.split(' ') {
            assert_eq!(g.f64_0_1().to_bits(), din_hex(v).to_bits(), "după multinomial: sămânța {}", s);
        }
        n += 1;
    }
    assert!(n >= 50, "{} rânduri", n);
}

#[test]
fn samanta_pe_32_de_biti() {
    let (mut a, mut b) = (Mt19937::new(7), Mt19937::new((1 << 40) + 7));
    for _ in 0..1000 {
        assert_eq!(a.u32(), b.u32());
    }
}

#[test]
fn mt19937_vectorul_standardului() {
    // ISO C++ [rand.predef]: a 10000-a valoare a unui std::mt19937 pornit implicit (sămânța 5489) e 4123659995.
    let mut g = Mt19937::new(5489);
    for _ in 0..9999 {
        g.u32();
    }
    assert_eq!(g.u32(), 4_123_659_995);
}
