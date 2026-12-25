//! `proverbe`: arhiva culegerii libere de citate (`rowikiquote-…-pages-articles….xml.bz2`) → proverbele paginilor din
//! categoria „Proverbe” (`proverbe.jsonl`) și `manifest.json`. Regulile: `../PROVERBE-DICTIONAR.md` §1.
//!
//! ```text
//! cargo run --release --bin proverbe -- --arhiva rowikiquote-…-pages-articles-multistream.xml.bz2 --iesire <dosar gol>
//!     [--categorie Proverbe] [--sha256-sursa <suma>] [--plin]
//! ```
//! `--plin` (runda 18): fiecare bucată trece prin desfacerea plină (`pachet_kronos::plin`); rândurile primesc și
//! `"goluri"` (câte `[…]` au rămas), iar manifestul spune câte proverbe au goluri. Fără `--plin`, ieșirea e cea de până acum.
//! Un rând: `{"id", "pagina", "sectiune", "text", "explicatie", "traducere", "note": [...]}` (id = id-ul paginii).

mod comun;

use std::fs;
use std::io::{BufWriter, Write};
use std::path::PathBuf;

use pachet_kronos::json::Json;
use pachet_kronos::{categorii, proverbe, pyjson};

fn ia(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1).cloned())
}

fn opreste(m: &str) -> ! {
    eprintln!("proverbe: {}", m);
    std::process::exit(1)
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(arh), Some(ies)) = (ia(&a, "--arhiva"), ia(&a, "--iesire")) else {
        eprintln!("proverbe --arhiva <arhiva.xml.bz2> --iesire <dosar> [--categorie Proverbe] [--sha256-sursa <suma>]");
        std::process::exit(2)
    };
    let plin = a.iter().any(|x| x == "--plin");
    let cat = categorii::normalizeaza(&ia(&a, "--categorie").unwrap_or_else(|| "Proverbe".into()));
    let dir = PathBuf::from(&ies);
    for f in ["proverbe.jsonl", "manifest.json"] {
        if dir.join(f).exists() {
            opreste(&format!("{} există deja: nu scriu peste el", dir.join(f).display()));
        }
    }
    let mut pagini = Vec::new();
    let c = comun::articole_din_arhiva(&arh, |p| {
        if categorii::din_text(&p.text).contains(&cat) {
            pagini.push((p.id.clone(), p.titlu.clone(), p.text.clone()));
        }
        Ok(())
    }).unwrap_or_else(|e| opreste(&e));
    if let Some(s) = ia(&a, "--sha256-sursa") {
        if s != c.sha256 {
            opreste(&format!("{}: suma e {}, nu {}", arh, c.sha256, s));
        }
    }
    fs::create_dir_all(&dir).unwrap_or_else(|e| opreste(&e.to_string()));
    let mut o = BufWriter::new(fs::File::create(dir.join("proverbe.jsonl")).unwrap_or_else(|e| opreste(&e.to_string())));
    let (mut n, mut cu_expl, mut cu_trad, mut litere) = (0u64, 0u64, 0u64, 0u64);
    let (mut goluri, mut cu_goluri) = (0u64, 0u64);
    let mut pe_pagina = Vec::new();
    for (id, titlu, w) in &pagini {
        let v = if plin { proverbe::din_pagina_plin(w) } else { proverbe::din_pagina(w) };
        let (mut pe, mut pe_e, mut pe_t) = (0i64, 0i64, 0i64);
        for p in &v {
            let mut s = String::with_capacity(256);
            s.push_str("{\"id\": ");
            pyjson::text(id, &mut s);
            for (k, x) in [("pagina", titlu), ("sectiune", &p.sectiune), ("text", &p.text),
                           ("explicatie", &p.explicatie), ("traducere", &p.traducere)] {
                s.push_str(", \"");
                s.push_str(k);
                s.push_str("\": ");
                pyjson::text(x, &mut s);
            }
            s.push_str(", \"note\": [");
            for (i, x) in p.note.iter().enumerate() {
                if i > 0 {
                    s.push_str(", ");
                }
                pyjson::text(x, &mut s);
            }
            s.push(']');
            if plin {
                let g = proverbe::goluri(p);
                s.push_str(&format!(", \"goluri\": {}", g));
                goluri += g as u64;
                if g > 0 {
                    cu_goluri += 1;
                }
            }
            s.push_str("}\n");
            o.write_all(s.as_bytes()).unwrap_or_else(|e| opreste(&e.to_string()));
            pe += 1;
            if !p.explicatie.is_empty() {
                pe_e += 1;
            }
            if !p.traducere.is_empty() {
                pe_t += 1;
            }
            litere += (p.text.chars().count() + p.explicatie.chars().count() + p.traducere.chars().count()) as u64;
        }
        n += pe as u64;
        cu_expl += pe_e as u64;
        cu_trad += pe_t as u64;
        pe_pagina.push(Json::obiect(vec![("pagina", Json::text(titlu)), ("proverbe", Json::Int(pe)),
            ("cu_explicatie", Json::Int(pe_e)), ("cu_traducere", Json::Int(pe_t))]));
    }
    o.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    let desf = if plin { pachet_kronos::plin::DESFACERE_PLIN } else { pachet_kronos::wikitext::DESFACERE };
    let mut man = vec![
        ("reguli", Json::text(proverbe::REGULI)),
        ("desfacere", Json::text(desf)),
        ("arhiva", Json::obiect(vec![("fisier", Json::Text(pyjson::nume_cale(&arh))), ("octeti", Json::Int(c.octeti as i64)),
            ("sha256", Json::Text(c.sha256.clone())), ("articole", Json::Int(c.articole as i64))])),
        ("categorie", Json::text(&cat)),
        ("pagini", Json::Int(pagini.len() as i64)),
        ("proverbe", Json::Int(n as i64)),
        ("cu_explicatie", Json::Int(cu_expl as i64)),
        ("cu_traducere", Json::Int(cu_trad as i64)),
        ("litere", Json::Int(litere as i64)),
    ];
    if plin {
        man.push(("goluri", Json::Int(goluri as i64)));
        man.push(("proverbe_cu_goluri", Json::Int(cu_goluri as i64)));
    }
    man.push(("pe_pagina", Json::Lista(pe_pagina)));
    let man = Json::obiect(man);
    fs::write(dir.join("manifest.json"), pyjson::scrie_cu_indent(&man, 1) + "\n").unwrap_or_else(|e| opreste(&e.to_string()));
    eprintln!("pagini {} · proverbe {} · cu explicație {} · cu traducere {}{}", pagini.len(), n, cu_expl, cu_trad,
        if plin { format!(" · […] {} în {} proverbe", goluri, cu_goluri) } else { String::new() });
}
