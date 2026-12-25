//! Proba de aur a rundei a șaptea: faptele C2 (`fapte_din` și ajutoarele lui) și pasul `perechi` cu `Random(1126)` dau
//! exact ce dau uneltele Kronos neschimbate (`proba/valori_fapte.py`, Python 3.12; forma rândurilor e descrisă acolo).

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::fapte::{self, Candidat, Fapte, IntrareExamen};
use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::pyrandom::PyRandom;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::text_py::{cuvinte, strip};
use pachet_kronos::wiki::{articole, Filtru};

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn h(o: &Json) -> String {
    sha256_hex(pyjson::scrie_pe_rand(o).as_bytes())[..16].into()
}

fn t(s: &str) -> Json {
    Json::text(s)
}

fn opt(s: Option<String>) -> Json {
    s.map(Json::Text).unwrap_or(Json::Nul)
}

/// Aceiași candidați ca `proba/valori_fapte.py`.
fn candidati() -> Vec<Candidat> {
    let f = Filtru::nou();
    let mut out = Vec::new();
    for art in articole(&fs::read_to_string(dosar().join("curatare/wikipedia_ro/antrenare.txt")).unwrap()) {
        let p = match f.pereche_din(&art, 60, 30) {
            None => continue,
            Some(p) => p,
        };
        let pars: Vec<String> = strip(&art).split('\n').filter(|q| !strip(q).is_empty()).map(String::from).collect();
        let texte: Vec<String> = std::iter::once(f.text_din(&art)).chain(pars.into_iter().take(16)).collect();
        for (j, text) in texte.iter().enumerate() {
            for tip in ["om", "loc", "ce"] {
                out.push(Candidat {
                    x: p.x.clone(),
                    tip: tip.into(),
                    verb: p.verb.clone(),
                    prima: p.raspuns.clone(),
                    definitie: p.intrebare.clone(),
                    text: text.clone(),
                    folosit_text: j % 2 == 1,
                });
            }
        }
    }
    let sint = json::citeste(&fs::read_to_string(dosar().join("fapte/sintetice.json")).unwrap()).unwrap();
    let Json::Lista(v) = sint else { panic!() };
    for s in &v {
        let c = Candidat::din_json(s).unwrap();
        for tip in ["om", "loc", "ce"] {
            out.push(Candidat { tip: tip.into(), ..c.clone() });
        }
    }
    out
}

fn examen_forma(cand: &[Candidat]) -> Vec<IntrareExamen> {
    let mut e: Vec<IntrareExamen> = [0usize, 7, 40]
        .iter()
        .filter(|&&k| k < cand.len())
        .map(|&k| IntrareExamen {
            parte: "c".into(),
            text_sursa: cand[k].text.clone(),
            subiect: cand[k].x.clone(),
            ..Default::default()
        })
        .collect();
    e.push(IntrareExamen { parte: "b".into(), intrebare: "Mersi!".into(), ..Default::default() });
    e
}

const SHA_EXAMEN: &str = "0000000000000000000000000000000000000000000000000000000000000000";
const SHA_DEOPARTE: &str = "1111111111111111111111111111111111111111111111111111111111111111";

fn rezultate(f: &Fapte) -> Vec<String> {
    let cand = candidati();
    let mut linii = Vec::new();
    let mut sir: Vec<String> = Vec::new();
    let mut vazute = std::collections::BTreeSet::new();
    for a in &cand {
        let mut tot = vec![a.prima.clone(), a.text.clone()];
        tot.extend(f.propozitii(&a.text));
        for s in tot {
            if vazute.insert(s.clone()) {
                sir.push(s);
            }
        }
    }
    for s in &sir {
        let gen = f.substantiv(s);
        let b = if gen.is_empty() { cuvinte(s).next().unwrap_or("").to_string() } else { gen.clone() };
        let o = Json::Lista(vec![
            t(&f.norm(s)),
            Json::Bool(f.contine(s, &b)),
            t(&gen),
            opt(f.scurtata(s, 30, false)),
            opt(f.scurtata(s, 20, true)),
            t(&f.valoare_cheie(s)),
        ]);
        linii.push(format!("s {}", h(&o)));
    }
    for a in &cand {
        let fp = f.fapte_din(a);
        linii.push(format!("f {} {}", fp.len(), h(&Json::Lista(fp.iter().map(|x| x.json()).collect()))));
    }
    let titluri = Fapte::alege_deoparte(&cand, &mut PyRandom::new(fapte::SAMANTA_DEOPARTE), fapte::FRACTIE_DEOPARTE).unwrap();
    linii.push(format!("d {}", h(&Json::Lista(titluri.iter().map(|x| t(x)).collect()))));
    let forma = examen_forma(&cand);
    for (nume, examen, deop) in [("gol", &Vec::new(), &titluri), ("forma", &forma, &titluri), ("toti", &forma, &Vec::new())] {
        let p = fapte::pas_perechi(f, &cand, deop, examen, SHA_EXAMEN, SHA_DEOPARTE).unwrap();
        let info = pyjson::scrie(&p.info);
        linii.push(format!("p {} {} {} {}", nume, sha256_hex(p.jsonl.as_bytes()), sha256_hex(info.as_bytes()), p.perechi.len()));
    }
    linii
}

fn asteptat() -> Vec<String> {
    fs::read_to_string(dosar().join("fapte/rezultate.txt")).unwrap().lines().map(String::from).collect()
}

fn compara(a: &[String], b: &[String]) -> usize {
    assert_eq!(a.len(), b.len(), "alt număr de rânduri");
    let mut dif = 0;
    for (i, (x, y)) in a.iter().zip(b).enumerate() {
        if x != y {
            if dif < 10 {
                eprintln!("rândul {}: crate {} / Kronos {}", i, x, y);
            }
            dif += 1;
        }
    }
    dif
}

#[test]
fn identic_cu_uneltele_kronos() {
    let f = Fapte::nou();
    let dif = compara(&rezultate(&f), &asteptat());
    assert_eq!(dif, 0, "{} rânduri diferite", dif);
}
