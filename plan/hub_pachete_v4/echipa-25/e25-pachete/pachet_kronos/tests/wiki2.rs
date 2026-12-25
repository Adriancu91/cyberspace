//! Proba de aur a celei de-a doua bucăți din C2: `normalizat`, `bucati`, `text_din`, `are_straine` și filtrul pe articol
//! (`articol_bun`) dau exact ce dau uneltele Kronos neschimbate (`proba/valori_wiki2.py`, Python 3.12; forma rândurilor e
//! descrisă acolo): fiecare punct de cod prin `normalizat`, șiruri rare scrise de noi și cele 4.081 de articole ale
//! primei bucăți (`tests/wiki.rs`).

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::rex::Regex;
use pachet_kronos::sha256::{sha256_hex, Sha256};
use pachet_kronos::text_py::strip;
use pachet_kronos::wiki::{articole, bucati, cheie_subiect, normalizat, Filtru};

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn h(t: &str) -> String {
    sha256_hex(t.as_bytes())[..16].into()
}

fn c(t: &str) -> Json {
    Json::Lista(vec![Json::Int(t.chars().count() as i64), Json::Text(h(t))])
}

/// Aceleași intrări ca `tests/wiki.rs` (A + B + C + D).
fn intrari() -> Vec<String> {
    let prop = Regex::nou(r"(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ„])", 0).unwrap();
    let arts = articole(&fs::read_to_string(dosar().join("curatare/wikipedia_ro/antrenare.txt")).unwrap());
    let sintetice: Vec<String> = match json::citeste(&fs::read_to_string(dosar().join("wiki/sintetice.json")).unwrap()).unwrap() {
        Json::Lista(v) => v.into_iter().map(|x| if let Json::Text(t) = x { t } else { panic!() }).collect(),
        _ => panic!(),
    };
    let (mut b, mut cc) = (Vec::new(), Vec::new());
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
                }
            }
        }
    }
    arts.into_iter().chain(b).chain(cc).chain(sintetice).collect()
}

fn asteptat() -> Vec<String> {
    fs::read_to_string(dosar().join("wiki/rezultate2.txt")).unwrap().lines().map(String::from).collect()
}

#[test]
fn normalizat_pe_fiecare_caracter() {
    let mut s = Sha256::new();
    for c in (0u32..0x110000).filter(|c| !(0xD800..=0xDFFF).contains(c)) {
        let ch = char::from_u32(c).unwrap();
        s.actualizeaza(format!("{:x}\t{}\n", c, normalizat(&ch.to_string())).as_bytes());
    }
    assert_eq!(format!("u {}", pachet_kronos::sha256::hex(&s.termina())), asteptat()[0]);
}

#[test]
fn identic_cu_uneltele_kronos() {
    let a = asteptat();
    let f = Filtru::nou();
    let rare: Vec<&String> = a.iter().filter(|l| l.starts_with("r ")).collect();
    let texte = match json::citeste(&fs::read_to_string(dosar().join("wiki/rare.json")).unwrap()).unwrap() {
        Json::Lista(v) => v,
        _ => panic!(),
    };
    assert_eq!(texte.len(), rare.len());
    for (t, l) in texte.iter().zip(&rare) {
        let t = t.ca_text().unwrap();
        let b: Vec<Json> = bucati(t, 3).into_iter().map(Json::Text).collect();
        assert_eq!(format!("r {}", pyjson::scrie_pe_rand(&Json::Lista(vec![Json::text(&normalizat(t)), Json::Lista(b)]))), **l);
    }
    let mut ale_noastre: Vec<String> = Vec::new();
    for art in intrari() {
        let b8: Vec<String> = bucati(&art, 8).into_iter().collect();
        let b3: Vec<String> = bucati(&art, 3).into_iter().collect();
        let filtru = match f.articol_bun(&art) {
            Err(m) => Json::text(m),
            Ok((p, text)) => Json::Lista(vec![
                Json::text(&p.x),
                Json::text(&p.tip),
                Json::text(&p.verb),
                Json::text(&p.raspuns),
                Json::text(&p.intrebare),
                c(&text),
                Json::text(&cheie_subiect(&p.x)),
            ]),
        };
        let j = Json::Lista(vec![
            Json::Text(h(&normalizat(&art))),
            Json::Int(b8.len() as i64),
            Json::Text(h(&b8.join("\n"))),
            Json::Int(b3.len() as i64),
            Json::Text(h(&b3.join("\n"))),
            c(&f.text_din(&art)),
            Json::Bool(f.are_straine(&art)),
            filtru,
        ]);
        ale_noastre.push(format!("a {}", pyjson::scrie_pe_rand(&j)));
    }
    let a_lor: Vec<&String> = a.iter().filter(|l| l.starts_with("a ")).collect();
    assert_eq!(a_lor.len(), ale_noastre.len());
    let dif: Vec<usize> = (0..a_lor.len()).filter(|&i| *a_lor[i] != ale_noastre[i]).collect();
    for &i in dif.iter().take(5) {
        eprintln!("articolul {}:\n  Python: {}\n  crate:  {}", i, a_lor[i], ale_noastre[i]);
    }
    assert!(dif.is_empty(), "{} articole diferite din {}", dif.len(), a_lor.len());
    let bune = ale_noastre.iter().filter(|l| l.ends_with("]]")).count();
    assert!(bune >= 20, "{} articole trec filtrul", bune);
}
