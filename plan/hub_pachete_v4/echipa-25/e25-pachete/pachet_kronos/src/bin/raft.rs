//! `raft`: din `categorii.jsonl` + `arbore.tsv` (scoase de programul `categorii`) și fișierul de potrivire
//! „categorie → raft” (formatul în `../CATEGORII.md` §3, `pachet_kronos::raft`), pe ce rafturi cade fiecare articol.
//!
//! ```text
//! cargo run --release --bin raft -- --categorii categorii.jsonl --arbore arbore.tsv --potrivire potrivire.tsv
//!     --iesire <dosar gol> [--fara-din-formate]
//! ```
//! Scrie `rafturi.tsv` (`id<TAB>titlu<TAB>raft1,raft2<TAB>semne`, rafturile în ordine; gol = fără raft; semnele:
//! `AFARA-automat` — articol făcut de un program, pe niciun raft oricâte alte categorii are —, `SEMN-in-viata`) și `numaratori.json`
//! (articole pe raft, fără raft, pe mai multe rafturi, ce categorii lasă cele mai multe articole fără raft). Cu
//! `--fara-din-formate` se folosesc doar categoriile scrise în articol.

use std::collections::BTreeMap;
use std::fs;
use std::io::{BufRead, BufReader, BufWriter, Write};
use std::path::PathBuf;

use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::raft::{self, Arbore, Potrivire};
use pachet_kronos::sha256::sha256_hex;

fn ia(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1).cloned())
}

fn opreste(m: &str) -> ! {
    eprintln!("raft: {}", m);
    std::process::exit(1)
}

fn lista_text(j: Option<&Json>) -> Vec<String> {
    match j {
        Some(Json::Lista(v)) => v.iter().filter_map(|x| x.ca_text().map(String::from)).collect(),
        _ => Vec::new(),
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(cat), Some(arb), Some(pot), Some(ies)) =
        (ia(&a, "--categorii"), ia(&a, "--arbore"), ia(&a, "--potrivire"), ia(&a, "--iesire")) else {
        eprintln!("raft --categorii categorii.jsonl --arbore arbore.tsv --potrivire potrivire.tsv --iesire <dosar> \
                   [--fara-din-formate]");
        std::process::exit(2)
    };
    let fara_formate = a.iter().any(|x| x == "--fara-din-formate");
    let dir = PathBuf::from(&ies);
    for f in ["rafturi.tsv", "numaratori.json"] {
        if dir.join(f).exists() {
            opreste(&format!("{} există deja: nu scriu peste el", dir.join(f).display()));
        }
    }
    let pot_text = fs::read_to_string(&pot).unwrap_or_else(|e| opreste(&format!("{}: {}", pot, e)));
    let reguli = raft::citeste_potrivire(&pot_text).unwrap_or_else(|e| opreste(&format!("{}: {}", pot, e)));
    let arb_text = fs::read_to_string(&arb).unwrap_or_else(|e| opreste(&format!("{}: {}", arb, e)));
    let arbore = Arbore::din_tsv(&arb_text).unwrap_or_else(|e| opreste(&e));
    let m = Potrivire::noua(&reguli, &arbore);
    fs::create_dir_all(&dir).unwrap_or_else(|e| opreste(&e.to_string()));

    let f = fs::File::open(&cat).unwrap_or_else(|e| opreste(&format!("{}: {}", cat, e)));
    let mut o = BufWriter::new(fs::File::create(dir.join("rafturi.tsv")).unwrap_or_else(|e| opreste(&e.to_string())));
    let mut pe_raft: BTreeMap<String, u64> = BTreeMap::new();
    let mut fara_raft_cat: BTreeMap<String, u64> = BTreeMap::new();
    let (mut n, mut fara, mut multe, mut fara_cat) = (0u64, 0u64, 0u64, 0u64);
    let mut semne_n: BTreeMap<String, u64> = BTreeMap::new();
    let mut automat_scos_de_pe_raft = 0u64;
    for (k, r) in BufReader::new(f).lines().enumerate() {
        let r = r.unwrap_or_else(|e| opreste(&format!("{}: {}", cat, e)));
        if r.is_empty() {
            continue;
        }
        let j = json::citeste(&r).unwrap_or_else(|e| opreste(&format!("{}, rândul {}: {}", cat, k + 1, e)));
        let id = j.cheie("id").and_then(|x| x.ca_text()).unwrap_or_else(|| opreste("rând fără id"));
        let titlu = j.cheie("title").and_then(|x| x.ca_text()).unwrap_or("");
        let mut cs = lista_text(j.cheie("categorii"));
        if !fara_formate {
            cs.extend(lista_text(j.cheie("din_formate")));
        }
        n += 1;
        if cs.is_empty() {
            fara_cat += 1;
        }
        let sm = raft::semne(cs.iter().map(|x| x.as_str()));
        let automat = sm.contains(&raft::SEMN_AUTOMAT);
        for x in &sm {
            *semne_n.entry(String::from(*x)).or_default() += 1;
        }
        let rf = if automat {
            // ar fi fost pe un raft fără semn?
            if !m.rafturi(cs.iter().map(|x| x.as_str())).is_empty() {
                automat_scos_de_pe_raft += 1;
            }
            Default::default()
        } else {
            m.rafturi(cs.iter().map(|x| x.as_str()))
        };
        if rf.is_empty() && !automat {
            fara += 1;
            for c in &cs {
                *fara_raft_cat.entry(c.clone()).or_default() += 1;
            }
        }
        if rf.len() >= 2 {
            multe += 1;
        }
        for x in &rf {
            *pe_raft.entry(x.clone()).or_default() += 1;
        }
        let rf: Vec<&str> = rf.iter().map(|x| x.as_str()).collect();
        let linie = format!("{}\t{}\t{}\t{}\n", id, titlu.replace(['\t', '\n'], " "), rf.join(","), sm.join(","));
        o.write_all(linie.as_bytes()).unwrap_or_else(|e| opreste(&e.to_string()));
    }
    o.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    let mut top: Vec<(u64, String)> = fara_raft_cat.into_iter().map(|(c, k)| (k, c)).collect();
    top.sort_by(|x, y| y.0.cmp(&x.0).then(x.1.cmp(&y.1)));
    let man = Json::obiect(vec![
        ("potrivire", Json::text(&pyjson::nume_cale(&pot))),
        ("potrivire_sha256", Json::Text(sha256_hex(pot_text.as_bytes()))),
        ("reguli", Json::Int(reguli.len() as i64)),
        ("doar_categorii_scrise", Json::Bool(fara_formate)),
        ("articole", Json::Int(n as i64)),
        ("fara_categorii", Json::Int(fara_cat as i64)),
        ("fara_raft", Json::Int(fara as i64)),
        ("semne", Json::Obiect(semne_n.into_iter().map(|(k, v)| (k, Json::Int(v as i64))).collect())),
        ("afara_automat_care_ar_fi_avut_raft", Json::Int(automat_scos_de_pe_raft as i64)),
        ("pe_doua_sau_mai_multe", Json::Int(multe as i64)),
        ("pe_raft", Json::Obiect(pe_raft.into_iter().map(|(k, v)| (k, Json::Int(v as i64))).collect())),
        ("categoriile_articolelor_fara_raft", Json::Lista(top.iter().take(60)
            .map(|(k, c)| Json::Lista(vec![Json::text(c), Json::Int(*k as i64)])).collect())),
    ]);
    fs::write(dir.join("numaratori.json"), pyjson::scrie_cu_indent(&man, 1) + "\n")
        .unwrap_or_else(|e| opreste(&e.to_string()));
    eprintln!("articole {} · fără raft {} (în afara celor {}) · pe 2+ rafturi {}", n, fara, raft::SEMN_AUTOMAT, multe);
}
