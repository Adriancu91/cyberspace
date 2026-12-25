//! Regula celor 70 de ani pentru textele vechi (runda a șaisprezecea; `../TEXTE-VECHI.md` §5): anul morții autorului
//! și al traducătorului, anul publicării, și tabelul „intră / nu intră / neclar”.
//!
//! Regula (centrul, `biblioteca/COADA.md`, nota din 24 dec 18:01): **intră doar textele la care și autorul, și
//! traducătorul au murit de peste 70 de ani** (moartea + 70 < anul de azi), **sau care au fost publicate fără nume acum
//! peste 70 de ani**; traducerea fără traducător scris și Biblia din 1982 — afară; „neclar” = nu intră.
//!
//! De unde vin anii: arhiva XML nu-i are (paginile `Autor:` cheamă un format care îi ia din altă bază de date). Îi are
//! însă tabelul public al categoriilor sitului (`…-categorylinks.sql.gz` + `…-linktarget.sql.gz`, aceeași zi a
//! arhivei), în care situl a scris categoriile puse de formate: „Decese în 1889”, „Decese în anii 1880”, „Lucrări din
//! 1865”, „Autori români”… Citirea tabelului e aici ([`randuri_sql`]), scrisă de noi după forma publică a fișierelor
//! (`INSERT INTO … VALUES (…),(…);`).

use alloc::collections::{BTreeMap, BTreeSet};
use alloc::string::String;
use alloc::vec::Vec;

/// O valoare dintr-un rând SQL.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Val {
    Nr(i64),
    Text(Vec<u8>),
    Nul,
}

impl Val {
    pub fn nr(&self) -> Option<i64> {
        match self {
            Val::Nr(x) => Some(*x),
            _ => None,
        }
    }
    pub fn text(&self) -> Option<&[u8]> {
        match self {
            Val::Text(x) => Some(x),
            _ => None,
        }
    }
}

/// Rândurile din instrucțiunile `INSERT INTO `<tabel>` VALUES (…),(…);` ale unui fișier SQL de pe situl arhivelor.
/// Șirurile sunt octeți (cheile de sortare nu sunt UTF-8), cu `\\` `\'` `\"` `\n` `\r` `\t` `\0` `\Z` desfăcute.
pub fn randuri_sql(sql: &[u8], tabel: &str, mut f: impl FnMut(&[Val])) -> Result<u64, String> {
    let antet = alloc::format!("INSERT INTO `{}` VALUES", tabel);
    let ab = antet.as_bytes();
    let mut i = 0;
    let mut n = 0u64;
    let mut rand: Vec<Val> = Vec::new();
    while let Some(p) = gaseste(&sql[i..], ab) {
        i += p + ab.len();
        loop {
            while i < sql.len() && matches!(sql[i], b' ' | b'\n' | b'\r' | b'\t' | b',') {
                i += 1;
            }
            if i >= sql.len() || sql[i] == b';' {
                break;
            }
            if sql[i] != b'(' {
                return Err(alloc::format!("SQL: aștept „(” la octetul {}", i));
            }
            i += 1;
            rand.clear();
            loop {
                while i < sql.len() && sql[i] == b' ' {
                    i += 1;
                }
                if i >= sql.len() {
                    return Err(String::from("SQL: rând neterminat"));
                }
                match sql[i] {
                    b'\'' => {
                        i += 1;
                        let mut s = Vec::new();
                        loop {
                            if i >= sql.len() {
                                return Err(String::from("SQL: șir neterminat"));
                            }
                            match sql[i] {
                                b'\\' if i + 1 < sql.len() => {
                                    s.push(match sql[i + 1] {
                                        b'n' => b'\n',
                                        b'r' => b'\r',
                                        b't' => b'\t',
                                        b'0' => 0,
                                        b'Z' => 26,
                                        x => x,
                                    });
                                    i += 2;
                                }
                                b'\'' => {
                                    i += 1;
                                    break;
                                }
                                x => {
                                    s.push(x);
                                    i += 1;
                                }
                            }
                        }
                        rand.push(Val::Text(s));
                    }
                    b'N' if sql[i..].starts_with(b"NULL") => {
                        rand.push(Val::Nul);
                        i += 4;
                    }
                    _ => {
                        let a = i;
                        while i < sql.len() && (sql[i].is_ascii_digit() || matches!(sql[i], b'-' | b'.' | b'e' | b'E' | b'+')) {
                            i += 1;
                        }
                        let t = core::str::from_utf8(&sql[a..i]).map_err(|_| String::from("SQL: număr greșit"))?;
                        let x = t.parse::<i64>().map_err(|_| alloc::format!("SQL: număr greșit „{}”", t))?;
                        rand.push(Val::Nr(x));
                    }
                }
                while i < sql.len() && sql[i] == b' ' {
                    i += 1;
                }
                match sql.get(i) {
                    Some(b',') => i += 1,
                    Some(b')') => {
                        i += 1;
                        break;
                    }
                    _ => return Err(alloc::format!("SQL: aștept „,” sau „)” la octetul {}", i)),
                }
            }
            f(&rand);
            n += 1;
        }
    }
    Ok(n)
}

fn gaseste(h: &[u8], a: &[u8]) -> Option<usize> {
    if a.is_empty() || h.len() < a.len() {
        return None;
    }
    let p = a[0];
    let mut i = 0;
    while i + a.len() <= h.len() {
        match h[i..].iter().position(|&c| c == p) {
            Some(k) => {
                i += k;
                if i + a.len() <= h.len() && &h[i..i + a.len()] == a {
                    return Some(i);
                }
                i += 1;
            }
            None => return None,
        }
    }
    None
}

/// Categoriile fiecărei pagini (după id), din `categorylinks` + `linktarget` (doar țintele din spațiul 14), cu `_` → spațiu.
pub fn categorii_din_sql(categorylinks: &[u8], linktarget: &[u8]) -> Result<BTreeMap<u64, Vec<String>>, String> {
    let mut tinte: BTreeMap<i64, String> = BTreeMap::new();
    randuri_sql(linktarget, "linktarget", |r| {
        if let (Some(id), Some(14), Some(t)) = (r.first().and_then(Val::nr), r.get(1).and_then(Val::nr), r.get(2).and_then(Val::text)) {
            tinte.insert(id, String::from_utf8_lossy(t).replace('_', " "));
        }
    })?;
    let mut m: BTreeMap<u64, Vec<String>> = BTreeMap::new();
    randuri_sql(categorylinks, "categorylinks", |r| {
        // (cl_from, cl_sortkey, cl_timestamp, cl_sortkey_prefix, cl_type, cl_collation_id, cl_target_id)
        if let (Some(de), Some(t)) = (r.first().and_then(Val::nr), r.last().and_then(Val::nr)) {
            if let Some(c) = tinte.get(&t) {
                m.entry(de as u64).or_default().push(c.clone());
            }
        }
    })?;
    for v in m.values_mut() {
        v.sort();
        v.dedup();
    }
    Ok(m)
}

/// Un an sau un interval de ani (cel mai devreme, cel mai târziu).
pub type Ani = (u32, u32);

fn an4(s: &str) -> Option<u32> {
    let t = s.trim();
    if t.len() >= 3 && t.len() <= 4 && t.bytes().all(|c| c.is_ascii_digit()) {
        t.parse().ok()
    } else {
        None
    }
}

fn roman_sau_nr(s: &str) -> Option<u32> {
    let t = s.trim().trim_start_matches("al ").trim_end_matches("-lea").trim_end_matches("-le").trim();
    if let Ok(x) = t.parse::<u32>() {
        return Some(x);
    }
    let mut v = 0u32;
    let mut ultim = 0u32;
    for c in t.chars().rev() {
        let x = match c {
            'I' => 1,
            'V' => 5,
            'X' => 10,
            'L' => 50,
            'C' => 100,
            _ => return None,
        };
        if x < ultim {
            v -= x;
        } else {
            v += x;
            ultim = x;
        }
    }
    (v > 0).then_some(v)
}

/// Anii dintr-o categorie de felul `<prefix> 1889`, `<prefix> anii 1880`, `<prefix> secolul al 19-lea` / `al XIX-lea`.
pub fn ani_din_categorie(c: &str, prefix: &str) -> Option<Ani> {
    let r = c.strip_prefix(prefix)?.trim();
    if let Some(x) = an4(r) {
        return Some((x, x));
    }
    if let Some(d) = r.strip_prefix("anii ") {
        let d = d.trim().trim_end_matches('s');
        if let Some(x) = an4(d) {
            return Some((x, x + 9));
        }
    }
    if let Some(s) = r.strip_prefix("secolul ") {
        let n = roman_sau_nr(s)?;
        if (1..=21).contains(&n) {
            return Some(((n - 1) * 100 + 1, n * 100));
        }
    }
    None
}

/// Anul (anii) morții din categoriile unei pagini `Autor:` („Decese în …”); mai multe → de la cel mai devreme la cel mai
/// târziu.
pub fn an_deces(categorii: &[String]) -> Option<Ani> {
    uneste(categorii.iter().filter_map(|c| ani_din_categorie(c, "Decese în")))
}

/// Anul publicării: din categoriile operei („Lucrări din …”) și din câmpul `an=` al antetului (toți anii de 4 cifre din
/// el, de exemplu „1865–1870”).
pub fn an_publicare(categorii: &[String], an_antet: &str) -> Option<Ani> {
    let mut v: Vec<Ani> = categorii.iter().filter_map(|c| ani_din_categorie(c, "Lucrări din")).collect();
    let b = an_antet.as_bytes();
    let mut i = 0;
    while i < b.len() {
        if b[i].is_ascii_digit() && (i == 0 || !b[i - 1].is_ascii_digit()) {
            let j = i + b[i..].iter().take_while(|c| c.is_ascii_digit()).count();
            if j - i == 4 {
                let x: u32 = an_antet[i..j].parse().unwrap();
                v.push((x, x));
            }
            i = j;
        } else {
            i += 1;
        }
    }
    uneste(v.into_iter())
}

fn uneste(it: impl Iterator<Item = Ani>) -> Option<Ani> {
    it.fold(None, |a: Option<Ani>, (x, y)| Some(match a {
        None => (x, y),
        Some((p, q)) => (p.min(x), q.max(y)),
    }))
}

/// Ce se știe despre un text, pentru regulă.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Fapte {
    /// Autorii scriși (autor, autor2), fără cei goi.
    pub autori: Vec<String>,
    /// Anii morții fiecărui autor (`None` = necunoscut sau fără pagină `Autor:`).
    pub autori_deces: Vec<Option<Ani>>,
    /// Pagina `Autor:` a autorului spune că opera lui nu e în domeniul public (categoria sitului).
    pub autor_sub_drepturi: bool,
    pub traducator: String,
    pub traducator_deces: Option<Ani>,
    pub traducator_sub_drepturi: bool,
    /// Fără nume: `niciunautor`, autor „Anonim” / „Necunoscut”, categoriile „Lucrări anonime”, „Autor Neidentificat”.
    pub anonim: bool,
    /// Traducere: categoriile „Traduceri …” sau un traducător scris.
    pub traducere: bool,
    /// Autor de altă naționalitate decât română (categoriile paginii `Autor:`) și niciun traducător scris: probabil o
    /// traducere nesemnată.
    pub autor_strain: bool,
    pub publicare: Option<Ani>,
    pub biblia: bool,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Verdict {
    Intra,
    NuIntra,
    Neclar,
}

impl Verdict {
    pub fn nume(&self) -> &'static str {
        match self {
            Verdict::Intra => "intra",
            Verdict::NuIntra => "nu_intra",
            Verdict::Neclar => "neclar",
        }
    }
}

/// Moartea (intervalul) față de anul de azi: liber dacă și cel mai târziu an + 70 < `an`; sub drepturi dacă și cel mai
/// devreme an + 70 ≥ `an`; altfel neclar.
fn liber(d: Option<Ani>, an: u32) -> Verdict {
    match d {
        Some((_, hi)) if hi + 70 < an => Verdict::Intra,
        Some((lo, _)) if lo + 70 >= an => Verdict::NuIntra,
        _ => Verdict::Neclar,
    }
}

/// Verdictul și motivul (un cod scurt), în ordinea regulilor din TEXTE-VECHI.md §5.
pub fn judeca(f: &Fapte, an: u32) -> (Verdict, &'static str) {
    if f.biblia {
        return (Verdict::NuIntra, "biblia-1982");
    }
    if f.autor_sub_drepturi || f.traducator_sub_drepturi {
        return (Verdict::NuIntra, "autor-sau-traducator-sub-drepturi");
    }
    if f.traducere && f.traducator.is_empty() {
        return (Verdict::NuIntra, "traducere-fara-traducator");
    }
    // autorul (sau lipsa lui)
    if f.anonim || f.autori.is_empty() {
        match f.publicare {
            Some((_, hi)) if hi + 70 < an => {}
            Some((lo, _)) if lo + 70 >= an => return (Verdict::NuIntra, "fara-nume-publicat-de-curand"),
            Some(_) => return (Verdict::Neclar, "fara-nume-anul-publicarii-incert"),
            None => return (Verdict::Neclar, "fara-nume-fara-an-de-publicare"),
        }
    } else {
        let mut cel_mai_rau = Verdict::Intra;
        for d in &f.autori_deces {
            let v = liber(*d, an);
            if v == Verdict::NuIntra {
                return (Verdict::NuIntra, "autor-mort-de-mai-putin-de-70-de-ani");
            }
            if v == Verdict::Neclar {
                cel_mai_rau = Verdict::Neclar;
            }
        }
        if cel_mai_rau == Verdict::Neclar {
            return (Verdict::Neclar, "autor-fara-an-al-mortii");
        }
    }
    if f.autor_strain && f.traducator.is_empty() {
        return (Verdict::Neclar, "autor-strain-fara-traducator");
    }
    if !f.traducator.is_empty() {
        match liber(f.traducator_deces, an) {
            Verdict::NuIntra => return (Verdict::NuIntra, "traducator-mort-de-mai-putin-de-70-de-ani"),
            Verdict::Neclar => return (Verdict::Neclar, "traducator-fara-an-al-mortii"),
            Verdict::Intra => {}
        }
    }
    (Verdict::Intra, if f.anonim || f.autori.is_empty() { "fara-nume-publicat-acum-peste-70-de-ani" } else { "autor-mort-de-peste-70-de-ani" })
}

/// Categoriile paginii `Autor:` care spun naționalitatea: subcategoriile lui „Autori după naționalitate”.
pub fn nationalitati(subcategorii: &BTreeSet<String>, categorii_autor: &[String]) -> (bool, bool) {
    const ROMANI: &[&str] = &["Autori români", "Autori moldoveni", "Autori aromâni", "Autori basarabeni", "Autori bucovineni"];
    let roman = categorii_autor.iter().any(|c| ROMANI.contains(&c.as_str()));
    let strain = categorii_autor.iter().any(|c| subcategorii.contains(c) && !ROMANI.contains(&c.as_str()));
    (roman, strain)
}
