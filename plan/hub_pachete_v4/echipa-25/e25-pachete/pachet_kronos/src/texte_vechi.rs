//! Cititorul bibliotecii libere de texte vechi în română (runda a cincisprezecea, pentru `biblioteca`, B3): din arhiva
//! `rowikisource-…-pages-articles….xml.bz2`, textele din spațiul principal, cu poeziile, fără antete, cu bucățile aduse
//! din paginile scanate (`<pages index=… from=… to=… />`). Regulile sunt scrise de noi, în `../TEXTE-VECHI.md`; aici
//! codul (`no_std + alloc`, fără dependențe), peste [`crate::wikitext::desface`].
//!
//! Pașii pentru un text ([`Biblioteca::text`]): (1) `<pages …/>` înlocuit cu corpurile paginilor scanate (fără
//! `<noinclude>`), cu secțiunile cerute, lipite după regula din [`lipeste`]; (2) formatele „de formă” ([`PASTRATE`]:
//! centrat, mărimi de literă, majuscule mici, poezii pe pagini…) înlocuite cu textul lor; (3) [`crate::wikitext::desface`]
//! (celelalte formate, antetul `{{titlu|…}}` și navigarea dispar, `<poem>` își păstrează rândurile).

use alloc::collections::BTreeMap;
use alloc::string::String;
use alloc::vec::Vec;

use crate::categorii::normalizeaza;
use crate::wikitext;

/// Ce scrie programul `texte_vechi` în manifest (crește când se schimbă o regulă din TEXTE-VECHI.md).
pub const REGULI: &str = "pachet_kronos::texte_vechi v1 (TEXTE-VECHI.md, reguli scrise de e25-pachete)";

/// Formatele de formă: numele (după redirecționări) și parametrul pozițional al cărui text rămâne.
pub const PASTRATE: &[(&str, usize)] = &[
    ("Centrat", 1), ("Centru", 1), ("Mai mic", 1), ("Mai mare", 1), ("Mare", 1), ("Fin", 1), ("X-mai mare", 1),
    ("Xx-mai mare", 1), ("Xxx-mai mare", 1), ("Xxxx-mai mare", 1), ("X-mai mic", 1), ("Xx-mai mic", 1), ("Asc", 1),
    ("Sc", 1), ("Small-caps", 1), ("Majuscule", 1), ("Cifre stil vechi", 1), ("Slavonă", 1), ("Dreapta", 1),
    ("SIC", 1), ("Ppoem", 1), ("Nowrap", 1), ("Inițială mare", 1), ("Letrină", 1), ("Float right", 1),
    ("Spațiere între litere", 2), ("Ancoră", 2), ("Lang", 2),
];

/// Calitatea cea mai mică a unei pagini scanate luate: 3 = „corectată” (citită de un om după recunoașterea literelor);
/// 4 = „validată”; 0 = „fără text” (pagină goală în carte). 1 = „necorectată” (textul recunoașterii automate) și
/// 2 = „cu probleme” nu se iau.
pub const CALITATE_MINIMA: u8 = 3;

/// O pagină scanată (`Pagină:<carte>/<n>`).
#[derive(Clone, Debug, Default)]
pub struct Scanata {
    /// `pagequality level` (0–4); 255 dacă lipsește.
    pub calitate: u8,
    /// Corpul paginii: fără antet și subsol (`<noinclude>…</noinclude>`).
    pub corp: String,
}

fn fara_noinclude(s: &str) -> String {
    let m = s.to_ascii_lowercase();
    let mut o = String::with_capacity(s.len());
    let mut i = 0;
    while let Some(a) = m[i..].find("<noinclude>") {
        let a = i + a;
        o.push_str(&s[i..a]);
        match m[a..].find("</noinclude>") {
            Some(z) => i = a + z + "</noinclude>".len(),
            None => return o,
        }
    }
    o.push_str(&s[i..]);
    o
}

impl Scanata {
    pub fn din_text(t: &str) -> Self {
        let calitate = t.find("pagequality level=\"").and_then(|p| t.as_bytes().get(p + 19))
            .and_then(|b| if b.is_ascii_digit() { Some(b - b'0') } else { None }).unwrap_or(255);
        Scanata { calitate, corp: fara_noinclude(t) }
    }
}

/// O etichetă `<pages …/>` citită: cartea, paginile (în ordine) și secțiunile.
#[derive(Clone, Debug, PartialEq, Eq, Default)]
pub struct Pages {
    pub index: String,
    pub pagini: Vec<u32>,
    pub de_la_sectiune: Option<String>,
    pub pana_la_sectiune: Option<String>,
    pub doar_sectiune: Option<String>,
}

fn atribute(s: &str) -> BTreeMap<String, String> {
    // nume=valoare, cu valoarea între "…", '…' sau fără ghilimele (până la spațiu sau `/`)
    let b = s.as_bytes();
    let mut m = BTreeMap::new();
    let mut i = 0;
    while i < b.len() {
        while i < b.len() && !(b[i].is_ascii_alphanumeric() || b[i] == b'_') {
            i += 1;
        }
        let st = i;
        while i < b.len() && (b[i].is_ascii_alphanumeric() || b[i] == b'_' || b[i] == b'-') {
            i += 1;
        }
        let nume = s[st..i].to_ascii_lowercase();
        while i < b.len() && b[i] == b' ' {
            i += 1;
        }
        if i >= b.len() || b[i] != b'=' {
            continue;
        }
        i += 1;
        while i < b.len() && b[i] == b' ' {
            i += 1;
        }
        let val;
        if i < b.len() && (b[i] == b'"' || b[i] == b'\'') {
            let q = b[i];
            let st = i + 1;
            let mut z = st;
            while z < b.len() && b[z] != q {
                z += 1;
            }
            val = &s[st..z];
            i = z + 1;
        } else {
            let st = i;
            while i < b.len() && b[i] != b' ' && b[i] != b'/' && b[i] != b'>' {
                i += 1;
            }
            val = &s[st..i];
        }
        if !nume.is_empty() {
            m.insert(nume, String::from(val.trim()));
        }
    }
    m
}

fn lista_pagini(s: &str) -> Option<Vec<u32>> {
    // „1-3, 5, 8” (și `;`)
    let mut v = Vec::new();
    for b in s.split([',', ';']) {
        let b = b.trim();
        if b.is_empty() {
            continue;
        }
        match b.split_once('-') {
            Some((x, y)) => {
                let (x, y) = (x.trim().parse::<u32>().ok()?, y.trim().parse::<u32>().ok()?);
                if y < x || y - x > 5000 {
                    return None;
                }
                v.extend(x..=y);
            }
            None => v.push(b.parse::<u32>().ok()?),
        }
    }
    Some(v)
}

impl Pages {
    /// Din interiorul etichetei (`index="X" from=1 to=9`). `None` dacă nu are carte sau paginile nu se pot citi.
    pub fn citeste(interior: &str) -> Option<Self> {
        let a = atribute(interior);
        let index = String::from(a.get("index")?.as_str());
        if index.is_empty() {
            return None;
        }
        let mut p: Vec<u32> = Vec::new();
        match (a.get("from"), a.get("to")) {
            (Some(f), Some(t)) => {
                let (f, t) = (f.parse::<u32>().ok()?, t.parse::<u32>().ok()?);
                if t < f || t - f > 5000 {
                    return None;
                }
                p.extend(f..=t);
            }
            (Some(f), None) => p.push(f.parse::<u32>().ok()?),
            (None, Some(t)) => p.push(t.parse::<u32>().ok()?),
            (None, None) => {}
        }
        if let Some(i) = a.get("include") {
            p.extend(lista_pagini(i)?);
        }
        if let Some(e) = a.get("exclude") {
            let e = lista_pagini(e)?;
            p.retain(|x| !e.contains(x));
        }
        p.sort_unstable();
        p.dedup();
        if p.is_empty() {
            return None;
        }
        let s = |k: &str| a.get(k).filter(|x| !x.is_empty()).cloned();
        Some(Pages {
            index,
            pagini: p,
            de_la_sectiune: s("fromsection"),
            pana_la_sectiune: s("tosection"),
            doar_sectiune: s("onlysection").or_else(|| s("section")),
        })
    }
}

fn marcaj_sectiune(t: &str, fel: &str, nume: &str) -> Option<(usize, usize)> {
    // `<section begin="x" />` / `<section begin=x/>`: începutul și sfârșitul etichetei
    let m = t.to_ascii_lowercase();
    let mut i = 0;
    while let Some(a) = m[i..].find("<section") {
        let a = i + a;
        let z = m[a..].find('>').map(|z| a + z + 1)?;
        let at = atribute(&t[a + 8..z]);
        if at.get(fel).map(|x| x.as_str()) == Some(nume) {
            return Some((a, z));
        }
        i = z;
    }
    None
}

/// Bucata dintre `<section begin=nume/>` și `<section end=nume/>` (de la început / până la sfârșit dacă lipsesc).
pub fn sectiune(t: &str, nume: &str) -> String {
    let st = marcaj_sectiune(t, "begin", nume).map(|x| x.1).unwrap_or(0);
    let sf = marcaj_sectiune(&t[st..], "end", nume).map(|x| st + x.0).unwrap_or(t.len());
    String::from(&t[st..sf])
}

fn de_la(t: &str, nume: &str) -> String {
    match marcaj_sectiune(t, "begin", nume) {
        Some((a, _)) => String::from(&t[a..]),
        None => String::from(t),
    }
}

fn pana_la(t: &str, nume: &str) -> String {
    match marcaj_sectiune(t, "end", nume) {
        Some((_, z)) => String::from(&t[..z]),
        None => String::from(t),
    }
}

/// Lipește corpurile paginilor: spațiile de la capătul paginii dinainte se taie; dacă ea se termină cu un rând nou,
/// pagina următoare începe direct; dacă se termină cu literă + `-` și următoarea începe cu literă mică, cuvântul rupt
/// se lipește fără cratimă (`do-` + `vedește` → `dovedește`); altfel între ele intră un spațiu.
pub fn lipeste(bucati: &[String]) -> (String, u64) {
    let mut o = String::new();
    let mut lipite = 0u64;
    for b in bucati {
        let t = o.trim_end_matches([' ', '\t']).len();
        o.truncate(t);
        let b2 = b.trim_start_matches([' ', '\t']);
        if o.is_empty() || o.ends_with('\n') {
            o.push_str(b2);
            continue;
        }
        let mut c = o.chars().rev();
        let ultim = c.next();
        let penultim = c.next();
        let urm = b2.chars().next();
        if ultim == Some('-') && penultim.map_or(false, |x| x.is_alphabetic())
            && urm.map_or(false, |x| x.is_lowercase()) {
            o.pop();
            o.push_str(b2);
            lipite += 1;
        } else if b2.starts_with('\n') {
            o.push_str(b2);
        } else {
            o.push(' ');
            o.push_str(b2);
        }
    }
    (o, lipite)
}

/// Parametrii unui format chemat: `{{nume|a|b=c|…}}` → (nume, [părțile], cu imbricare de `{{ }}` și `[[ ]]`).
pub fn parti_format(interior: &str) -> (String, Vec<String>) {
    let b = interior.as_bytes();
    let mut parti = Vec::new();
    let (mut ad_a, mut ad_p) = (0i32, 0i32);
    let mut st = 0;
    let mut i = 0;
    while i < b.len() {
        if i + 1 < b.len() && b[i] == b'{' && b[i + 1] == b'{' {
            ad_a += 1;
            i += 2;
            continue;
        }
        if i + 1 < b.len() && b[i] == b'}' && b[i + 1] == b'}' {
            ad_a -= 1;
            i += 2;
            continue;
        }
        if i + 1 < b.len() && b[i] == b'[' && b[i + 1] == b'[' {
            ad_p += 1;
            i += 2;
            continue;
        }
        if i + 1 < b.len() && b[i] == b']' && b[i + 1] == b']' {
            ad_p -= 1;
            i += 2;
            continue;
        }
        if b[i] == b'|' && ad_a <= 0 && ad_p <= 0 {
            parti.push(String::from(&interior[st..i]));
            st = i + 1;
        }
        i += 1;
    }
    parti.push(String::from(&interior[st..]));
    let nume = parti.remove(0);
    (nume, parti)
}

/// Parametrul pozițional `k` (de la 1) dintre părți: cele fără `=` la primul nivel (sau `k=…` scris cu număr).
pub fn pozitional(parti: &[String], k: usize) -> Option<String> {
    let mut n = 0;
    for p in parti {
        let egal = egal_la_nivel_0(p);
        match egal {
            Some(e) => {
                if p[..e].trim().parse::<usize>().ok() == Some(k) {
                    return Some(String::from(&p[e + 1..]));
                }
            }
            None => {
                n += 1;
                if n == k {
                    return Some(p.clone());
                }
            }
        }
    }
    None
}

fn egal_la_nivel_0(p: &str) -> Option<usize> {
    let b = p.as_bytes();
    let mut ad = 0i32;
    let mut i = 0;
    while i < b.len() {
        if i + 1 < b.len() && (b[i] == b'{' && b[i + 1] == b'{' || b[i] == b'[' && b[i + 1] == b'[') {
            ad += 1;
            i += 2;
            continue;
        }
        if i + 1 < b.len() && (b[i] == b'}' && b[i + 1] == b'}' || b[i] == b']' && b[i + 1] == b']') {
            ad -= 1;
            i += 2;
            continue;
        }
        if b[i] == b'=' && ad == 0 {
            return Some(i);
        }
        if b[i] == b'<' {
            // `<span style="…">` în valoare: semnul `=` de acolo nu e al parametrului
            return None;
        }
        i += 1;
    }
    None
}

/// Parametrul cu nume `k` dintre părți.
pub fn cu_nume(parti: &[String], k: &str) -> Option<String> {
    for p in parti {
        if let Some(e) = egal_la_nivel_0(p) {
            if p[..e].trim() == k {
                return Some(String::from(p[e + 1..].trim()));
            }
        }
    }
    None
}

fn capat_format(b: &[u8], st: usize) -> Option<usize> {
    // `st` e la `{{`; întoarce indicele de după `}}`-ul care îl închide
    let mut ad = 0i32;
    let mut i = st;
    while i + 1 < b.len() {
        if b[i] == b'{' && b[i + 1] == b'{' {
            ad += 1;
            i += 2;
        } else if b[i] == b'}' && b[i + 1] == b'}' {
            ad -= 1;
            i += 2;
            if ad == 0 {
                return Some(i);
            }
        } else {
            i += 1;
        }
    }
    None
}

/// Ce s-a întâmplat cu un text.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Urme {
    /// Etichete `<pages>` înlocuite.
    pub pages: u64,
    /// Pagini scanate aduse.
    pub pagini_aduse: u64,
    /// Pagini scanate care lipsesc din arhivă.
    pub pagini_lipsa: u64,
    /// Pagini scanate sub [`CALITATE_MINIMA`].
    pub pagini_necorectate: u64,
    /// Etichete `<pages>` care nu se pot citi.
    pub pages_necitite: u64,
    /// Cuvinte rupte la capăt de pagină lipite.
    pub cuvinte_lipite: u64,
    /// Formate de formă înlocuite cu textul lor.
    pub formate_pastrate: u64,
    /// Tabele `{|` în textul de dinainte de desfacere (pierdute: desfacerea le scoate).
    pub tabele: u64,
    /// Semne de scanare scoase ([`fara_semne_de_scanare`]).
    pub semne_scanare: u64,
}

/// Paginile scanate, formatele (redirecționările lor), ca să se poată desface un text.
#[derive(Default, Clone, Debug)]
pub struct Biblioteca {
    /// `Pagină:` + numele: cheia e titlul fără prefix (`Carte.djvu/7`), normalizat.
    pub scanate: BTreeMap<String, Scanata>,
    /// Redirecționările formatelor (fără `Format:`).
    pub redirect: BTreeMap<String, String>,
    /// Formatele de licență: cele a căror sursă cheamă `{{Licență|…}}` (`DP-vechi`, `DP-expirat` …).
    pub licente: alloc::collections::BTreeSet<String>,
    /// Autorii ale căror pagini `Autor:` au `{{Copyvio|an}}`: opera lor e sub drepturi și poate fi publicată din `an`
    /// (0 dacă anul lipsește).
    pub protejati: BTreeMap<String, u32>,
}

fn fara_prefix(t: &str, pre: &[&str]) -> String {
    if let Some(p) = t.find(':') {
        let a: String = t[..p].trim().chars().flat_map(|c| c.to_lowercase()).collect();
        if pre.contains(&a.as_str()) {
            return normalizeaza(&t[p + 1..]);
        }
    }
    normalizeaza(t)
}

impl Biblioteca {
    /// O pagină din arhivă: `ns` 104 (paginile scanate) și 10 (formatele) se țin; celelalte nu.
    pub fn adauga(&mut self, ns: &str, titlu: &str, text: &str, redirect: Option<&str>) {
        match ns {
            "104" => {
                self.scanate.insert(fara_prefix(titlu, &["pagină", "page"]), Scanata::din_text(text));
            }
            "102" if redirect.is_none() => {
                let t = wikitext::fara_comentarii(text);
                let b = t.as_bytes();
                let mut i = 0;
                while i + 1 < b.len() {
                    if b[i] == b'{' && b[i + 1] == b'{' {
                        let Some(z) = capat_format(b, i) else { break };
                        let (nume, parti) = parti_format(&t[i + 2..z - 2]);
                        if normalizeaza(nume.trim()) == "Copyvio" {
                            let an = pozitional(&parti, 1).or_else(|| cu_nume(&parti, "an"))
                                .and_then(|x| x.trim().parse::<u32>().ok()).unwrap_or(0);
                            self.protejati.insert(fara_prefix(titlu, &["autor", "author"]), an);
                            break;
                        }
                        i = z;
                        continue;
                    }
                    i += 1;
                }
            }
            "10" => {
                let n = fara_prefix(titlu, &["format", "template"]);
                if let Some(r) = redirect {
                    self.redirect.insert(n, fara_prefix(r, &["format", "template"]));
                } else {
                    let m = sursa_fara_noinclude_mic(text);
                    if m.contains("{{licență") || m.contains("{{licenta") || m.contains("{{license") {
                        self.licente.insert(n);
                    }
                }
            }
            _ => {}
        }
    }

    fn rezolva(&self, n: &str) -> String {
        let mut n = normalizeaza(n);
        if let Some(p) = n.find(':') {
            let a: String = n[..p].trim().chars().flat_map(|c| c.to_lowercase()).collect();
            if a == "format" || a == "template" {
                n = normalizeaza(&n[p + 1..]);
            }
        }
        for _ in 0..6 {
            match self.redirect.get(&n) {
                Some(r) => n = r.clone(),
                None => break,
            }
        }
        n
    }

    /// (1) Etichetele `<pages …/>` înlocuite cu paginile scanate.
    pub fn cu_pagini(&self, w: &str, u: &mut Urme) -> String {
        let m = w.to_ascii_lowercase();
        let mut o = String::with_capacity(w.len());
        let mut i = 0;
        while let Some(a) = m[i..].find("<pages") {
            let a = i + a;
            let after = m.as_bytes().get(a + 6).copied();
            if !matches!(after, Some(b' ') | Some(b'\t') | Some(b'\n') | Some(b'/') | Some(b'>')) {
                o.push_str(&w[i..a + 6]);
                i = a + 6;
                continue;
            }
            let Some(z) = m[a..].find('>').map(|z| a + z + 1) else { break };
            o.push_str(&w[i..a]);
            i = z;
            let interior = w[a + 6..z - 1].trim_end_matches('/');
            let Some(p) = Pages::citeste(interior) else {
                u.pages_necitite += 1;
                continue;
            };
            u.pages += 1;
            let n = p.pagini.len();
            let mut bucati = Vec::with_capacity(n);
            for (k, nr) in p.pagini.iter().enumerate() {
                let cheie = normalizeaza(&alloc::format!("{}/{}", p.index, nr));
                let Some(s) = self.scanate.get(&cheie) else {
                    u.pagini_lipsa += 1;
                    continue;
                };
                if s.calitate != 0 && s.calitate < CALITATE_MINIMA || s.calitate == 255 {
                    u.pagini_necorectate += 1;
                }
                u.pagini_aduse += 1;
                let mut c = s.corp.clone();
                if let Some(x) = &p.doar_sectiune {
                    c = sectiune(&c, x);
                } else {
                    if k == 0 {
                        if let Some(x) = &p.de_la_sectiune {
                            c = de_la(&c, x);
                        }
                    }
                    if k + 1 == n {
                        if let Some(x) = &p.pana_la_sectiune {
                            c = pana_la(&c, x);
                        }
                    }
                }
                bucati.push(c);
            }
            let (t, l) = lipeste(&bucati);
            u.cuvinte_lipite += l;
            o.push_str(&t);
        }
        o.push_str(&w[i..]);
        o
    }

    /// (2) Formatele de formă ([`PASTRATE`]) înlocuite cu textul parametrului lor (și în interiorul lor).
    pub fn cu_formate_de_forma(&self, w: &str, u: &mut Urme) -> String {
        let b = w.as_bytes();
        let mut o = String::with_capacity(w.len());
        let mut i = 0;
        let mut ultim = 0;
        while i + 1 < b.len() {
            if !(b[i] == b'{' && b[i + 1] == b'{') || (i + 2 < b.len() && b[i + 2] == b'{') {
                i += 1;
                continue;
            }
            let Some(z) = capat_format(b, i) else { break };
            let (nume, parti) = parti_format(&w[i + 2..z - 2]);
            let n = self.rezolva(nume.trim());
            match PASTRATE.iter().find(|(x, _)| *x == n) {
                Some(&(_, k)) => {
                    o.push_str(&w[ultim..i]);
                    u.formate_pastrate += 1;
                    if let Some(t) = pozitional(&parti, k) {
                        o.push_str(&self.cu_formate_de_forma(&t, u));
                    }
                    i = z;
                    ultim = z;
                }
                None => i = z, // celelalte formate: rămân pentru desfacere, care le scoate întregi
            }
        }
        o.push_str(&w[ultim..]);
        o
    }

    /// Textul gata: (1) paginile scanate, (2) formatele de formă, (3) desfacerea wikitext-ului.
    pub fn text(&self, w: &str) -> (String, Urme) {
        let mut u = Urme::default();
        let t = wikitext::fara_comentarii(w);
        let t = self.cu_pagini(&t, &mut u);
        let t = wikitext::fara_comentarii(&t);
        let t = self.cu_formate_de_forma(&t, &mut u);
        let t = fara_categorii(&t);
        u.tabele = numara_tabele(&t);
        let (t, n) = fara_semne_de_scanare(&wikitext::desface(&t));
        u.semne_scanare = n;
        (t, u)
    }

    /// Autorul și traducătorul din antetul `{{Titlu|autor=…|traducător=…}}` (sau `{{Capitol|…|autor}}`), desfăcute.
    pub fn antet(&self, w: &str) -> (String, String) {
        let b = w.as_bytes();
        let mut i = 0;
        while i + 1 < b.len() {
            if b[i] == b'{' && b[i + 1] == b'{' {
                let Some(z) = capat_format(b, i) else { break };
                let (nume, parti) = parti_format(&w[i + 2..z - 2]);
                let n = self.rezolva(nume.trim());
                let curat = |x: Option<String>| x.map(|x| String::from(wikitext::desface(&x)
                    .trim_matches(|c: char| c.is_whitespace() || c == '\u{200E}' || c == '\u{200F}')))
                    .unwrap_or_default();
                if n == "Titlu" {
                    let mut a = curat(cu_nume(&parti, "autor"));
                    if a.is_empty() {
                        a = curat(cu_nume(&parti, "override_author"));
                    }
                    return (a, curat(cu_nume(&parti, "traducător")));
                }
                if n == "Capitol" {
                    return (curat(pozitional(&parti, 2)), String::new());
                }
                i = z;
                continue;
            }
            i += 1;
        }
        (String::new(), String::new())
    }

    /// Câmpurile antetului `{{Titlu|…}}` folosite de regula celor 70 de ani: `autor`, `autor2`, `traducător`, `an`
    /// (desfăcute) și dacă are `niciunautor` (nevid). Fără antet: totul gol.
    pub fn antet_drepturi(&self, w: &str) -> (String, String, String, String, bool) {
        let b = w.as_bytes();
        let mut i = 0;
        while i + 1 < b.len() {
            if b[i] == b'{' && b[i + 1] == b'{' {
                let Some(z) = capat_format(b, i) else { break };
                let (nume, parti) = parti_format(&w[i + 2..z - 2]);
                if self.rezolva(nume.trim()) == "Titlu" {
                    let curat = |x: Option<String>| x.map(|x| String::from(wikitext::desface(&x)
                        .trim_matches(|c: char| c.is_whitespace() || c == '\u{200E}' || c == '\u{200F}')))
                        .unwrap_or_default();
                    let mut a = curat(cu_nume(&parti, "autor"));
                    if a.is_empty() {
                        a = curat(cu_nume(&parti, "override_author"));
                    }
                    let niciunul = !curat(cu_nume(&parti, "niciunautor")).is_empty();
                    return (a, curat(cu_nume(&parti, "autor2")), curat(cu_nume(&parti, "traducător")),
                        curat(cu_nume(&parti, "an")), niciunul);
                }
                i = z;
                continue;
            }
            i += 1;
        }
        (String::new(), String::new(), String::new(), String::new(), false)
    }

    /// Formatele de licență din pagină (în ordinea apariției, fiecare o dată).
    pub fn licente_pagina(&self, w: &str) -> Vec<String> {
        let mut v: Vec<String> = Vec::new();
        let t = wikitext::fara_comentarii(w);
        let b = t.as_bytes();
        let mut i = 0;
        while i + 1 < b.len() {
            if b[i] == b'{' && b[i + 1] == b'{' {
                let Some(z) = capat_format(b, i) else { break };
                let (nume, _) = parti_format(&t[i + 2..z - 2]);
                let n = self.rezolva(nume.trim());
                if self.licente.contains(&n) && !v.contains(&n) {
                    v.push(n);
                }
                i = z;
                continue;
            }
            i += 1;
        }
        v
    }

    /// Pagina e de dezambiguizare (`{{Dezambig}}`).
    pub fn e_dezambiguizare(&self, w: &str) -> bool {
        let mut gasit = false;
        let b = w.as_bytes();
        let mut i = 0;
        while i + 1 < b.len() {
            if b[i] == b'{' && b[i + 1] == b'{' {
                let Some(z) = capat_format(b, i) else { break };
                let (nume, _) = parti_format(&w[i + 2..z - 2]);
                let n = self.rezolva(nume.trim());
                if n == "Dezambig" || n == "Dezambiguizare" {
                    gasit = true;
                    break;
                }
                i = z;
                continue;
            }
            i += 1;
        }
        gasit
    }
}

/// Legăturile spre categorii (`[[Categorie:X]]`, `[[Category:X]]`) scoase din text: la textele vechi categoriile merg
/// în câmpul lor (`categorii`), nu în text.
pub fn fara_categorii(t: &str) -> String {
    let mut o = String::with_capacity(t.len());
    let mut i = 0;
    while let Some(a) = t[i..].find("[[") {
        let a = i + a;
        let Some(z) = t[a..].find("]]").map(|z| a + z + 2) else { break };
        let inter = &t[a + 2..z - 2];
        let tinta = inter.split('|').next().unwrap_or("").trim();
        let e_cat = match tinta.find(':') {
            Some(p) if !tinta.starts_with(':') && !inter.contains("[[") => {
                let pre: String = tinta[..p].trim().chars().flat_map(|c| c.to_lowercase()).collect();
                wikitext::CATEGORII.contains(&pre.as_str())
            }
            _ => false,
        };
        if e_cat {
            o.push_str(&t[i..a]);
            i = z;
        } else {
            o.push_str(&t[i..a + 2]);
            i = a + 2;
        }
    }
    o.push_str(&t[i..]);
    o
}

fn sursa_fara_noinclude_mic(t: &str) -> String {
    fara_noinclude(t).to_lowercase()
}

/// Curățarea semnelor lăsate de scanare (TEXTE-VECHI.md, regula 6): cratima moale U+00AD (invizibilă) dispare; `¬`
/// între două litere (semnul cuvântului despărțit în carte) dispare. Întoarce și câte s-au scos.
pub fn fara_semne_de_scanare(t: &str) -> (String, u64) {
    let c: Vec<char> = t.chars().collect();
    let mut o = String::with_capacity(t.len());
    let mut n = 0u64;
    for (i, &x) in c.iter().enumerate() {
        if x == '\u{AD}' {
            n += 1;
            continue;
        }
        if x == '¬' && i > 0 && i + 1 < c.len() && c[i - 1].is_alphabetic() && c[i + 1].is_alphabetic() {
            n += 1;
            continue;
        }
        o.push(x);
    }
    (o, n)
}

fn numara_tabele(t: &str) -> u64 {
    t.split('\n').filter(|r| r.trim_start_matches([' ', ':']).starts_with("{|")).count() as u64
}

/// Cât din textul paginii (fără antet, fără spații) stă în legături `[[…]]`: aproape 1 la o pagină de cuprins.
pub fn parte_legaturi(w: &str) -> f64 {
    let t = wikitext::fara_comentarii(w);
    let b = t.as_bytes();
    // antetul și celelalte formate nu se numără
    let mut fara_formate = String::with_capacity(t.len());
    let mut i = 0;
    let mut ultim = 0;
    while i + 1 < b.len() {
        if b[i] == b'{' && b[i + 1] == b'{' {
            match capat_format(b, i) {
                Some(z) => {
                    fara_formate.push_str(&t[ultim..i]);
                    i = z;
                    ultim = z;
                    continue;
                }
                None => break,
            }
        }
        i += 1;
    }
    fara_formate.push_str(&t[ultim..]);
    // fără legăturile spre categorii
    let mut in_leg = 0usize;
    let mut total = 0usize;
    let fb = fara_formate.as_bytes();
    let mut ad = 0i32;
    let mut k = 0;
    while k < fb.len() {
        if k + 1 < fb.len() && fb[k] == b'[' && fb[k + 1] == b'[' {
            ad += 1;
            k += 2;
            continue;
        }
        if k + 1 < fb.len() && fb[k] == b']' && fb[k + 1] == b']' {
            ad -= 1;
            k += 2;
            continue;
        }
        let c = fb[k];
        if !c.is_ascii_whitespace() && c != b'*' && c != b'#' && c != b':' {
            total += 1;
            if ad > 0 {
                in_leg += 1;
            }
        }
        k += 1;
    }
    if total == 0 {
        0.0
    } else {
        in_leg as f64 / total as f64
    }
}

/// Literele ortografiei vechi (`ĭ ŭ ĕ ê â` în mijlocul cuvântului nu se pot ține separat de cele de azi; aici doar
/// `ĭ ŭ ĕ`, care azi nu se mai scriu): textul le are? (Nu se aduc la zi — întrebarea 5 a centrului.)
pub fn ortografie_veche(t: &str) -> bool {
    t.contains(['ĭ', 'ŭ', 'ĕ', 'Ĭ', 'Ŭ', 'Ĕ'])
}
