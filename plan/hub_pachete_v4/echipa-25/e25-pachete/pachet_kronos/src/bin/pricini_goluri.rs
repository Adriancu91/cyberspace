//! `pricini_goluri` (runda 18, `../../RAMASE.md` §3): de ce rămân golurile `[…]` după desfacerea plină. Pentru fiecare
//! șablon care lasă un gol: câte goluri în fraze și câte în celulele tabelelor, în câte articole, și **ce fel de pagină
//! „Format:” are** (citită din aceeași arhivă, cu redirecționările urmate), ca să se vadă ce se mai poate desface sigur:
//! - `wikidata`: valoarea vine la afișare din Wikidata (`#invoke` cu „Wikidata” sau `#property` / `#statements`) — nu e
//!   în arhivă, nu se poate fără a doua sursă;
//! - `modul`: un `#invoke` (program Lua) — s-ar putea doar rescriind modulul;
//! - `functii`: `#if` / `#switch` / `#ifeq` / `#expr` … fără module — se poate, dacă scriem funcțiile;
//! - `simplu`: text cu parametri `{{{1}}}`, fără funcții — se poate desface sigur, înlocuind parametrii (ca MediaWiki);
//! - `functie`: e o funcție a analizorului (`#if:`, `#invoke:` scrise direct în articol);
//! - `lipsa`: nu are pagină în arhivă.
//!
//! ```text
//! pricini_goluri <arhiva.xml.bz2> [--top N] > pricini.json
//! ```
//! Pe ieșire doar numere și nume de șabloane.

mod comun;

use std::collections::HashMap;
use std::io::Write;

use pachet_kronos::plin;

#[derive(Default, Clone)]
struct Pe {
    text: u64,
    tabel: u64,
    articole_text: u64,
    articole: u64,
}

fn cheie_format(titlu: &str) -> Option<String> {
    let r = titlu.strip_prefix("Format:").or_else(|| titlu.strip_prefix("Template:"))?;
    Some(plin::nume(r))
}

/// Corpul unei pagini de șablon, fără `<noinclude>…</noinclude>` (ce se vede la includere).
fn corp(t: &str) -> String {
    let mut o = String::new();
    let mut r = t;
    while let Some(k) = r.find("<noinclude>") {
        o.push_str(&r[..k]);
        match r[k..].find("</noinclude>") {
            Some(z) => r = &r[k + z + "</noinclude>".len()..],
            None => {
                r = "";
                break;
            }
        }
    }
    o.push_str(r);
    o.replace("<includeonly>", "").replace("</includeonly>", "")
}

fn fel(nume: &str, formate: &HashMap<String, String>, redir: &HashMap<String, String>) -> &'static str {
    if nume.starts_with('#') || nume.ends_with(':') {
        return "functie";
    }
    let mut n = nume.to_string();
    for _ in 0..4 {
        if let Some(r) = redir.get(&n) {
            n = r.clone();
            continue;
        }
        break;
    }
    let Some(t) = formate.get(&n) else { return "lipsa" };
    let c = corp(t);
    let m = c.to_lowercase();
    if m.contains("#property") || m.contains("#statements") || (m.contains("#invoke:") && m.contains("wikidata")) {
        "wikidata"
    } else if m.contains("#invoke:") {
        "modul"
    } else if ["{{#if", "{{#switch", "{{#expr", "{{#time", "{{#tag", "{{#iferror", "{{#titleparts", "{{#rel2abs"]
        .iter()
        .any(|x| m.contains(x))
    {
        "functii"
    } else {
        "simplu"
    }
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let mut arhiva = None;
    let mut top = 40usize;
    let mut i = 0;
    while i < a.len() {
        if a[i] == "--top" {
            top = a[i + 1].parse().unwrap();
            i += 1;
        } else {
            arhiva = Some(a[i].clone());
        }
        i += 1;
    }
    let Some(arhiva) = arhiva else {
        eprintln!("pricini_goluri <arhiva.xml.bz2> [--top N]");
        std::process::exit(2)
    };
    let mut formate: HashMap<String, String> = HashMap::new();
    let mut redir: HashMap<String, String> = HashMap::new();
    let mut pe: HashMap<String, Pe> = HashMap::new();
    let (mut tot_text, mut tot_tabel, mut articole) = (0u64, 0u64, 0u64);
    let r = comun::pagini_din_arhiva(&arhiva, |p| {
        if p.ns == "10" {
            if let Some(k) = cheie_format(&p.titlu) {
                match &p.redirect {
                    Some(r) => {
                        if let Some(d) = cheie_format(r) {
                            redir.insert(k, d);
                        }
                    }
                    None => {
                        formate.insert(k, p.text.clone());
                    }
                }
            }
            return Ok(());
        }
        if !p.e_articol() {
            return Ok(());
        }
        articole += 1;
        let d = plin::desface_plin(&p.text);
        let mut vazute: HashMap<&str, bool> = HashMap::new();
        for (n, &t) in d.nume_goluri.iter().zip(&d.goluri_in_tabel) {
            let e = pe.entry(n.clone()).or_default();
            if t {
                e.tabel += 1;
                tot_tabel += 1;
            } else {
                e.text += 1;
                tot_text += 1;
            }
            let v = vazute.entry(n.as_str()).or_insert(false);
            if !*v {
                e.articole += 1;
            }
            if !t && !*v {
                e.articole_text += 1;
                *v = true;
            }
        }
        Ok(())
    });
    if let Err(e) = r {
        eprintln!("pricini_goluri: {}", e);
        std::process::exit(1);
    }
    let mut v: Vec<(String, Pe, &'static str)> = pe.into_iter().map(|(n, x)| { let f = fel(&n, &formate, &redir); (n, x, f) }).collect();
    let mut pe_fel: HashMap<&str, (u64, u64, u64)> = HashMap::new();
    for (_, x, f) in &v {
        let e = pe_fel.entry(f).or_default();
        e.0 += x.text;
        e.1 += x.tabel;
        e.2 += 1;
    }
    v.sort_by(|a, b| b.1.text.cmp(&a.1.text).then(a.0.cmp(&b.0)));
    let js = |s: &str| format!("\"{}\"", s.replace('\\', "\\\\").replace('"', "\\\""));
    let mut o = format!(
        "{{\n  \"articole\": {},\n  \"pagini_format\": {},\n  \"redirectionari_format\": {},\n  \"goluri_in_fraze\": {},\n  \"goluri_in_tabele\": {},\n  \"sabloane_diferite\": {},\n  \"pe_fel\": {{",
        articole, formate.len(), redir.len(), tot_text, tot_tabel, v.len()
    );
    let mut f: Vec<_> = pe_fel.into_iter().collect();
    f.sort_by(|a, b| b.1 .0.cmp(&a.1 .0));
    o += &f.iter().map(|(k, x)| format!("\n    {}: {{\"in_fraze\": {}, \"in_tabele\": {}, \"sabloane\": {}}}", js(k), x.0, x.1, x.2)).collect::<Vec<_>>().join(",");
    o += "\n  },\n  \"primele_in_fraze\": [";
    o += &v.iter().take(top).map(|(n, x, f)| format!("\n    [{}, {}, {}, {}, {}]", js(n), x.text, x.articole_text, x.tabel, js(f))).collect::<Vec<_>>().join(",");
    v.sort_by(|a, b| b.1.tabel.cmp(&a.1.tabel).then(a.0.cmp(&b.0)));
    o += "\n  ],\n  \"primele_in_tabele\": [";
    o += &v.iter().take(top).map(|(n, x, f)| format!("\n    [{}, {}, {}, {}]", js(n), x.tabel, x.articole, js(f))).collect::<Vec<_>>().join(",");
    o += "\n  ]\n}\n";
    std::io::stdout().write_all(o.as_bytes()).unwrap();
}
