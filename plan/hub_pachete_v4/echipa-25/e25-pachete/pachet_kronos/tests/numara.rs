//! Runda a douăsprezecea: `numara` (tabelul memoriei numărate din pachet, pe felii MEMFELv1).
//! (1a) față de unealta Kronos (`unelte/a2_memoria_numarata.py`, `numara`, S229): `tests/aur/numara/valori.json`,
//!      scos de `proba/valori_numara.py`; (1b) feliile unite cu `numarari::uneste` = numărarea simplă, în memorie.

use std::collections::BTreeMap;
use std::path::{Path, PathBuf};

use pachet_kronos::bucati;
use pachet_kronos::json::{self, Json};
use pachet_kronos::kfe1::Ferestre;
use pachet_kronos::numara::{self, Param, Vederi};
use pachet_kronos::sha256::sha256_hex;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

/// (începuturile, lungimea, simbolurile șirului) unui caz.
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

type Numarari = (BTreeMap<u16, u64>, BTreeMap<(usize, Vec<u16>, u16), u64>);

/// Feliile citite înapoi și adunate (pentru textul canonic).
fn din_felii(felii: &[numara::Felie]) -> Numarari {
    let mut uni = BTreeMap::new();
    let mut per = BTreeMap::new();
    for f in felii {
        let d = &f.octeti;
        let (v, k) = (u32::from_le_bytes(d[12..16].try_into().unwrap()) as usize, u32::from_le_bytes(d[16..20].try_into().unwrap()) as usize);
        for y in 0..v {
            let o = numara::INCEPUT_FELIE + 4 * y;
            let c = u32::from_le_bytes(d[o..o + 4].try_into().unwrap()) as u64;
            if c > 0 {
                *uni.entry(y as u16).or_insert(0) += c;
            }
        }
        let mut o = numara::INCEPUT_FELIE + ((4 * v + 7) & !7);
        for ord in 1..=k {
            for _ in 0..f.inregistrari[ord - 1] {
                let ch = u64::from_le_bytes(d[o..o + 8].try_into().unwrap());
                let y = u16::from_le_bytes([d[o + 8], d[o + 9]]);
                let c = u32::from_le_bytes(d[o + 12..o + 16].try_into().unwrap()) as u64;
                let ctx: Vec<u16> = (0..ord).map(|j| ((ch >> (16 * j)) & 0xffff) as u16).collect();
                *per.entry((ord, ctx, y)).or_insert(0) += c;
                o += numara::REC;
            }
        }
    }
    (uni, per)
}

/// Numărarea simplă, scrisă separat: fereastră cu fereastră.
fn de_mana(inc: &[i64], l: u64, s: &[u16], k: usize, margine: u64) -> Numarari {
    let mut uni = BTreeMap::new();
    let mut per = BTreeMap::new();
    for &st in inc {
        let st = st as u64;
        for p in st..(st + l).min(s.len() as u64) {
            if p < margine {
                continue;
            }
            *uni.entry(s[p as usize]).or_insert(0) += 1;
            for ord in 1..=k as u64 {
                if p >= st + ord {
                    let ctx = s[(p - ord) as usize..p as usize].to_vec();
                    *per.entry((ord as usize, ctx, s[p as usize])).or_insert(0) += 1;
                }
            }
        }
    }
    (uni, per)
}

fn text_canonic(n: &Numarari) -> String {
    let mut t = String::new();
    for (y, c) in &n.0 {
        t.push_str(&format!("u {} {}\n", y, c));
    }
    for ((k, ctx, y), c) in &n.1 {
        let cs: Vec<String> = ctx.iter().map(|x| x.to_string()).collect();
        t.push_str(&format!("{} {} {} {}\n", k, cs.join(","), y, c));
    }
    t
}

/// O singură felie scrisă din numărarea simplă (cheile întoarse, sortate), ca s-o dăm lui `uneste`.
fn felie_de_mana(n: &Numarari, v: u32, k: usize) -> Vec<u8> {
    let mut corp = Vec::new();
    let mut tot = 0u64;
    for y in 0..v as u16 {
        let c = *n.0.get(&y).unwrap_or(&0);
        tot += c;
        corp.extend_from_slice(&(c as u32).to_le_bytes());
    }
    corp.resize((corp.len() + 7) & !7, 0);
    let mut nrec = [0u64; 4];
    for ord in 1..=k {
        let mut r: Vec<(u64, u16, u64)> = n.1.iter().filter(|((o, _, _), _)| *o == ord)
            .map(|((_, ctx, y), c)| (numara::cheie_intoarsa(ctx), *y, *c)).collect();
        r.sort();
        for (ch, y, c) in r {
            corp.extend_from_slice(&ch.to_le_bytes());
            corp.extend_from_slice(&y.to_le_bytes());
            corp.extend_from_slice(&[0, 0]);
            corp.extend_from_slice(&(c as u32).to_le_bytes());
            nrec[ord - 1] += 1;
        }
    }
    let mut out = Vec::new();
    out.extend_from_slice(b"MEMFELv1");
    for x in [1u32, v, k as u32, 0] {
        out.extend_from_slice(&x.to_le_bytes());
    }
    out.extend_from_slice(&0u64.to_le_bytes());
    out.extend_from_slice(&tot.to_le_bytes());
    for x in nrec {
        out.extend_from_slice(&x.to_le_bytes());
    }
    out.extend_from_slice(&pachet_kronos::sha256::sha256(&corp));
    out.extend_from_slice(&corp);
    out
}

const CAZURI: [(&str, &str); 6] = [("s219_10", "w2conv"), ("s219_12_5", "w2conv"), ("s219_50", "w2conv"),
    ("amestec", "w2_amestec_be12"), ("natural", "w2_amestec_be12"), ("uniform", "w2_amestec_be12")];

#[test]
fn numararile_ca_unealta_kronos_s229() {
    let j = json::citeste(&std::fs::read_to_string(aur().join("numara/valori.json")).unwrap()).unwrap();
    let cazuri = match j.cheie("cazuri").unwrap() { Json::Lista(x) => x.clone(), _ => panic!() };
    assert_eq!(cazuri.len(), CAZURI.len());
    for (c, (pachet, sir)) in cazuri.iter().zip(CAZURI) {
        assert_eq!(c.cheie("pachet").unwrap().ca_text().unwrap(), pachet);
        let (inc, l, s) = caz(pachet, sir);
        let ved = Vederi::noi(&inc, l).unwrap();
        let p = Param { v: 16384, k: 4, margine: numara::MARGINE_S229 };
        for poz in [1u64, 13, 400, 100_000] {
            let f = numara::felii(&s, &ved, p, poz).unwrap();
            for x in &f {
                numara::verifica_felie(&x.octeti).unwrap();
            }
            let n = din_felii(&f);
            let vederi: u64 = f.iter().map(|x| x.vederi).sum();
            assert_eq!(vederi as i64, c.cheie("vederi").unwrap().ca_i64().unwrap(), "{} vederi", pachet);
            for k in 1..=4usize {
                let m = n.1.keys().filter(|(o, _, _)| *o == k).count() as i64;
                assert_eq!(m, c.cheie("perechi").unwrap().cheie(&k.to_string()).unwrap().ca_i64().unwrap(), "{} k={}", pachet, k);
            }
            assert_eq!(sha256_hex(text_canonic(&n).as_bytes()), c.cheie("sha256").unwrap().ca_text().unwrap(),
                       "{}, felii de {} poziții", pachet, poz);
        }
    }
}

#[test]
fn feliile_unite_dau_tabelul_numararii_in_memorie() {
    for (pachet, sir) in CAZURI {
        let (inc, l, s) = caz(pachet, sir);
        let ved = Vederi::noi(&inc, l).unwrap();
        for margine in [0u64, numara::MARGINE_S229] {
            let p = Param { v: 16384, k: 4, margine };
            let mana = de_mana(&inc, l, &s, 4, margine);
            let f1 = felie_de_mana(&mana, 16384, 4);
            numara::verifica_felie(&f1).unwrap();
            let asteptat = numarari::uneste(&mut [&f1[..]], numarari::Taieri::NIMIC).unwrap();
            numarari::Tabel2::deschide_verificat(&asteptat).unwrap();
            for poz in [1u64, 7, 64, 500, 1 << 20] {
                let f = numara::felii(&s, &ved, p, poz).unwrap();
                assert_eq!(text_canonic(&din_felii(&f)), text_canonic(&mana), "{} margine {} felii {}", pachet, margine, poz);
                let mut surse: Vec<&[u8]> = f.iter().map(|x| &x.octeti[..]).collect();
                let tab = numarari::uneste(&mut surse, numarari::Taieri::NIMIC).unwrap();
                assert!(tab == asteptat, "{} margine {} felii {}: tabelul diferă", pachet, margine, poz);
                // și cu tăieri (cele ale lui e25-memoria): tot la fel, oricum ar fi tăiat în felii
                let t = numarari::Taieri { singur_de_la: 3, primele: 8, trepte: true, masa: false };
                let t1 = numarari::uneste(&mut [&f1[..]], t).unwrap();
                let mut surse: Vec<&[u8]> = f.iter().map(|x| &x.octeti[..]).collect();
                assert!(numarari::uneste(&mut surse, t).unwrap() == t1);
            }
        }
    }
}

#[test]
fn ferestrele_repetate_se_numara_de_fiecare_data() {
    // șirul 0 1 2 3 0 1 2 3 …, aceeași fereastră de 3 ori + una care o atinge pe jumătate
    let s: Vec<u16> = (0..40).map(|i| (i % 4) as u16).collect();
    let ved = Vederi::noi(&[8, 8, 8, 12], 8).unwrap();
    let f = numara::felii(&s, &ved, Param { v: 4, k: 2, margine: 0 }, 5).unwrap();
    let n = din_felii(&f);
    assert_eq!(n.0.values().sum::<u64>(), 32);
    // (1) → 2: pozițiile 10 și 14 în ferestrele de la 8 (×3), 14 și 18 în cea de la 12
    assert_eq!(n.1[&(1, vec![1], 2)], 3 * 2 + 2);
    // (0, 1) → 2 la poziția 10: fereastra de la 8 o cuprinde (8 ≤ 10 − 2), cea de la 12 nu
    assert_eq!(n.1[&(2, vec![0, 1], 2)], 3 * 2 + 2);
    // (3, 0) → 1 la pozițiile 13 (în fereastra de la 8) și 17 (în cea de la 12); la 9 contextul ar începe la 7, înaintea
    // ferestrei. (Întâi scrisesem aici 3·2 + 1 = 7, greșit: socoteala mea, nu a uneltei.)
    assert_eq!(n.1.get(&(2, vec![3, 0], 1)), Some(&(3 + 1)));
}

#[test]
fn felie_stricata_e_refuzata() {
    let (inc, l, s) = caz("s219_10", "w2conv");
    let ved = Vederi::noi(&inc, l).unwrap();
    let f = numara::felii(&s, &ved, Param { v: 16384, k: 4, margine: 0 }, 1 << 20).unwrap();
    let bun = &f[0].octeti;
    numara::verifica_felie(bun).unwrap();
    for poz in [3usize, 30, numara::ANTET_FELIE + 1, numara::INCEPUT_FELIE + 5, bun.len() - 3] {
        let mut r = bun.clone();
        r[poz] ^= 1;
        assert!(numara::verifica_felie(&r).is_err(), "octetul {}", poz);
    }
    assert!(numara::verifica_felie(&bun[..bun.len() - 16]).is_err());
    // un simbol ≥ V e refuzat, nu numărat
    assert!(numara::felii(&s, &ved, Param { v: 100, k: 4, margine: 0 }, 1 << 20).is_err());
}
