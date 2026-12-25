//! `formule_masura` (nota centrului 25 dec 03:41, `../../FORMULE.md`): câte formule `<math>` (și `<chem>` / `<ce>`) are
//! arhiva și ce iese din ele la desfacerea plină în cele două feluri: (a) `--formule gol` (implicit, `[…]`) și (b)
//! `--formule latex` (sursa între `\(` … `\)` / `\[` … `\]`).
//!
//! ```text
//! formule_masura <arhiva.xml.bz2> [--exemple N] > formule.json
//! ```
//! Pe ieșire: numere; pe ecranul de erori, primele N rânduri scurte cu formule (felul (a) și (b) unul sub altul), ca să
//! poată fi citite cu ochii. Nimic din textele mari nu se scrie în fișiere.

mod comun;

use std::io::Write;

use pachet_kronos::plin::{desface_plin_cu, Formule, GOL};
use pachet_kronos::wikitext;

#[derive(Default)]
struct N {
    articole: u64,
    articole_cu_formule: u64,
    etichete_math: u64,
    etichete_chem: u64,
    ramase_math: u64,
    ramase_chem: u64,
    bloc: u64,
    goluri_fara_formule: u64,
    goluri_cu_formule: u64,
    texte_cu_goluri_inainte: u64,
    texte_cu_goluri_dupa: u64,
    litere_gol: u64,
    litere_latex: u64,
    octeti_gol: u64,
    octeti_latex: u64,
    latex_identic_cu_gol_fara_formule: u64,
}

fn litere(s: &str) -> u64 {
    s.chars().filter(|c| c.is_alphabetic()).count() as u64
}

fn etichete(w: &str, nume: &str) -> u64 {
    let m = wikitext::fara_comentarii(w).to_ascii_lowercase();
    let ac = format!("<{}", nume);
    let b = m.as_bytes();
    let mut n = 0;
    let mut i = 0;
    while let Some(k) = m[i..].find(&ac) {
        let a = i + k + ac.len();
        if a < b.len() && matches!(b[a], b' ' | b'\t' | b'\n' | b'>') {
            n += 1;
        }
        i = a;
    }
    n
}

fn main() {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    let mut exemple = 0usize;
    if let Some(k) = a.iter().position(|x| x == "--exemple") {
        exemple = a.get(k + 1).and_then(|x| x.parse().ok()).unwrap_or(0);
        a.drain(k..(k + 2).min(a.len()));
    }
    if a.len() != 1 {
        eprintln!("formule_masura <arhiva.xml.bz2> [--exemple N] > formule.json");
        std::process::exit(2);
    }
    let mut n = N::default();
    let mut ex_rand = 0usize;
    let mut ex_bloc = 0usize;
    let mut ex_chem = 0usize;
    let r = comun::articole_din_arhiva(&a[0], |p| {
        n.articole += 1;
        let em = etichete(&p.text, "math");
        let ec = etichete(&p.text, "chem") + etichete(&p.text, "ce");
        let g = desface_plin_cu(&p.text, Formule::Gol);
        if em + ec == 0 {
            n.goluri_fara_formule += g.goluri as u64;
            n.goluri_cu_formule += g.goluri as u64;
            if g.goluri > 0 {
                n.texte_cu_goluri_inainte += 1;
                n.texte_cu_goluri_dupa += 1;
            }
            let l = litere(&g.text);
            n.litere_gol += l;
            n.litere_latex += l;
            n.octeti_gol += g.text.len() as u64;
            n.octeti_latex += g.text.len() as u64;
            return Ok(());
        }
        let x = desface_plin_cu(&p.text, Formule::Latex);
        n.articole_cu_formule += 1;
        n.etichete_math += em;
        n.etichete_chem += ec;
        n.ramase_math += g.formule_math as u64;
        n.ramase_chem += g.formule_chem as u64;
        n.bloc += g.formule_bloc as u64;
        let fg = (g.formule_math + g.formule_chem) as u64;
        n.goluri_cu_formule += g.goluri as u64;
        n.goluri_fara_formule += g.goluri as u64 - fg;
        if g.goluri as u64 > fg {
            n.texte_cu_goluri_inainte += 1;
        }
        if g.goluri > 0 {
            n.texte_cu_goluri_dupa += 1;
        }
        n.litere_gol += litere(&g.text);
        n.litere_latex += litere(&x.text);
        n.octeti_gol += g.text.len() as u64;
        n.octeti_latex += x.text.len() as u64;
        if (x.formule_math, x.formule_chem, x.formule_bloc) == (g.formule_math, g.formule_chem, g.formule_bloc) {
            n.latex_identic_cu_gol_fara_formule += 1;
        }
        // exemplele: rânduri scurte, același rând în cele două feluri (formula e înlocuită pe loc)
        let rg: Vec<&str> = g.text.split('\n').collect();
        let rx: Vec<&str> = x.text.split('\n').collect();
        if rg.len() == rx.len() {
            for (k, (lg, lx)) in rg.iter().zip(&rx).enumerate() {
                if !lg.contains(GOL) || lx.chars().count() > 110 {
                    continue;
                }
                let chem = lx.contains("\\ce{");
                let bloc = lx.trim_start().starts_with("\\[");
                let fel = if chem { &mut ex_chem } else if bloc { &mut ex_bloc } else { &mut ex_rand };
                if *fel >= exemple || lx.contains(GOL) {
                    continue;
                }
                *fel += 1;
                let inainte = if bloc && k > 0 { rg[k - 1] } else { "" };
                eprintln!(
                    "EXEMPLU {} · {} · {}\n  (a) {}{}\n  (b) {}{}",
                    if chem { "chimie" } else if bloc { "bloc" } else { "în rând" },
                    p.id,
                    p.titlu,
                    if inainte.is_empty() { String::new() } else { format!("{} ⏎ ", inainte) },
                    lg,
                    if inainte.is_empty() { String::new() } else { format!("{} ⏎ ", inainte) },
                    lx
                );
                break;
            }
        }
        Ok(())
    });
    let c = match r {
        Ok(c) => c,
        Err(e) => {
            eprintln!("formule_masura: {}", e);
            std::process::exit(1)
        }
    };
    let out = std::io::stdout();
    let mut o = out.lock();
    writeln!(
        o,
        "{{\n  \"arhiva\": \"{}\",\n  \"sha256\": \"{}\",\n  \"articole\": {},\n  \"articole_cu_formule\": {},\n  \"etichete_math\": {},\n  \"etichete_chem_ce\": {},\n  \"formule_ramase_in_text_math\": {},\n  \"formule_ramase_in_text_chem\": {},\n  \"formule_pe_randul_lor\": {},\n  \"goluri_fara_formule\": {},\n  \"goluri_cu_formule_gol\": {},\n  \"texte_cu_goluri_fara_formule\": {},\n  \"texte_cu_goluri_cu_formule_gol\": {},\n  \"litere_gol\": {},\n  \"litere_latex\": {},\n  \"octeti_gol\": {},\n  \"octeti_latex\": {},\n  \"articole_aceleasi_numaratori_in_cele_doua_feluri\": {}\n}}",
        a[0].rsplit('/').next().unwrap_or(""),
        c.sha256,
        n.articole,
        n.articole_cu_formule,
        n.etichete_math,
        n.etichete_chem,
        n.ramase_math,
        n.ramase_chem,
        n.bloc,
        n.goluri_fara_formule,
        n.goluri_cu_formule,
        n.texte_cu_goluri_inainte,
        n.texte_cu_goluri_dupa,
        n.litere_gol,
        n.litere_latex,
        n.octeti_gol,
        n.octeti_latex,
        n.latex_identic_cu_gol_fara_formule
    )
    .unwrap();
}
