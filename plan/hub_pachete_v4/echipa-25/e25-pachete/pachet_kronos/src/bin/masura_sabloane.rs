//! `masura_sabloane`: cât pierde desfacerea de azi (forma W2) din tabele și din șabloanele puse în fraze, și cât rămâne
//! după desfacerea plină (`pachet_kronos::plin`); runda a șaptesprezecea, `../../TABELE-SABLOANE.md`.
//!
//! ```text
//! masura_sabloane <arhiva.xml.bz2> [--sabloane formate.jsonl] [--proba proba30.jsonl] [--top N] > masura.json
//! ```
//! Pe ieșire doar numere și nume de șabloane (niciun text de articol). `--sabloane`: paginile din spațiul „Format:”
//! (pentru citirea regulilor); `--proba`: cele 30 de articole ale probei, alese după regula din TABELE-SABLOANE.md §1.

mod comun;

use std::collections::{BTreeMap, HashMap, HashSet};
use std::io::Write;

use pachet_kronos::plin;
use pachet_kronos::xml_wiki::rand_jsonl;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let mut arhiva = None;
    let (mut sab, mut proba, mut top) = (None, None, 30usize);
    let mut i = 0;
    while i < a.len() {
        match a[i].as_str() {
            "--sabloane" => { sab = Some(a[i + 1].clone()); i += 1; }
            "--proba" => { proba = Some(a[i + 1].clone()); i += 1; }
            "--top" => { top = a[i + 1].parse().unwrap(); i += 1; }
            x => arhiva = Some(x.to_string()),
        }
        i += 1;
    }
    let Some(arhiva) = arhiva else {
        eprintln!("masura_sabloane <arhiva.xml.bz2> [--sabloane f.jsonl] [--proba f.jsonl] [--top N]");
        std::process::exit(2)
    };
    let mut fs = sab.map(|f| std::io::BufWriter::new(std::fs::File::create(f).unwrap()));
    let mut fp = proba.map(|f| std::io::BufWriter::new(std::fs::File::create(f).unwrap()));
    let mut n: BTreeMap<&str, u64> = BTreeMap::new();
    let mut pe_nume: HashMap<String, (u64, u64)> = HashMap::new(); // (goluri, articole)
    let mut ramase: HashMap<String, u64> = HashMap::new();
    let (mut luate_lista, mut luate_tabel, mut luate_gol) = (0, 0, 0);
    let r = comun::pagini_din_arhiva(&arhiva, |p| {
        if p.ns == "10" {
            if let Some(f) = fs.as_mut() {
                f.write_all(rand_jsonl(&p.id, &p.titlu, &p.text).as_bytes()).unwrap();
            }
            return Ok(());
        }
        if !p.e_articol() {
            return Ok(());
        }
        *n.entry("articole").or_default() += 1;
        let m = plin::masoara(&p.text);
        let corp = plin::litere_corp_w2(&p.text);
        if m.tabele > 0 {
            *n.entry("articole_cu_tabel").or_default() += 1;
            *n.entry("tabele").or_default() += m.tabele as u64;
            if corp < plin::PRAG_SCHELET && m.litere_tabele > corp {
                *n.entry("schelet_inainte").or_default() += 1;
            }
            if m.litere_tabele > corp {
                *n.entry("articole_tabel_mai_mult_decat_textul").or_default() += 1;
            }
        }
        if !m.goluri.is_empty() {
            *n.entry("articole_cu_gol").or_default() += 1;
            *n.entry("goluri").or_default() += m.goluri.len() as u64;
            let fraze: HashSet<(usize, usize)> = m.goluri.iter().map(|g| (g.1, g.2)).collect();
            *n.entry("fraze_cu_gol").or_default() += fraze.len() as u64;
            let mut vazute = HashSet::new();
            for g in &m.goluri {
                let e = pe_nume.entry(g.0.clone()).or_default();
                e.0 += 1;
                if vazute.insert(g.0.clone()) {
                    e.1 += 1;
                }
            }
        }
        let d = plin::desface_plin(&p.text);
        // cât e atins: articolele al căror text se schimbă și literele câștigate (fără cele din [GOL])
        let vechi = pachet_kronos::wikitext::desface(&p.text);
        let lit = |x: &str| x.chars().filter(|c| c.is_alphabetic()).count() as u64;
        let (lv, ln) = (lit(&vechi), lit(&d.text));
        *n.entry("litere_inainte").or_default() += lv;
        *n.entry("litere_dupa").or_default() += ln;
        if d.text != vechi {
            *n.entry("articole_schimbate").or_default() += 1;
            if d.tabele == 0 {
                *n.entry("articole_schimbate_fara_tabel").or_default() += 1;
            }
        }
        if d.goluri > 0 {
            *n.entry("dupa_articole_cu_gol").or_default() += 1;
            *n.entry("dupa_goluri").or_default() += d.goluri as u64;
            *n.entry("dupa_goluri_in_tabele").or_default() += d.goluri_tabel as u64;
            if d.goluri > d.goluri_tabel {
                *n.entry("dupa_articole_cu_gol_in_text").or_default() += 1;
            }
            for g in &d.nume_goluri {
                *ramase.entry(g.clone()).or_default() += 1;
            }
        }
        if d.schelet {
            *n.entry("dupa_schelet").or_default() += 1;
        }
        *n.entry("dupa_tabele_desfacute").or_default() += d.tabele as u64;
        *n.entry("dupa_tabele_complexe").or_default() += d.tabele_complexe as u64;
        *n.entry("dupa_randuri_tabel").or_default() += d.randuri_tabel as u64;
        *n.entry("dupa_sabloane_desfacute").or_default() += d.sabloane_desfacute as u64;
        // proba de 30 (TABELE-SABLOANE.md §1): id divizibil cu 101, primele 10 din fiecare fel, în ordinea arhivei
        if let Some(f) = fp.as_mut() {
            let id: u64 = p.id.parse().unwrap_or(1);
            if id % 101 == 0 {
                let lista = p.titlu.starts_with("Listă") || p.titlu.starts_with("Lista ");
                let fel = if lista && m.tabele > 0 && luate_lista < 10 {
                    luate_lista += 1;
                    Some("lista")
                } else if !lista && m.tabele > 0 && luate_tabel < 10 {
                    luate_tabel += 1;
                    Some("tabel")
                } else if m.tabele == 0 && m.goluri.len() >= 3 && luate_gol < 10 {
                    luate_gol += 1;
                    Some("gol")
                } else {
                    None
                };
                if let Some(fel) = fel {
                    f.write_all(rand_jsonl(&format!("{}:{}", fel, p.id), &p.titlu, &p.text).as_bytes()).unwrap();
                }
            }
        }
        Ok(())
    });
    let c = match r {
        Ok(c) => c,
        Err(e) => {
            eprintln!("masura_sabloane: {}", e);
            std::process::exit(1)
        }
    };
    let mut v: Vec<(String, (u64, u64))> = pe_nume.into_iter().collect();
    v.sort_by(|a, b| b.1 .0.cmp(&a.1 .0).then(a.0.cmp(&b.0)));
    let mut w: Vec<(String, u64)> = ramase.into_iter().collect();
    w.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));
    let mut o = String::from("{\n");
    o += &format!("  \"arhiva\": {{\"octeti\": {}, \"sha256\": \"{}\", \"pagini\": {}}},\n", c.octeti, c.sha256, c.pagini);
    for (k, x) in &n {
        o += &format!("  \"{}\": {},\n", k, x);
    }
    let js = |s: &str| s.replace('\\', "\\\\").replace('"', "\\\"");
    o += "  \"primele_goluri\": [\n";
    for (k, (nm, (g, ar))) in v.iter().take(top).enumerate() {
        o += &format!("    [\"{}\", {}, {}]{}\n", js(nm), g, ar, if k + 1 < top.min(v.len()) { "," } else { "" });
    }
    o += "  ],\n  \"dupa_primele_goluri\": [\n";
    for (k, (nm, g)) in w.iter().take(top).enumerate() {
        o += &format!("    [\"{}\", {}]{}\n", js(nm), g, if k + 1 < top.min(w.len()) { "," } else { "" });
    }
    o += "  ]\n}\n";
    print!("{}", o);
}
