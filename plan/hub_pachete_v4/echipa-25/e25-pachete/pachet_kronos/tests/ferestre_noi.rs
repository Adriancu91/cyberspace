//! Runda a noua, partea 3 (doar o notă pentru Kronos, `../FERESTRE-NOI.md`): ce schimbă sămânța pachetului. Pe tragerea
//! uniformă (aceeași mașinărie ca la `pachet_os.py`, dovedită în `tests/aur.rs`), la scara 1/100 a unei nopți A
//! (șirul W2 de 1.341.190.791 simboluri → 13.411.908; 2.812.896 ferestre văzute → 28.129; fereastra 512 + 4):
//! cu altă sămânță, nicio fereastră nu mai cade la același indice cu același început, iar textul acoperit de ambele
//! nopți e cât spune socoteala pentru trageri independente.

use pachet_kronos::{ferestre, Parametri, Tragere};

fn acoperire(inceputuri: &[i64], lungime: usize, total: usize) -> Vec<bool> {
    let mut v = vec![false; total];
    for &s in inceputuri {
        for x in &mut v[s as usize..s as usize + lungime] {
            *x = true;
        }
    }
    v
}

#[test]
fn alta_samanta_alte_ferestre() {
    let total: u64 = 13_411_908;
    let noapte = 28_129usize;
    let p = |s| Parametri { samanta: s, pasi: (noapte as u64).div_ceil(24), adunare: 2, lot: 12, context: 512, k: 4 };
    let t = Tragere::Uniform { simboluri_total: total };
    let a = ferestre(&p(1163), &t).unwrap();
    let a2 = ferestre(&p(1163), &t).unwrap();
    let b = ferestre(&p(1164), &t).unwrap();
    assert_eq!(a.inceputuri, a2.inceputuri, "aceeași sămânță → aceleași ferestre (azi: noaptea a doua = prima)");
    let (a, b) = (&a.inceputuri[..noapte], &b.inceputuri[..noapte]);
    let la_fel = a.iter().zip(b.iter()).filter(|(x, y)| x == y).count();
    let ca = acoperire(a, 516, total as usize);
    let cb = acoperire(b, 516, total as usize);
    let (na, nb) = (ca.iter().filter(|x| **x).count(), cb.iter().filter(|x| **x).count());
    let amb = ca.iter().zip(cb.iter()).filter(|(x, y)| **x && **y).count();
    let c = noapte as f64 * 516.0 / total as f64;
    let teorie = 1.0 - (-c).exp();
    println!("la același indice: {} / {}; acoperit A {:.4}, B {:.4}, ambele {:.4}; teorie {:.4} și {:.4}",
             la_fel, noapte, na as f64 / total as f64, nb as f64 / total as f64, amb as f64 / total as f64, teorie,
             teorie * teorie);
    assert_eq!(la_fel, 0);
    assert!((na as f64 / total as f64 - teorie).abs() < 0.01);
    assert!((amb as f64 / total as f64 - teorie * teorie).abs() < 0.01);
}
