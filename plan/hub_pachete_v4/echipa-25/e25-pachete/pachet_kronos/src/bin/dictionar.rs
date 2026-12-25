//! `dictionar`: arhiva dicționarului liber (`rowiktionary-…-pages-articles….xml.bz2`) → intrările cu secțiune română și
//! definiții scrise (`dictionar.jsonl`) și `manifest.json`. Regulile: `../PROVERBE-DICTIONAR.md` §2.
//!
//! ```text
//! cargo run --release --bin dictionar -- --arhiva rowiktionary-…-pages-articles-multistream.xml.bz2 --iesire <dosar gol>
//!     [--sha256-sursa <suma>]
//! ```
//! Un rând: `{"id", "cuvant", "sensuri": [{"parte", "definitie", "exemple": [...]}], "referinte": [...]}`.

mod comun;

use std::collections::BTreeMap;
use std::fs;
use std::io::{BufWriter, Write};
use std::path::PathBuf;

use pachet_kronos::json::Json;
use pachet_kronos::{dictionar, pyjson};

fn ia(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1).cloned())
}

fn opreste(m: &str) -> ! {
    eprintln!("dictionar: {}", m);
    std::process::exit(1)
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(arh), Some(ies)) = (ia(&a, "--arhiva"), ia(&a, "--iesire")) else {
        eprintln!("dictionar --arhiva <arhiva.xml.bz2> --iesire <dosar> [--sha256-sursa <suma>]");
        std::process::exit(2)
    };
    let dir = PathBuf::from(&ies);
    for f in ["dictionar.jsonl", "manifest.json"] {
        if dir.join(f).exists() {
            opreste(&format!("{} există deja: nu scriu peste el", dir.join(f).display()));
        }
    }
    fs::create_dir_all(&dir).unwrap_or_else(|e| opreste(&e.to_string()));
    let mut o = BufWriter::new(fs::File::create(dir.join("dictionar.jsonl")).unwrap_or_else(|e| opreste(&e.to_string())));
    let (mut cu_ro, mut luate, mut doar_forma, mut fara_def, mut sensuri, mut exemple, mut de_forma) =
        (0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut cu_ref, mut cu_dex, mut luate_cu_dex, mut litere) = (0u64, 0u64, 0u64, 0u64);
    let mut pe_parte: BTreeMap<String, u64> = BTreeMap::new();
    let mut referinte: BTreeMap<String, u64> = BTreeMap::new();
    let c = comun::articole_din_arhiva(&arh, |p| {
        let Some(e) = dictionar::din_pagina(&p.text) else { return Ok(()) };
        cu_ro += 1;
        de_forma += e.de_forma;
        let dex = e.referinte.iter().any(|r| r.contains("DEX"));
        if !e.referinte.is_empty() {
            cu_ref += 1;
        }
        if dex {
            cu_dex += 1;
        }
        for r in &e.referinte {
            let k: String = r.chars().take(60).collect();
            *referinte.entry(k).or_default() += 1;
        }
        if e.sensuri.is_empty() {
            if e.de_forma > 0 {
                doar_forma += 1;
            } else {
                fara_def += 1;
            }
            return Ok(());
        }
        luate += 1;
        if dex {
            luate_cu_dex += 1;
        }
        let mut s = String::with_capacity(512);
        s.push_str("{\"id\": ");
        pyjson::text(&p.id, &mut s);
        s.push_str(", \"cuvant\": ");
        pyjson::text(&p.titlu, &mut s);
        s.push_str(", \"sensuri\": [");
        for (i, x) in e.sensuri.iter().enumerate() {
            if i > 0 {
                s.push_str(", ");
            }
            s.push_str("{\"parte\": ");
            pyjson::text(&x.parte, &mut s);
            s.push_str(", \"definitie\": ");
            pyjson::text(&x.definitie, &mut s);
            s.push_str(", \"exemple\": [");
            for (j, y) in x.exemple.iter().enumerate() {
                if j > 0 {
                    s.push_str(", ");
                }
                pyjson::text(y, &mut s);
                litere += y.chars().count() as u64;
            }
            s.push_str("]}");
            sensuri += 1;
            exemple += x.exemple.len() as u64;
            litere += x.definitie.chars().count() as u64;
            *pe_parte.entry(x.parte.clone()).or_default() += 1;
        }
        s.push_str("], \"referinte\": [");
        for (i, x) in e.referinte.iter().enumerate() {
            if i > 0 {
                s.push_str(", ");
            }
            pyjson::text(x, &mut s);
        }
        s.push_str("]}\n");
        o.write_all(s.as_bytes()).map_err(|e| e.to_string())
    }).unwrap_or_else(|e| opreste(&e));
    o.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    if let Some(s) = ia(&a, "--sha256-sursa") {
        if s != c.sha256 {
            opreste(&format!("{}: suma e {}, nu {} (ieșirea scrisă nu e bună)", arh, c.sha256, s));
        }
    }
    let mut top: Vec<(u64, String)> = referinte.into_iter().map(|(k, v)| (v, k)).collect();
    top.sort_by(|x, y| y.0.cmp(&x.0).then(x.1.cmp(&y.1)));
    let man = Json::obiect(vec![
        ("reguli", Json::text(dictionar::REGULI)),
        ("desfacere", Json::text(pachet_kronos::wikitext::DESFACERE)),
        ("arhiva", Json::obiect(vec![("fisier", Json::Text(pyjson::nume_cale(&arh))), ("octeti", Json::Int(c.octeti as i64)),
            ("sha256", Json::Text(c.sha256.clone())), ("articole", Json::Int(c.articole as i64))])),
        ("cu_sectiune_romana", Json::Int(cu_ro as i64)),
        ("luate", Json::Int(luate as i64)),
        ("doar_definitii_de_forma", Json::Int(doar_forma as i64)),
        ("fara_definitii", Json::Int(fara_def as i64)),
        ("sensuri", Json::Int(sensuri as i64)),
        ("exemple", Json::Int(exemple as i64)),
        ("definitii_de_forma_scoase", Json::Int(de_forma as i64)),
        ("litere", Json::Int(litere as i64)),
        ("sensuri_pe_parte", Json::Obiect(pe_parte.into_iter().map(|(k, v)| (k, Json::Int(v as i64))).collect())),
        ("cu_referinte", Json::Int(cu_ref as i64)),
        ("cu_referinta_dex", Json::Int(cu_dex as i64)),
        ("luate_cu_referinta_dex", Json::Int(luate_cu_dex as i64)),
        ("referintele_cele_mai_dese", Json::Lista(top.iter().take(15)
            .map(|(k, r)| Json::Lista(vec![Json::text(r), Json::Int(*k as i64)])).collect())),
    ]);
    fs::write(dir.join("manifest.json"), pyjson::scrie_cu_indent(&man, 1) + "\n").unwrap_or_else(|e| opreste(&e.to_string()));
    eprintln!("cu secțiune română {} · luate {} · sensuri {} · exemple {} · de formă scoase {}", cu_ro, luate, sensuri,
        exemple, de_forma);
}
