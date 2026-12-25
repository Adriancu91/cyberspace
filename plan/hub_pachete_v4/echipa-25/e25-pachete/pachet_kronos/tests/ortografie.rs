//! Proba de aur a filtrului de ortografie (C2, a treia bucată): `pachet_kronos::ortografie` dă exact ce dă
//! `unelte/ortografie_ro.py` (Kronos, neschimbat) rulat cu Python 3.12 (`proba/valori_ortografie.py`; forma rândurilor
//! e descrisă acolo): lista cuvintelor din articolele hub-ului + `sursa_ortografie.txt` (scrisă de noi) pe trei mărimi de
//! bucată, excepțiile, o listă cu rânduri ciudate și `necunoscute` pe 6.526 de texte.

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::ortografie::{citeste_exceptii, citeste_lista, construieste, scrie_lista, Ortografie};
use pachet_kronos::pyjson;
use pachet_kronos::rex::Regex;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::text_py::strip;
use pachet_kronos::wiki::articole;

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn citeste(p: &str) -> String {
    fs::read_to_string(dosar().join(p)).unwrap()
}

fn texte(sursa: &str) -> Vec<String> {
    let prop = Regex::nou(r"(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ„])", 0).unwrap();
    let arts = articole(&citeste("curatare/wikipedia_ro/antrenare.txt"));
    let sintetice: Vec<String> = match json::citeste(&citeste("wiki/sintetice.json")).unwrap() {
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
    let mut out = p;
    for a in arts.iter().chain(&b).chain(&cc).chain(&sintetice) {
        out.push(a.chars().take(600).collect());
    }
    out.extend(sursa.split('\n').map(String::from));
    out
}

fn jt(v: &[String]) -> Json {
    Json::Lista(v.iter().map(|x| Json::text(x)).collect())
}

#[test]
fn identic_cu_unealta_kronos() {
    let wiki = citeste("curatare/wikipedia_ro/antrenare.txt");
    let sursa = citeste("wiki/sursa_ortografie.txt");
    let mut linii = Vec::new();
    let mut prima = None;
    for (bucata, minim) in [(64usize << 20, 3u64), (997, 1), (50, 2)] {
        let n = construieste(&[&wiki, &sursa], minim, bucata);
        let text = scrie_lista(&n);
        let k = citeste_lista(&text).unwrap();
        let g: String = k.fara_diacritice_gresit.iter().map(|c| format!("{}\n", c)).collect();
        linii.push(format!(
            "l {} {} {} {} {} {}",
            bucata,
            minim,
            n.len(),
            sha256_hex(text.as_bytes()),
            k.fara_diacritice_gresit.len(),
            sha256_hex(g.as_bytes())
        ));
        prima.get_or_insert(k);
    }
    let cunoscute = prima.unwrap();
    let exceptii = citeste_exceptii(&citeste("wiki/exceptii.txt"));
    let ex: Vec<String> = exceptii.iter().cloned().collect();
    linii.push(format!("x {}", pyjson::scrie_pe_rand(&jt(&ex))));
    let k = citeste_lista(&citeste("wiki/lista_rara.txt")).unwrap();
    let nr = Json::Lista(
        k.numarate.iter().map(|(c, v)| Json::Lista(vec![Json::text(c), Json::Int(*v as i64)])).collect(),
    );
    let gr: Vec<String> = k.fara_diacritice_gresit.iter().cloned().collect();
    linii.push(format!("k {}", pyjson::scrie_pe_rand(&Json::Lista(vec![nr, jt(&gr)]))));
    let o = Ortografie::nou();
    for t in texte(&sursa) {
        linii.push(format!("n {}", pyjson::scrie_pe_rand(&jt(&o.necunoscute(&t, &cunoscute, &exceptii)))));
    }
    let asteptat = citeste("wiki/rezultate3.txt");
    let a: Vec<&str> = asteptat.lines().collect();
    assert_eq!(a.len(), linii.len(), "numărul de rânduri");
    let dif: Vec<usize> = (0..a.len()).filter(|&i| a[i] != linii[i]).collect();
    for &i in dif.iter().take(5) {
        eprintln!("rândul {}:\n  Python: {}\n  crate:  {}", i + 1, a[i], linii[i]);
    }
    assert!(dif.is_empty(), "{} rânduri diferite din {}", dif.len(), a.len());
    assert_eq!(sha256_hex((linii.join("\n") + "\n").as_bytes()), sha256_hex(asteptat.as_bytes()));
    let _: BTreeSet<String> = exceptii;
}
