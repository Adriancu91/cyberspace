//! Cititorul de proverbe (runda a cincisprezecea, pentru `biblioteca`, Î3): paginile de proverbe ale culegerii libere de
//! citate (`rowikiquote-…-pages-articles….xml.bz2`, categoria „Proverbe”). Regulile: `../PROVERBE-DICTIONAR.md` §1;
//! `no_std + alloc`, fără dependențe, peste [`crate::wikitext::desface`].
//!
//! Pe o pagină: `== Titlu ==` = secțiunea; un rând `* …` = un proverb (cu explicația din paranteza de la sfârșit, dacă
//! are); un rând `** Traducere: …` = traducerea proverbului de deasupra; alt rând `** …` = o notă a lui (de exemplu de unde
//! vine). Restul (introducerea, cuprinsul, formatele) nu se ia.

use alloc::string::String;
use alloc::vec::Vec;

use crate::wikitext;

/// Ce scrie programul `proverbe` în manifest.
pub const REGULI: &str = "pachet_kronos::proverbe v1 (PROVERBE-DICTIONAR.md §1, reguli scrise de e25-pachete)";

/// Un proverb.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Proverb {
    pub sectiune: String,
    pub text: String,
    pub explicatie: String,
    pub traducere: String,
    pub note: Vec<String>,
}

fn curat(s: &str, plin: bool) -> String {
    let t = if plin { crate::plin::desface_plin(s).text } else { wikitext::desface(s) };
    let t: String = t.split('\n').map(|r| r.trim()).filter(|r| !r.is_empty()).collect::<Vec<_>>().join(" ");
    String::from(t.trim())
}

fn are_litere(s: &str) -> bool {
    s.chars().any(|c| c.is_alphabetic())
}

/// Desparte explicația din paranteza de la sfârșit: `A bate fierul cât e cald. (despre …)` → (`A bate fierul cât e
/// cald.`, `despre …`). Ghilimelele din jurul parantezei cad. Dacă paranteza e tot rândul, nu se desparte.
pub fn desparte_explicatia(t: &str) -> (String, String) {
    let s = t.trim().trim_end_matches(['.', ' ']);
    let s = s.trim_end_matches(['"', '”', '“']).trim_end();
    if !s.ends_with(')') {
        return (String::from(t.trim()), String::new());
    }
    // paranteza care se închide la sfârșit
    let b: Vec<char> = s.chars().collect();
    let mut ad = 0i32;
    let mut st = None;
    for i in (0..b.len()).rev() {
        match b[i] {
            ')' => ad += 1,
            '(' => {
                ad -= 1;
                if ad == 0 {
                    st = Some(i);
                    break;
                }
            }
            _ => {}
        }
    }
    let Some(st) = st else { return (String::from(t.trim()), String::new()) };
    let inainte: String = b[..st].iter().collect();
    let inainte = inainte.trim_end().trim_end_matches(['"', '”', '“', '„']).trim_end();
    if !are_litere(inainte) {
        return (String::from(t.trim()), String::new());
    }
    let expl: String = b[st + 1..b.len() - 1].iter().collect();
    (String::from(inainte), String::from(expl.trim()))
}

fn titlu_sectiune(r: &str, plin: bool) -> Option<String> {
    let t = r.trim();
    let n = t.bytes().take_while(|&c| c == b'=').count();
    if n == 0 || n > 6 || !t.ends_with('=') {
        return None;
    }
    let m = t.bytes().rev().take_while(|&c| c == b'=').count();
    if t.len() <= n + m {
        return None;
    }
    Some(curat(&t[n..t.len() - m], plin).replace('_', " ").trim().into())
}

/// Proverbele unei pagini, în ordinea din pagină.
pub fn din_pagina(w: &str) -> Vec<Proverb> {
    din_pagina_cu(w, false)
}

/// La fel, dar fiecare bucată trece prin desfacerea plină ([`crate::plin`], runda 18): șabloanele de valori desfăcute,
/// cele necunoscute din mijlocul rândului lăsate ca `[…]` (numărate de [`goluri`]).
pub fn din_pagina_plin(w: &str) -> Vec<Proverb> {
    din_pagina_cu(w, true)
}

/// Câte `[…]` are un proverb (text, explicație, traducere, note).
pub fn goluri(p: &Proverb) -> usize {
    let g = crate::plin::GOL;
    p.text.matches(g).count() + p.explicatie.matches(g).count() + p.traducere.matches(g).count()
        + p.note.iter().map(|x| x.matches(g).count()).sum::<usize>()
}

fn din_pagina_cu(w: &str, plin: bool) -> Vec<Proverb> {
    let w = wikitext::fara_comentarii(w);
    let mut v: Vec<Proverb> = Vec::new();
    let mut sectiune = String::new();
    for r in w.split('\n') {
        if let Some(s) = titlu_sectiune(r, plin) {
            sectiune = s;
            continue;
        }
        let stele = r.bytes().take_while(|&c| c == b'*').count();
        if stele == 1 {
            let t = curat(&r[1..], plin);
            if !are_litere(&t) {
                continue;
            }
            let (text, explicatie) = desparte_explicatia(&t);
            v.push(Proverb { sectiune: sectiune.clone(), text, explicatie, ..Default::default() });
        } else if stele >= 2 {
            let t = curat(&r[stele..], plin);
            if !are_litere(&t) {
                continue;
            }
            let Some(ultim) = v.last_mut() else { continue };
            let mic: String = t.chars().take(10).flat_map(|c| c.to_lowercase()).collect();
            if mic.starts_with("traducere") {
                let tr = t.splitn(2, ':').nth(1).unwrap_or("").trim();
                if ultim.traducere.is_empty() {
                    ultim.traducere = String::from(tr);
                } else {
                    ultim.note.push(t);
                }
            } else {
                ultim.note.push(t);
            }
        }
    }
    v
}
