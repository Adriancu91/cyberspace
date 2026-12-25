//! Rafturile articolelor (runda a cincisprezecea, pentru `biblioteca`, B2): din categoriile unui articol
//! ([`crate::categorii`]) și un fișier de potrivire „categorie → raft” (formatul propus în `../CATEGORII.md` §3), pe ce
//! rafturi cade articolul. `no_std + alloc`, fără dependențe.
//!
//! Fișierul de potrivire: UTF-8, un rând pe regulă, câmpurile despărțite de TAB; rândurile goale și cele care încep cu
//! `#` nu contează:
//! ```text
//! <raft>  <fel>  <valoare>  [<adâncime>]
//! ```
//! - `exact`: categoria cu numele dat (normalizat ca în MediaWiki);
//! - `arbore`: categoria dată și subcategoriile ei, până la `<adâncime>` trepte în jos (implicit [`ADANCIME`]), după
//!   arborele scos de programul `categorii` (`arbore.tsv`: categorie → părinte);
//! - `incepe`, `contine`, `termina`: numele categoriei (cu litere mici) începe cu / conține / se termină cu valoarea (cu
//!   litere mici);
//! - raftul `-` înseamnă „categoria aceasta nu pune articolul pe niciun raft”, chiar dacă o altă regulă ar pune-o
//!   (de exemplu categoriile de întreținere); se aplică înaintea celorlalte.

use alloc::collections::{BTreeMap, BTreeSet};
use alloc::string::String;
use alloc::vec::Vec;

use crate::categorii::normalizeaza;

/// Adâncimea implicită a unei reguli `arbore`.
pub const ADANCIME: usize = 3;

/// Felul unei reguli.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Fel {
    Exact,
    Arbore(usize),
    Incepe,
    Contine,
    Termina,
}

/// O regulă din fișierul de potrivire.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Regula {
    pub raft: String,
    pub fel: Fel,
    /// `exact` / `arbore`: numele normalizat; celelalte: valoarea cu litere mici.
    pub valoare: String,
    /// Rândul din fișier (de la 1), pentru mesaje.
    pub rand: usize,
}

fn mic(s: &str) -> String {
    s.chars().flat_map(|c| c.to_lowercase()).collect()
}

/// Citește fișierul de potrivire; o eroare spune rândul și ce nu e bine.
pub fn citeste_potrivire(text: &str) -> Result<Vec<Regula>, String> {
    let mut v = Vec::new();
    for (k, r) in text.split('\n').enumerate() {
        let r = r.strip_suffix('\r').unwrap_or(r);
        if r.trim().is_empty() || r.trim_start().starts_with('#') {
            continue;
        }
        let c: Vec<&str> = r.split('\t').collect();
        let err = |m: &str| alloc::format!("rândul {}: {} ({:?})", k + 1, m, r);
        if c.len() < 3 || c.len() > 4 {
            return Err(err("trebuie 3 sau 4 câmpuri despărțite de TAB: raft, fel, valoare[, adâncime]"));
        }
        let raft = c[0].trim();
        if raft.is_empty() {
            return Err(err("raftul e gol"));
        }
        let val = c[2].trim();
        if val.is_empty() {
            return Err(err("valoarea e goală"));
        }
        let fel = match c[1].trim() {
            "exact" => Fel::Exact,
            "arbore" => {
                let a = match c.get(3) {
                    Some(x) => x.trim().parse::<usize>().map_err(|_| err("adâncimea nu e un număr"))?,
                    None => ADANCIME,
                };
                Fel::Arbore(a)
            }
            "incepe" => Fel::Incepe,
            "contine" => Fel::Contine,
            "termina" => Fel::Termina,
            _ => return Err(err("felul trebuie să fie exact, arbore, incepe, contine sau termina")),
        };
        if c.len() == 4 && !matches!(fel, Fel::Arbore(_)) {
            return Err(err("adâncimea se dă doar la arbore"));
        }
        let valoare = match fel {
            Fel::Exact | Fel::Arbore(_) => normalizeaza(val.strip_prefix("Categorie:").unwrap_or(val)),
            _ => mic(val),
        };
        v.push(Regula { raft: String::from(raft), fel, valoare, rand: k + 1 });
    }
    Ok(v)
}

/// Arborele categoriilor: pentru fiecare categorie, subcategoriile ei (din perechile categorie → părinte).
#[derive(Default, Clone, Debug)]
pub struct Arbore {
    pub copii: BTreeMap<String, BTreeSet<String>>,
}

impl Arbore {
    /// Din `arbore.tsv` (rânduri `categorie<TAB>părinte`).
    pub fn din_tsv(text: &str) -> Result<Self, String> {
        let mut a = Arbore::default();
        for (k, r) in text.split('\n').enumerate() {
            if r.is_empty() {
                continue;
            }
            let Some((c, p)) = r.split_once('\t') else {
                return Err(alloc::format!("arbore.tsv, rândul {}: lipsește TAB-ul", k + 1));
            };
            a.adauga(c, p);
        }
        Ok(a)
    }
    pub fn adauga(&mut self, categorie: &str, parinte: &str) {
        self.copii.entry(String::from(parinte)).or_default().insert(String::from(categorie));
    }
    /// Categoria și urmașii ei până la `ad` trepte (în lățime, fără bucle).
    pub fn sub(&self, c: &str, ad: usize) -> BTreeSet<String> {
        let mut vaz = BTreeSet::new();
        vaz.insert(String::from(c));
        let mut strat = alloc::vec![String::from(c)];
        for _ in 0..ad {
            let mut urm = Vec::new();
            for x in &strat {
                if let Some(cs) = self.copii.get(x) {
                    for y in cs {
                        if vaz.insert(y.clone()) {
                            urm.push(y.clone());
                        }
                    }
                }
            }
            if urm.is_empty() {
                break;
            }
            strat = urm;
        }
        vaz
    }
}

/// Potrivirea gata de folosit: categoriile exacte (cu cele din arbori desfăcute) și regulile pe text.
#[derive(Default, Clone, Debug)]
pub struct Potrivire {
    exacte: BTreeMap<String, BTreeSet<String>>,
    pe_text: Vec<Regula>,
    ignorate_exact: BTreeSet<String>,
    ignorate_text: Vec<Regula>,
}

fn se_potriveste_text(r: &Regula, mic_c: &str) -> bool {
    match r.fel {
        Fel::Incepe => mic_c.starts_with(r.valoare.as_str()),
        Fel::Contine => mic_c.contains(r.valoare.as_str()),
        Fel::Termina => mic_c.ends_with(r.valoare.as_str()),
        _ => false,
    }
}

impl Potrivire {
    pub fn noua(reguli: &[Regula], arbore: &Arbore) -> Self {
        let mut p = Potrivire::default();
        for r in reguli {
            let tinte: BTreeSet<String> = match r.fel {
                Fel::Exact => [r.valoare.clone()].into_iter().collect(),
                Fel::Arbore(a) => arbore.sub(&r.valoare, a),
                _ => {
                    if r.raft == "-" {
                        p.ignorate_text.push(r.clone());
                    } else {
                        p.pe_text.push(r.clone());
                    }
                    continue;
                }
            };
            for t in tinte {
                if r.raft == "-" {
                    p.ignorate_exact.insert(t);
                } else {
                    p.exacte.entry(t).or_default().insert(r.raft.clone());
                }
            }
        }
        p
    }

    /// Rafturile unei categorii (gol dacă nu e pe niciunul sau e ignorată).
    pub fn rafturi_categorie(&self, c: &str) -> BTreeSet<String> {
        let mut o = BTreeSet::new();
        let m = mic(c);
        if self.ignorate_exact.contains(c) || self.ignorate_text.iter().any(|r| se_potriveste_text(r, &m)) {
            return o;
        }
        if let Some(s) = self.exacte.get(c) {
            o.extend(s.iter().cloned());
        }
        for r in &self.pe_text {
            if se_potriveste_text(r, &m) {
                o.insert(r.raft.clone());
            }
        }
        o
    }

    /// Rafturile unui articol: reuniunea rafturilor categoriilor lui, în ordine alfabetică.
    pub fn rafturi<'a>(&self, categorii: impl IntoIterator<Item = &'a str>) -> BTreeSet<String> {
        let mut o = BTreeSet::new();
        for c in categorii {
            o.extend(self.rafturi_categorie(c));
        }
        o
    }
}

/// Semnul pus articolelor făcute de programe din date (nota centrului 24 dec 18:01, `biblioteca/COADA.md` Î13): nu
/// ajung pe niciun raft, oricâte alte categorii au.
pub const SEMN_AUTOMAT: &str = "AFARA-automat";
/// Semnul pus articolelor despre oameni în viață (`RETETA.md` §3.3 al discuțiilor articolelor).
pub const SEMN_IN_VIATA: &str = "SEMN-in-viata";

/// O categorie de articole „create automat” (făcute de programe din tabele): „Articole despre … create automat”.
pub fn e_automat(c: &str) -> bool {
    let m = mic(c).replace('_', " ");
    ["create automat", "creat automat", "creată automat", "generate automat", "generat automat", "generată automat"]
        .iter()
        .any(|x| m.contains(x))
}

/// O categorie a oamenilor în viață: numele se termină în „în viață” („Oameni în viață”, „Americani în viață”).
pub fn e_in_viata(c: &str) -> bool {
    let m = mic(c).replace('_', " ");
    let m = m.trim_end();
    m.ends_with("în viață") || m.ends_with("în viaţă") || m.ends_with("in viata")
}

/// Semnele unui articol după categoriile lui, în ordine: [`SEMN_AUTOMAT`], [`SEMN_IN_VIATA`].
pub fn semne<'a>(categorii: impl IntoIterator<Item = &'a str> + Clone) -> Vec<&'static str> {
    let mut v = Vec::new();
    if categorii.clone().into_iter().any(e_automat) {
        v.push(SEMN_AUTOMAT);
    }
    if categorii.into_iter().any(e_in_viata) {
        v.push(SEMN_IN_VIATA);
    }
    v
}
