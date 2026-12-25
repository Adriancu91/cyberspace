//! Ce refuză crate-ul (aceleași refuzuri ca unealta, plus cele ale crate-ului, scrise în FORMAT.md §6).

use pachet_kronos::{tragere, Ferestre, Grupa, Parametri, Tragere, GRUPE};

fn p(lot: u32) -> Parametri {
    Parametri { samanta: 1163, pasi: 3, adunare: 2, lot, context: 16, k: 4 }
}

fn grupe() -> Vec<Grupa> {
    (0..7).map(|i| Grupa { intervale: vec![(i * 1000, i * 1000 + 1000)] }).collect()
}

#[test]
fn lot_1_cu_amestec_e_refuzat() {
    let t = Tragere::PeGrupe { grupe: grupe(), ponderi: vec![1.0 / 7.0; 7] };
    assert!(pachet_kronos::ferestre(&p(1), &t).is_err());
    assert!(pachet_kronos::ferestre(&p(2), &t).is_ok());
    // fără amestec, lot 1 merge (randint nu are alt drum)
    assert!(pachet_kronos::ferestre(&p(1), &Tragere::Uniform { simboluri_total: 1000 }).is_ok());
}

#[test]
fn grupa_cu_pondere_fara_locuri_e_refuzata() {
    let mut g = grupe();
    g[3].intervale = vec![(5000, 5010)]; // mai scurtă decât fereastra de 20
    let mut w = vec![0.0; 7];
    w[3] = 1.0;
    assert!(pachet_kronos::ferestre(&p(4), &Tragere::PeGrupe { grupe: g.clone(), ponderi: w }).is_err());
    let mut w = vec![0.0; 7];
    w[0] = 1.0; // grupa fără locuri, dar cu pondere 0: merge
    assert!(pachet_kronos::ferestre(&p(4), &Tragere::PeGrupe { grupe: g, ponderi: w }).is_ok());
}

#[test]
fn amestecul_ca_unealta() {
    assert!(tragere::citeste_amestec("en=0.5,wiki=0.4", &GRUPE, None).is_err()); // suma 0,9
    assert!(tragere::citeste_amestec("en=0.5,nu=0.5", &GRUPE, None).is_err());
    assert!(tragere::citeste_amestec("en=-0.5,wiki=1.5", &GRUPE, None).is_err());
    assert!(tragere::citeste_amestec("en", &GRUPE, None).is_err());
    assert!(tragere::citeste_amestec("natural", &GRUPE, None).is_err());
    let w = tragere::citeste_amestec(" en = 0.4 ,, cod=0.6 ", &GRUPE, None).unwrap();
    assert_eq!(w, vec![0.4, 0.0, 0.0, 0.0, 0.0, 0.6, 0.0]);
    // 0,1 × 10 nu dă exact 1 la adunarea obișnuită, dar dă la cea din Python (compensată)
    assert_eq!(tragere::suma_python(&[0.1; 10]), 1.0);
    assert_ne!([0.1f64; 10].iter().fold(0.0, |a, b| a + b), 1.0);
}

#[test]
fn citirea_refuza_fisiere_stricate() {
    let f = pachet_kronos::ferestre(&p(3), &Tragere::Uniform { simboluri_total: 1000 }).unwrap();
    let b = f.scrie().unwrap();
    assert_eq!(Ferestre::citeste(&b).unwrap(), f);
    let mut x = b.clone();
    x[0] = b'X';
    assert!(Ferestre::citeste(&x).is_err());
    let mut x = b.clone();
    x[4] = 2; // versiunea 2
    assert!(Ferestre::citeste(&x).is_err());
    assert!(Ferestre::citeste(&b[..b.len() - 1]).is_err());
    let mut x = b.clone();
    x.push(0);
    assert!(Ferestre::citeste(&x).is_err());
    assert!(Ferestre::citeste(&b[..20]).is_err());
}

#[test]
fn verificarea_prinde_antet_si_ferestre_gresite() {
    let f = pachet_kronos::ferestre(&p(3), &Tragere::Uniform { simboluri_total: 1000 }).unwrap();
    assert!(pachet_kronos::verifica_ferestre(&f, Some(&p(3)), Some(1000)).is_ok());
    assert!(pachet_kronos::verifica_ferestre(&f, Some(&p(4)), None).is_err());
    assert!(pachet_kronos::verifica_ferestre(&f, None, Some(500)).is_err());
    let mut g = f.clone();
    g.grupe[0] = 7;
    assert!(pachet_kronos::verifica_ferestre(&g, None, None).is_err());
    assert!(pachet_kronos::ferestre(&p(3), &Tragere::Uniform { simboluri_total: 20 }).is_err()); // nicio fereastră nu încape
}

#[test]
fn sumele_cu_randuri_windows_se_citesc() {
    let a = b"abc".as_slice();
    let s = pachet_kronos::sha256sums(&[("b.txt", a), ("a.txt", a)], pachet_kronos::Randuri::Windows);
    let t = String::from_utf8(s.clone()).unwrap();
    assert!(t.starts_with("ba7816bf") && t.contains("  a.txt\r\n") && t.ends_with("  b.txt\r\n"));
    assert!(t.find("a.txt").unwrap() < t.find("b.txt").unwrap());
    assert_eq!(pachet_kronos::verifica_sume(&s, &[("a.txt", a)]).unwrap(), vec!["b.txt".to_string()]);
    assert!(pachet_kronos::verifica_sume(&s, &[("c.txt", a)]).is_err());
}
