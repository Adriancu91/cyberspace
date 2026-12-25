//! `texte_vechi`: arhiva bibliotecii libere de texte vechi (`rowikisource-…-pages-articles….xml.bz2`) → textele din
//! spațiul principal (`texte.jsonl`), cu bucățile din paginile scanate, și `manifest.json` cu ce s-a luat și ce s-a
//! pierdut. Regulile: `../TEXTE-VECHI.md` (`pachet_kronos::texte_vechi`).
//!
//! ```text
//! cargo run --release --bin texte_vechi -- --arhiva rowikisource-…-pages-articles-multistream.xml.bz2
//!     --iesire <dosar gol> [--sha256-sursa <suma>]
//! ```
//! Un rând din `texte.jsonl`: `{"id", "title", "autor", "traducator", "licente", "categorii", "ortografie_veche", "text"}`.
//! `--an <an>` (implicit 2026): anul față de care se citesc paginile `Autor:` cu `{{Copyvio|an}}`.
//!
//! Runda a șaisprezecea — regula celor 70 de ani (`../TEXTE-VECHI.md` §5, `pachet_kronos::drepturi`): cu
//! `--categorylinks <…-categorylinks.sql.gz> --linktarget <…-linktarget.sql.gz>` (tabelele publice ale sitului, din
//! aceeași zi) fiecare rând are în plus `autor_deces`, `traducator_deces`, `publicare` (`[an, an]` sau `null`), `anonim`,
//! `traducere`, `regula_70` (`intra` / `nu_intra` / `neclar`) și `motiv_70`; `regula_70.tsv` = id, titlu, verdict, motiv;
//! în `manifest.json`, tabelul pe verdicte și pe motive. „Neclar” = nu intră (nota centrului, 24 dec 18:01).

mod comun;

use std::collections::BTreeMap;
use std::fs;
use std::io::{BufWriter, Write};
use std::path::PathBuf;

use pachet_kronos::json::Json;
use pachet_kronos::pyjson;
use pachet_kronos::drepturi;
use pachet_kronos::texte_vechi::{self, Biblioteca, Urme};

fn ia(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1).cloned())
}

fn opreste(m: &str) -> ! {
    eprintln!("texte_vechi: {}", m);
    std::process::exit(1)
}

/// Sub câte litere (după desfacere) un text nu se ia.
const MINIM_LITERE: usize = 100;
/// De la ce parte din text în legături pagina e un cuprins.
const CUPRINS: f64 = 0.5;

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (Some(arh), Some(ies)) = (ia(&a, "--arhiva"), ia(&a, "--iesire")) else {
        eprintln!("texte_vechi --arhiva <arhiva.xml.bz2> --iesire <dosar> [--sha256-sursa <suma>]");
        std::process::exit(2)
    };
    let dir = PathBuf::from(&ies);
    for f in ["texte.jsonl", "manifest.json"] {
        if dir.join(f).exists() {
            opreste(&format!("{} există deja: nu scriu peste el", dir.join(f).display()));
        }
    }
    let mut bib = Biblioteca::default();
    let mut principale: Vec<(String, String, String)> = Vec::new();
    // regula celor 70 de ani: paginile `Autor:` (titlu normalizat → id), redirecționările lor, paginile de categorie
    let mut autori_id: BTreeMap<String, u64> = BTreeMap::new();
    let mut autori_redirect: BTreeMap<String, String> = BTreeMap::new();
    let mut categorii_id: BTreeMap<u64, String> = BTreeMap::new();
    let mut redirect_principale = 0u64;
    let mut pe_spatii: BTreeMap<String, u64> = BTreeMap::new();
    let c = comun::pagini_din_arhiva(&arh, |p| {
        *pe_spatii.entry(p.ns.clone()).or_default() += 1;
        if p.ns == "0" {
            if p.redirect.is_some() {
                redirect_principale += 1;
            } else {
                principale.push((p.id.clone(), p.titlu.clone(), p.text.clone()));
            }
        } else {
            let fara = |t: &str| pachet_kronos::categorii::normalizeaza(t.split_once(':').map(|x| x.1).unwrap_or(t));
            if p.ns == "102" {
                match &p.redirect {
                    Some(r) => {
                        autori_redirect.insert(fara(&p.titlu), fara(r));
                    }
                    None => {
                        autori_id.insert(fara(&p.titlu), p.id.parse().unwrap_or(0));
                    }
                }
            }
            if p.ns == "14" {
                categorii_id.insert(p.id.parse().unwrap_or(0), fara(&p.titlu));
            }
            bib.adauga(&p.ns, &p.titlu, &p.text, p.redirect.as_deref());
        }
        Ok(())
    }).unwrap_or_else(|e| opreste(&e));
    if let Some(s) = ia(&a, "--sha256-sursa") {
        if s != c.sha256 {
            opreste(&format!("{}: suma e {}, nu {}", arh, c.sha256, s));
        }
    }
    let citeste_sql = |cale: &str| -> Vec<u8> {
        let b = fs::read(cale).unwrap_or_else(|e| opreste(&format!("{}: {}", cale, e)));
        if cale.ends_with(".gz") {
            pachet_kronos::inflate::gzip(&b).unwrap_or_else(|e| opreste(&format!("{}: {}", cale, e)))
        } else {
            b
        }
    };
    let cat_sql = match (ia(&a, "--categorylinks"), ia(&a, "--linktarget")) {
        (Some(c), Some(l)) => {
            let m = drepturi::categorii_din_sql(&citeste_sql(&c), &citeste_sql(&l)).unwrap_or_else(|e| opreste(&e));
            Some((m, pyjson::nume_cale(&c), pyjson::nume_cale(&l)))
        }
        (None, None) => None,
        _ => opreste("--categorylinks și --linktarget se dau împreună"),
    };
    let gol: Vec<String> = Vec::new();
    let cats = |id: u64| -> &Vec<String> { cat_sql.as_ref().and_then(|(m, _, _)| m.get(&id)).unwrap_or(&gol) };
    let nat: std::collections::BTreeSet<String> = categorii_id
        .iter()
        .filter(|(id, _)| cats(**id).iter().any(|c| c == "Autori după naționalitate"))
        .map(|(_, t)| t.clone())
        .collect();
    let autor_cats = |nume: &str| -> Option<&Vec<String>> {
        let mut k = pachet_kronos::categorii::normalizeaza(nume);
        for _ in 0..4 {
            match autori_redirect.get(&k) {
                Some(r) => k = r.clone(),
                None => break,
            }
        }
        autori_id.get(&k).map(|id| cats(*id))
    };
    let mut pe_verdict: BTreeMap<&str, (u64, u64)> = BTreeMap::new();
    let mut pe_motiv: BTreeMap<&str, u64> = BTreeMap::new();
    let (mut cu_an_autor, mut cu_pagina_autor) = (0u64, 0u64);
    fs::create_dir_all(&dir).unwrap_or_else(|e| opreste(&e.to_string()));
    let mut o70 = cat_sql.as_ref().map(|_| BufWriter::new(fs::File::create(dir.join("regula_70.tsv"))
        .unwrap_or_else(|e| opreste(&e.to_string()))));
    let mut o = BufWriter::new(fs::File::create(dir.join("texte.jsonl")).unwrap_or_else(|e| opreste(&e.to_string())));

    let mut afara: BTreeMap<&str, (u64, u64)> = BTreeMap::new(); // motiv → (texte, octeți de wikitext)
    let mut tot = Urme::default();
    let (mut luate, mut litere, mut octeti, mut cu_poezie, mut veche, mut cu_autor, mut cu_traducator) =
        (0u64, 0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    let (mut din_scanate, mut tabele_luate, mut fara_licenta) = (0u64, 0u64, 0u64);
    let mut pe_licenta: BTreeMap<String, u64> = BTreeMap::new();
    let an: u32 = ia(&a, "--an").map(|x| x.parse().unwrap_or_else(|_| opreste("--an trebuie să fie un an"))).unwrap_or(2026);
    let calitati = {
        let mut m: BTreeMap<u8, u64> = BTreeMap::new();
        for s in bib.scanate.values() {
            *m.entry(s.calitate).or_default() += 1;
        }
        m
    };
    for (id, titlu, w) in &principale {
        let mut scoate = |m: &'static str| {
            let e = afara.entry(m).or_default();
            e.0 += 1;
            e.1 += w.len() as u64;
        };
        if bib.e_dezambiguizare(w) {
            scoate("dezambiguizare");
            continue;
        }
        let (autor, trad) = bib.antet(w);
        let sub_drepturi = |x: &str| !x.is_empty() && bib.protejati.get(&pachet_kronos::categorii::normalizeaza(x))
            .map_or(false, |&y| y == 0 || y > an);
        if sub_drepturi(&autor) || sub_drepturi(&trad) {
            scoate("autor sau traducător încă sub drepturi (pagina Autor: are {{Copyvio|an}})");
            continue;
        }
        let (t, u) = bib.text(w);
        tot.pages += u.pages;
        tot.pagini_aduse += u.pagini_aduse;
        tot.pagini_lipsa += u.pagini_lipsa;
        tot.pagini_necorectate += u.pagini_necorectate;
        tot.pages_necitite += u.pages_necitite;
        if u.pagini_necorectate > 0 {
            scoate("pagini scanate necorectate");
            continue;
        }
        if u.pagini_lipsa > 0 || u.pages_necitite > 0 {
            scoate("pagini scanate lipsă sau eticheta pages necitită");
            continue;
        }
        if u.pages == 0 && texte_vechi::parte_legaturi(w) >= CUPRINS {
            scoate("cuprins (jumătate sau mai mult din text în legături)");
            continue;
        }
        let n = t.chars().filter(|c| !c.is_whitespace()).count();
        if n < MINIM_LITERE {
            scoate("prea scurt (sub 100 de litere după desfacere)");
            continue;
        }
        let lic = bib.licente_pagina(w);
        if lic.is_empty() {
            fara_licenta += 1;
        }
        for l in &lic {
            *pe_licenta.entry(l.clone()).or_default() += 1;
        }
        tot.semne_scanare += u.semne_scanare;
        tot.cuvinte_lipite += u.cuvinte_lipite;
        tot.formate_pastrate += u.formate_pastrate;
        tabele_luate += u.tabele;
        if u.pages > 0 {
            din_scanate += 1;
        }
        if !autor.is_empty() {
            cu_autor += 1;
        }
        if !trad.is_empty() {
            cu_traducator += 1;
        }
        // regula celor 70 de ani
        let r70 = cat_sql.as_ref().map(|_| {
            let (a1, a2, tr, an_antet, niciunul) = bib.antet_drepturi(w);
            let cats_text = cats(id.parse().unwrap_or(0));
            let anonim_nume = |x: &str| {
                let m = x.to_lowercase();
                ["anonim", "anonimă", "anonime", "necunoscut", "autor necunoscut", "anonymous", "popular", "populară",
                 "folclor", "creație populară", "creaţie populară"].contains(&m.trim())
            };
            let mut f = drepturi::Fapte::default();
            f.anonim = niciunul || anonim_nume(&a1)
                || cats_text.iter().any(|c| c == "Lucrări anonime" || c == "Autor Neidentificat" || c == "Autor neidentificat");
            if !f.anonim {
                for x in [&a1, &a2] {
                    if !x.is_empty() && !anonim_nume(x) {
                        f.autori.push(x.clone());
                        let c = autor_cats(x);
                        if c.is_some() {
                            cu_pagina_autor += 1;
                        }
                        let d = c.and_then(|c| drepturi::an_deces(c));
                        if d.is_some() {
                            cu_an_autor += 1;
                        }
                        f.autori_deces.push(d);
                        if let Some(c) = c {
                            if c.iter().any(|x| x == "Autori ale căror opere nu sunt în domeniul public") {
                                f.autor_sub_drepturi = true;
                            }
                            let (roman, strain) = drepturi::nationalitati(&nat, c);
                            if strain && !roman {
                                f.autor_strain = true;
                            }
                        }
                    }
                }
            }
            f.traducator = tr.clone();
            if !tr.is_empty() {
                let c = autor_cats(&tr);
                f.traducator_deces = c.and_then(|c| drepturi::an_deces(c));
                f.traducator_sub_drepturi = c.is_some_and(|c| c.iter().any(|x| x == "Autori ale căror opere nu sunt în domeniul public"));
            }
            f.traducere = !tr.is_empty() || cats_text.iter().any(|c| c.starts_with("Traduceri"));
            f.publicare = drepturi::an_publicare(cats_text, &an_antet);
            f.biblia = titlu == "Biblia" || titlu.starts_with("Biblia/");
            let (v, m) = drepturi::judeca(&f, an);
            let e = pe_verdict.entry(v.nume()).or_default();
            e.0 += 1;
            e.1 += t.len() as u64;
            *pe_motiv.entry(m).or_default() += 1;
            (f, v, m)
        });
        let v = texte_vechi::ortografie_veche(&t);
        if v {
            veche += 1;
        }
        if w.to_ascii_lowercase().contains("<poem") || w.to_ascii_lowercase().contains("{{ppoem") {
            cu_poezie += 1;
        }
        luate += 1;
        litere += t.chars().count() as u64;
        octeti += t.len() as u64;
        let mut s = String::with_capacity(t.len() + 128);
        s.push_str("{\"id\": ");
        pyjson::text(id, &mut s);
        s.push_str(", \"title\": ");
        pyjson::text(titlu, &mut s);
        s.push_str(", \"autor\": ");
        pyjson::text(&autor, &mut s);
        s.push_str(", \"traducator\": ");
        pyjson::text(&trad, &mut s);
        s.push_str(", \"licente\": [");
        for (i, l) in lic.iter().enumerate() {
            if i > 0 {
                s.push_str(", ");
            }
            pyjson::text(l, &mut s);
        }
        s.push(']');
        s.push_str(", \"categorii\": [");
        for (i, l) in pachet_kronos::categorii::din_text(w).iter().enumerate() {
            if i > 0 {
                s.push_str(", ");
            }
            pyjson::text(l, &mut s);
        }
        s.push(']');
        s.push_str(if v { ", \"ortografie_veche\": true" } else { ", \"ortografie_veche\": false" });
        if let Some((f, verdict, motiv)) = &r70 {
            let ani = |x: Option<drepturi::Ani>| match x {
                Some((p, q)) => format!("[{}, {}]", p, q),
                None => String::from("null"),
            };
            let ad: Vec<String> = f.autori_deces.iter().map(|x| ani(*x)).collect();
            s.push_str(&format!(", \"autor_deces\": [{}], \"traducator_deces\": {}, \"publicare\": {}, \"anonim\": {}, \
                \"traducere\": {}, \"regula_70\": \"{}\", \"motiv_70\": \"{}\"", ad.join(", "), ani(f.traducator_deces),
                ani(f.publicare), f.anonim, f.traducere, verdict.nume(), motiv));
            if let Some(w70) = o70.as_mut() {
                let l = format!("{}\t{}\t{}\t{}\n", id, titlu.replace(['\t', '\n'], " "), verdict.nume(), motiv);
                w70.write_all(l.as_bytes()).unwrap_or_else(|e| opreste(&e.to_string()));
            }
        }
        s.push_str(", \"text\": ");
        pyjson::text(&t, &mut s);
        s.push_str("}\n");
        o.write_all(s.as_bytes()).unwrap_or_else(|e| opreste(&e.to_string()));
    }
    o.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    if let Some(w70) = o70.as_mut() {
        w70.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    }
    let regula = match &cat_sql {
        None => Json::Nul,
        Some((m, c, l)) => Json::obiect(vec![
            ("regula", Json::text("intră dacă autorul (și traducătorul) au murit de peste 70 de ani (moartea + 70 < an), \
                sau textul e fără nume și publicat acum peste 70 de ani; traducere fără traducător, Biblia 1982 — nu; \
                neclar = nu intră")),
            ("categorylinks", Json::Text(c.clone())),
            ("linktarget", Json::Text(l.clone())),
            ("pagini_cu_categorii_in_tabel", Json::Int(m.len() as i64)),
            ("pagini_autor", Json::Int(autori_id.len() as i64)),
            ("pagini_autor_cu_an_al_mortii", Json::Int(autori_id.values().filter(|id| drepturi::an_deces(cats(**id)).is_some()).count() as i64)),
            ("nationalitati", Json::Int(nat.len() as i64)),
            ("autori_scrisi_cu_pagina", Json::Int(cu_pagina_autor as i64)),
            ("autori_scrisi_cu_an_al_mortii", Json::Int(cu_an_autor as i64)),
            ("pe_verdict", Json::Obiect(pe_verdict.iter().map(|(k, (n, b))| (String::from(*k), Json::obiect(vec![
                ("texte", Json::Int(*n as i64)), ("octeti", Json::Int(*b as i64))]))).collect())),
            ("pe_motiv", Json::Obiect(pe_motiv.iter().map(|(k, n)| (String::from(*k), Json::Int(*n as i64))).collect())),
        ]),
    };
    let man = Json::obiect(vec![
        ("reguli", Json::text(texte_vechi::REGULI)),
        ("desfacere", Json::text(pachet_kronos::wikitext::DESFACERE)),
        ("arhiva", Json::obiect(vec![
            ("fisier", Json::Text(pyjson::nume_cale(&arh))),
            ("octeti", Json::Int(c.octeti as i64)),
            ("sha256", Json::Text(c.sha256.clone())),
            ("pagini", Json::Int(c.pagini as i64)),
        ])),
        ("pagini_pe_spatii", Json::Obiect(pe_spatii.into_iter().map(|(k, v)| (k, Json::Int(v as i64))).collect())),
        ("pagini_scanate_pe_calitate", Json::Obiect(calitati.into_iter()
            .map(|(k, v)| (if k == 255 { String::from("fara") } else { k.to_string() }, Json::Int(v as i64))).collect())),
        ("principale_redirectionari", Json::Int(redirect_principale as i64)),
        ("principale", Json::Int(principale.len() as i64)),
        ("luate", Json::Int(luate as i64)),
        ("luate_litere", Json::Int(litere as i64)),
        ("luate_octeti", Json::Int(octeti as i64)),
        ("luate_din_pagini_scanate", Json::Int(din_scanate as i64)),
        ("luate_cu_poezie", Json::Int(cu_poezie as i64)),
        ("luate_cu_autor", Json::Int(cu_autor as i64)),
        ("luate_cu_traducator", Json::Int(cu_traducator as i64)),
        ("luate_cu_ortografie_veche", Json::Int(veche as i64)),
        ("an_pentru_drepturi", Json::Int(an as i64)),
        ("autori_cu_copyvio", Json::Int(bib.protejati.len() as i64)),
        ("formate_de_licenta", Json::Int(bib.licente.len() as i64)),
        ("luate_fara_format_de_licenta_in_pagina", Json::Int(fara_licenta as i64)),
        ("luate_pe_licenta", Json::Obiect(pe_licenta.into_iter().map(|(k, v)| (k, Json::Int(v as i64))).collect())),
        ("luate_semne_de_scanare_scoase", Json::Int(tot.semne_scanare as i64)),
        ("luate_tabele_pierdute", Json::Int(tabele_luate as i64)),
        ("luate_cuvinte_lipite_intre_pagini", Json::Int(tot.cuvinte_lipite as i64)),
        ("luate_formate_de_forma_pastrate", Json::Int(tot.formate_pastrate as i64)),
        ("etichete_pages", Json::Int(tot.pages as i64)),
        ("etichete_pages_necitite", Json::Int(tot.pages_necitite as i64)),
        ("pagini_scanate_aduse", Json::Int(tot.pagini_aduse as i64)),
        ("pagini_scanate_lipsa", Json::Int(tot.pagini_lipsa as i64)),
        ("pagini_scanate_necorectate_cerute", Json::Int(tot.pagini_necorectate as i64)),
        ("scoase", Json::Obiect(afara.into_iter().map(|(k, (n, b))| (String::from(k), Json::obiect(vec![
            ("texte", Json::Int(n as i64)), ("octeti_wikitext", Json::Int(b as i64))]))).collect())),
        ("regula_70_de_ani", regula),
    ]);
    fs::write(dir.join("manifest.json"), pyjson::scrie_cu_indent(&man, 1) + "\n")
        .unwrap_or_else(|e| opreste(&e.to_string()));
    eprintln!("principale {} · luate {} · {} litere", principale.len(), luate, litere);
}
