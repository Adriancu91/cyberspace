//! Proba de aur a filtrului articolelor Wikipedia (veriga C2, prima bucată): `pachet_kronos::wiki` dă, rând cu rând,
//! exact ce dă `unelte/conversatie_wikipedia.py` (Kronos, neschimbat) rulat cu Python 3.12 (`proba/valori_wiki.py`;
//! construcția intrărilor și forma rândurilor sunt descrise acolo). Intrările: articolele Wikipedia din
//! `tests/aur/curatare/wikipedia_ro/antrenare.txt` (CC BY-SA 3.0 + GFDL), variantele lor și `tests/aur/wiki/sintetice.json`.

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::rex::Regex;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::text_py::{mici, strip};
use pachet_kronos::wiki::{articole, oamenii_dupa_prenume, Filtru, Pereche};

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn opt_pereche(p: &Option<Pereche>) -> Json {
    p.as_ref().map(|p| p.json()).unwrap_or(Json::Nul)
}

fn opt_text(t: Option<String>) -> Json {
    t.map(|t| Json::Text(t)).unwrap_or(Json::Nul)
}

fn c(t: Option<String>) -> Json {
    match t {
        None => Json::Nul,
        Some(t) => Json::Lista(vec![Json::Int(t.chars().count() as i64), Json::Text(sha256_hex(t.as_bytes())[..16].into())]),
    }
}

fn randuri() -> Vec<String> {
    let f = Filtru::nou();
    let prop = Regex::nou(r"(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ„])", 0).unwrap();
    let cuv = Regex::nou(r"\b[a-zăâîșț]+\b", 0).unwrap();
    let arts = articole(&fs::read_to_string(dosar().join("curatare/wikipedia_ro/antrenare.txt")).unwrap());
    let sintetice: Vec<String> = match json::citeste(&fs::read_to_string(dosar().join("wiki/sintetice.json")).unwrap()).unwrap() {
        Json::Lista(v) => v.into_iter().map(|x| if let Json::Text(t) = x { t } else { panic!() }).collect(),
        _ => panic!(),
    };
    let (mut b, mut cc, mut p) = (Vec::new(), Vec::new(), Vec::new());
    for a in &arts {
        let pars: Vec<&str> = strip(a).split('\n').filter(|q| !strip(q).is_empty()).collect();
        for j in 1..pars.len().min(16) {
            let rest: Vec<&str> = pars[..j].iter().chain(&pars[j + 1..]).copied().collect();
            b.push(format!("\n{}\n{}\n", pars[j], rest.join("\n")));
        }
        for q in pars.iter().take(16) {
            let t: Vec<char> = strip(q).chars().collect();
            for s in prop.split(&t).into_iter().map(|s| s.unwrap()) {
                if !s.is_empty() {
                    cc.push(format!("\n{}\n{}\n", s, pars[0]));
                    p.push(s);
                }
            }
        }
    }
    for a in &sintetice {
        p.push(String::from(strip(a).split('\n').next().unwrap()));
    }
    let mut numarate: BTreeMap<String, u64> = BTreeMap::new();
    for a in arts.iter().chain(&sintetice) {
        let m: Vec<char> = mici(a).chars().collect();
        for w in cuv.findall(&m) {
            *numarate.entry(w[0].clone()).or_insert(0) += 1;
        }
    }
    let intrari: Vec<&String> = arts.iter().chain(&b).chain(&cc).chain(&sintetice).collect();
    let mut linii = Vec::new();
    let mut candidati = Vec::new();
    for a in intrari {
        let p0 = f.pereche_din(a, 60, 30);
        let j = Json::Lista(vec![
            opt_pereche(&p0),
            opt_pereche(&f.pereche_din(a, 30, 20)),
            opt_pereche(&f.pereche_din(a, 100, 50)),
            c(f.curata_inceputul(a, 60)),
            c(f.curata_inceputul(a, 20)),
        ]);
        linii.push(format!("i {}", pyjson::scrie_pe_rand(&j)));
        candidati.extend(p0);
    }
    for s in &p {
        let j = Json::Lista(vec![
            Json::Bool(f.are_lista(s)),
            opt_text(f.numeral_fara_de(s)),
            opt_text(f.propozitie_rupta(s).map(String::from)),
            opt_text(f.greseala_de_tipar(s, &numarate, 200, 1000)),
            opt_text(f.greseala_de_tipar(s, &numarate, 2, 50)),
            opt_text(f.greseala_de_tipar(s, &numarate, 1, 1_000_000_000)),
        ]);
        linii.push(format!("p {}", pyjson::scrie_pe_rand(&j)));
    }
    for minim in 1..=3usize {
        let mut cc = candidati.clone();
        let n = oamenii_dupa_prenume(&mut cc, minim);
        let l: Vec<Json> =
            cc.iter().map(|p| Json::Lista(vec![Json::text(&p.tip), Json::text(&p.intrebare)])).collect();
        linii.push(format!("o {}", pyjson::scrie_pe_rand(&Json::Lista(vec![Json::Int(minim as i64), Json::Int(n as i64), Json::Lista(l)]))));
    }
    linii
}

#[test]
fn identic_cu_unealta_kronos() {
    let asteptat = fs::read_to_string(dosar().join("wiki/rezultate.txt")).unwrap();
    let ale_noastre = randuri();
    let a: Vec<&str> = asteptat.lines().collect();
    assert_eq!(a.len(), ale_noastre.len(), "numărul de rânduri");
    let diferite: Vec<usize> = (0..a.len()).filter(|&i| a[i] != ale_noastre[i]).collect();
    for &i in diferite.iter().take(5) {
        eprintln!("rândul {}:\n  Python: {}\n  crate:  {}", i + 1, a[i], ale_noastre[i]);
    }
    assert!(diferite.is_empty(), "{} rânduri diferite din {}", diferite.len(), a.len());
    let tot = ale_noastre.join("\n") + "\n";
    assert_eq!(tot, asteptat);
    assert_eq!(sha256_hex(tot.as_bytes()), "79cfa2137da44863d74b72b56aaa690d2f41786f4460fab57912fd7f972e518d");
}

#[test]
fn acoperirea_probei() {
    // pragul din PREDICTIE.md (runda a șasea): cel puțin 30 de perechi, fiecare fel de cel puțin 3 ori, o schimbare
    let r = fs::read_to_string(dosar().join("wiki/rezultate.txt")).unwrap();
    let mut pe_tip: BTreeMap<String, usize> = BTreeMap::new();
    for l in r.lines().filter(|l| l.starts_with("i ")) {
        if let Json::Lista(v) = json::citeste(&l[2..]).unwrap() {
            if let Some(t) = v[0].cheie("tip") {
                *pe_tip.entry(t.ca_text().unwrap().into()).or_insert(0) += 1;
            }
        }
    }
    assert!(pe_tip.values().sum::<usize>() >= 30);
    for t in ["om", "loc", "ce"] {
        assert!(pe_tip.get(t).copied().unwrap_or(0) >= 3, "{}", t);
    }
    let o = r.lines().find(|l| l.starts_with("o [3, ")).unwrap();
    assert!(!o.starts_with("o [3, 0,"));
}
