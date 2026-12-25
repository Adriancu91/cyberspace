//! Cititorul dicționarului liber (runda a cincisprezecea, pentru `biblioteca`, Î4): din arhiva
//! `rowiktionary-…-pages-articles….xml.bz2`, intrările cu secțiune română și **definiții scrise**, cu exemplele lor;
//! intrările de formă („forma de plural pentru …”) afară. Regulile: `../PROVERBE-DICTIONAR.md` §2; `no_std + alloc`, fără
//! dependențe, peste [`crate::wikitext::desface`].

use alloc::string::String;
use alloc::vec::Vec;

use crate::wikitext;

/// Ce scrie programul `dictionar` în manifest.
pub const REGULI: &str = "pachet_kronos::dictionar v1 (PROVERBE-DICTIONAR.md §2, reguli scrise de e25-pachete)";

/// Părțile de vorbire (formatele `{{-X-}}` care deschid o zonă cu definiții).
pub const PARTI: &[&str] = &[
    "substantiv", "verb", "adjectiv", "adverb", "pronume", "numeral", "prepoziție", "prepoziţie", "conjuncție",
    "conjuncţie", "interjecție", "interjecţie", "articol", "participiu", "nume propriu", "prefix", "sufix", "abreviere",
    "abr", "cuvânt compus", "sintagmă", "locuțiune", "locuţiune", "loc", "expresie", "adjectiv pronominal",
    "pronume posesiv", "verb auxiliar", "onomatopee",
];

/// Începuturile unei definiții de formă (după etichetele din paranteză și cu litere mici): nu aduc text, sunt făcute de
/// program sau trimit doar la alt cuvânt.
pub const DE_FORMA: &[&str] = &[
    "forma de ", "formă de ", "forma flexionată", "formă flexionată", "formă alternativă", "forma alternativă",
    "pluralul ", "plural de la ", "singularul ", "genitivul ", "dativul ", "vocativul ", "participiul ", "gerunziul ",
    "persoana ", "forma articulată", "formă articulată", "forma ", "formă ",
];

/// Un sens: partea de vorbire, definiția, exemplele.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Sens {
    pub parte: String,
    pub definitie: String,
    pub exemple: Vec<String>,
}

/// Ce s-a găsit în secțiunea română a unei pagini.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Intrare {
    pub sensuri: Vec<Sens>,
    /// Definițiile de formă scoase.
    pub de_forma: u64,
    /// Rândurile de la „Referințe” (desfăcute), ca să se vadă de unde spun autorii că au luat definițiile.
    pub referinte: Vec<String>,
}

fn curat(s: &str) -> String {
    let t = wikitext::desface(s);
    let t: String = t.split('\n').map(|r| r.trim()).filter(|r| !r.is_empty()).collect::<Vec<_>>().join(" ");
    String::from(t.trim())
}

/// Definiția e una de formă ([`DE_FORMA`])? Etichetele de la început (`(înv.)`, `(fig.)`) nu contează.
pub fn e_de_forma(def: &str) -> bool {
    let mut t = def.trim();
    while t.starts_with('(') {
        match t.find(')') {
            Some(z) => t = t[z + 1..].trim_start(),
            None => break,
        }
    }
    let m: String = t.chars().take(24).flat_map(|c| c.to_lowercase()).collect();
    DE_FORMA.iter().any(|p| m.starts_with(p))
}

fn e_titlu_limba(r: &str) -> Option<bool> {
    // `=={{limba|ron}}==` → Some(true); alt `==…==` de nivel 2 → Some(false); altfel None
    let t = r.trim();
    if !(t.starts_with("==") && !t.starts_with("===") && t.ends_with("==") && !t.ends_with("===") && t.len() > 4) {
        return None;
    }
    let i: String = t[2..t.len() - 2].chars().filter(|c| !c.is_whitespace()).collect();
    Some(i == "{{limba|ron}}")
}

fn format_sectiune(r: &str) -> Option<String> {
    // `{{-substantiv-|ron}}` → `substantiv`; `{{-etimologie-}}` → `etimologie`
    let t = r.trim();
    let i = t.strip_prefix("{{-")?;
    let z = i.find("-}}").or_else(|| i.find("-|"))?;
    Some(String::from(i[..z].trim()))
}

/// Secțiunea română a unei pagini: sensurile scrise (fără cele de formă), exemplele, referințele.
pub fn din_pagina(w: &str) -> Option<Intrare> {
    let w = wikitext::fara_comentarii(w);
    let mut in_ro = false;
    let mut gasit = false;
    let mut parte: Option<String> = None;
    let mut in_ref = false;
    let mut e = Intrare::default();
    let mut ultim_luat = false;
    for r in w.split('\n') {
        if let Some(ro) = e_titlu_limba(r) {
            in_ro = ro;
            gasit |= ro;
            parte = None;
            in_ref = false;
            continue;
        }
        if !in_ro {
            continue;
        }
        let t = r.trim();
        if t.starts_with("===") {
            // un titlu de nivel 3+ (de exemplu „Referințe”) închide zona de definiții
            let mic: String = t.chars().flat_map(|c| c.to_lowercase()).collect();
            in_ref = mic.contains("referin");
            parte = None;
            continue;
        }
        if let Some(s) = format_sectiune(t) {
            let mic: String = s.chars().flat_map(|c| c.to_lowercase()).collect();
            in_ref = mic.starts_with("referin");
            parte = if PARTI.contains(&mic.as_str()) { Some(mic) } else { None };
            continue;
        }
        if in_ref {
            if t.starts_with('*') {
                let x = curat(t.trim_start_matches('*'));
                if !x.is_empty() {
                    e.referinte.push(x);
                }
            }
            continue;
        }
        let Some(p) = &parte else { continue };
        if t.starts_with("#:") || t.starts_with("#*") || t.starts_with("##:") {
            if ultim_luat {
                let x = curat(t.trim_start_matches(['#', ':', '*']));
                if x.chars().any(|c| c.is_alphabetic()) {
                    e.sensuri.last_mut().unwrap().exemple.push(x);
                }
            }
            continue;
        }
        if t.starts_with('#') {
            let d = curat(t.trim_start_matches('#'));
            ultim_luat = false;
            if !d.chars().any(|c| c.is_alphabetic()) {
                continue;
            }
            if e_de_forma(&d) {
                e.de_forma += 1;
                continue;
            }
            e.sensuri.push(Sens { parte: p.clone(), definitie: d, exemple: Vec::new() });
            ultim_luat = true;
        }
    }
    if gasit {
        Some(e)
    } else {
        None
    }
}
