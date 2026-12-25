//! Categoriile articolelor (runda a cincisprezecea, pentru `biblioteca`, B2): ce categorii are fiecare articol al
//! enciclopediei, citite din wikitext, și ce categorii îi pun formatele (șabloanele) pe care le folosește. Regulile sunt
//! scrise de noi, în `../CATEGORII.md`; aici doar codul (`no_std + alloc`, fără dependențe).
//!
//! - [`din_text`]: legăturile `[[Categorie:X|cheie]]` / `[[Category:X]]` scrise în pagină (nu `[[:Categorie:X]]`, care e
//!   o legătură obișnuită), după ce comentariile și `<nowiki>` / `<pre>` sunt scoase; un nume care conține `{` sau `}`
//!   (făcut de un format sau de un parametru) nu se ia.
//! - [`formate_folosite`]: numele formatelor chemate în pagină (`{{Nume|…}}`, la orice adâncime), fără parametrii
//!   `{{{…}}}`, fără funcțiile `{{#if:…}}` și cuvintele magice (`{{PAGENAME}}`, `{{DEFAULTSORT:…}}`).
//! - [`din_format`]: categoriile pe care un format le pune **sigur** paginii care îl cheamă: cele scrise în sursa lui în
//!   afara oricărui `{{…}}` (deci nu în ramurile lui `{{#if:…}}` și nu din parametri), cu `<noinclude>` scos și, dacă
//!   există, doar ce e în `<onlyinclude>`; plus [`chemari_sigure`]: formatele chemate de el tot în afara oricărui `{{…}}`
//!   (ca să se poată urma lanțul format → format).
//! - [`normalizeaza`]: forma unui nume (`_` → spațiu, spațiile strânse, prima literă mare), ca în MediaWiki.

use alloc::collections::BTreeSet;
use alloc::string::String;
use alloc::vec::Vec;

use crate::wikitext::{fara_comentarii, literal, CATEGORII};

/// Ce scrie programul `categorii` în numărători (crește când se schimbă o regulă din CATEGORII.md).
pub const REGULI: &str = "pachet_kronos::categorii v1 (CATEGORII.md, reguli scrise de e25-pachete)";

/// Prefixele formatelor: `{{Format:X}}` = `{{X}}`.
pub const FORMAT: &[&str] = &["format", "template"];

/// Numele unei pagini în forma lui MediaWiki: `_` → spațiu, spațiile (și cele de nedespărțire) strânse câte unul,
/// capetele tăiate, prima literă mare.
pub fn normalizeaza(n: &str) -> String {
    let mut o = String::with_capacity(n.len());
    let mut sp = false;
    for c in n.chars() {
        let c = if c == '_' || c == '\u{A0}' || c == '\t' { ' ' } else { c };
        if c == ' ' {
            sp = true;
            continue;
        }
        if sp && !o.is_empty() {
            o.push(' ');
        }
        sp = false;
        if o.is_empty() {
            for u in c.to_uppercase() {
                o.push(u);
            }
        } else {
            o.push(c);
        }
    }
    o
}

fn prefix_mic(t: &str) -> Option<(String, &str)> {
    let p = t.find(':')?;
    let pre: String = t[..p].trim().chars().flat_map(|c| c.to_lowercase()).collect();
    Some((pre.replace('_', " "), &t[p + 1..]))
}

/// Dacă ținta unei legături e o categorie, numele ei normalizat (fără cheia de ordonare). `[[:Categorie:X]]` nu e.
fn categorie_din_tinta(interior: &str) -> Option<String> {
    let tinta = match interior.find('|') {
        Some(p) => &interior[..p],
        None => interior,
    };
    let t = tinta.trim();
    if t.starts_with(':') {
        return None;
    }
    let (pre, rest) = prefix_mic(t)?;
    if !CATEGORII.contains(&pre.as_str()) {
        return None;
    }
    if rest.contains('{') || rest.contains('}') || rest.contains('[') || rest.contains(']') || rest.contains('\n') {
        return None;
    }
    let n = normalizeaza(rest);
    if n.is_empty() {
        None
    } else {
        Some(n)
    }
}

fn adauga_unic(v: &mut Vec<String>, vazute: &mut BTreeSet<String>, n: String) {
    if vazute.insert(n.clone()) {
        v.push(n);
    }
}

/// Parcurge `s` și cheamă `f(interior, adâncime)` pentru fiecare legătură `[[…]]` (cele imbricate în ea nu), unde
/// adâncimea = câte `{{` / `{{{` sunt deschise în jurul ei; și `g(nume, adâncime)` pentru fiecare `{{…` (nu `{{{`).
fn parcurge(s: &str, mut f: impl FnMut(&str, usize), mut g: impl FnMut(&str, usize)) {
    let b = s.as_bytes();
    let mut stiva: Vec<u8> = Vec::new(); // 2 = {{, 3 = {{{
    let mut i = 0;
    while i < b.len() {
        if b[i] == b'{' && i + 1 < b.len() && b[i + 1] == b'{' {
            let mut n = 0;
            while i + n < b.len() && b[i + n] == b'{' {
                n += 1;
            }
            // `{{{{{` …: cât mai multe `{{{`, restul `{{`, ca MediaWiki (aproape); la noi contează doar adâncimea
            let mut r = n;
            while r >= 2 {
                if r == 2 || r == 4 {
                    stiva.push(2);
                    r -= 2;
                } else {
                    stiva.push(3);
                    r -= 3;
                }
            }
            // numele: primul `{{` (nu `{{{`) din acest șir, dacă ultimul deschis e un format
            if *stiva.last().unwrap() == 2 {
                let st = i + n;
                let mut z = st;
                while z < b.len() && b[z] != b'|' && b[z] != b'}' && b[z] != b'{' && b[z] != b'\n' {
                    z += 1;
                }
                let deschise = stiva.len() - 1;
                g(&s[st..z], deschise);
            }
            i += n - r;
            continue;
        }
        if b[i] == b'}' && i + 1 < b.len() && b[i + 1] == b'}' {
            match stiva.last() {
                Some(3) if i + 2 < b.len() && b[i + 2] == b'}' => {
                    stiva.pop();
                    i += 3;
                }
                Some(_) => {
                    stiva.pop();
                    i += 2;
                }
                None => i += 2,
            }
            continue;
        }
        if b[i] == b'[' && i + 1 < b.len() && b[i + 1] == b'[' {
            // capătul legăturii, cu imbricare
            let mut adanc = 0;
            let mut k = i;
            let mut capat = None;
            while k + 1 < b.len() {
                if b[k] == b'[' && b[k + 1] == b'[' {
                    adanc += 1;
                    k += 2;
                } else if b[k] == b']' && b[k + 1] == b']' {
                    adanc -= 1;
                    k += 2;
                    if adanc == 0 {
                        capat = Some(k);
                        break;
                    }
                } else {
                    k += 1;
                }
            }
            if let Some(z) = capat {
                f(&s[i + 2..z - 2], stiva.len());
                // formatele din legătură (de ex. `[[X|{{Y}}]]`) se văd și ele: nu sărim peste interior
                i += 2;
                continue;
            }
            i += 2;
            continue;
        }
        i += 1;
    }
}

fn pregatit(w: &str) -> String {
    literal(&fara_comentarii(w))
}

/// Categoriile scrise în pagină, în ordinea în care apar, fiecare o dată.
pub fn din_text(w: &str) -> Vec<String> {
    let t = pregatit(w);
    let mut v = Vec::new();
    let mut vaz = BTreeSet::new();
    parcurge(&t, |inter, _| {
        if let Some(n) = categorie_din_tinta(inter) {
            adauga_unic(&mut v, &mut vaz, n);
        }
    }, |_, _| {});
    v
}

/// Cuvintele magice fără `:` (variabilele MediaWiki, lista publică din documentația lui), care se scriu ca formatele
/// dar nu sunt formate.
pub const MAGICE: &[&str] = &[
    "!", "=", "!!", "PAGENAME", "PAGENAMEE", "FULLPAGENAME", "FULLPAGENAMEE", "BASEPAGENAME", "BASEPAGENAMEE",
    "SUBPAGENAME", "SUBPAGENAMEE", "ROOTPAGENAME", "ROOTPAGENAMEE", "TALKPAGENAME", "SUBJECTPAGENAME", "ARTICLEPAGENAME",
    "NAMESPACE", "NAMESPACEE", "NAMESPACENUMBER", "TALKSPACE", "SUBJECTSPACE", "ARTICLESPACE", "SITENAME", "SERVER",
    "SERVERNAME", "SCRIPTPATH", "STYLEPATH", "CURRENTVERSION", "CONTENTLANGUAGE", "CONTENTLANG", "DIRMARK", "DIRECTIONMARK",
    "CURRENTYEAR", "CURRENTMONTH", "CURRENTMONTH1", "CURRENTMONTH2", "CURRENTMONTHNAME", "CURRENTMONTHNAMEGEN",
    "CURRENTMONTHABBREV", "CURRENTDAY", "CURRENTDAY2", "CURRENTDOW", "CURRENTDAYNAME", "CURRENTTIME", "CURRENTHOUR",
    "CURRENTWEEK", "CURRENTTIMESTAMP", "LOCALYEAR", "LOCALMONTH", "LOCALMONTH1", "LOCALMONTH2", "LOCALMONTHNAME",
    "LOCALMONTHNAMEGEN", "LOCALMONTHABBREV", "LOCALDAY", "LOCALDAY2", "LOCALDOW", "LOCALDAYNAME", "LOCALTIME",
    "LOCALHOUR", "LOCALWEEK", "LOCALTIMESTAMP", "NUMBEROFPAGES", "NUMBEROFARTICLES", "NUMBEROFFILES", "NUMBEROFEDITS",
    "NUMBEROFUSERS", "NUMBEROFADMINS", "NUMBEROFACTIVEUSERS", "PAGEID", "REVISIONID", "REVISIONDAY", "REVISIONDAY2",
    "REVISIONMONTH", "REVISIONMONTH1", "REVISIONYEAR", "REVISIONTIMESTAMP", "REVISIONUSER", "REVISIONSIZE",
];

/// Numele unui format chemat (`{{Nume|…}}`) în forma normalizată, fără `Format:`; `None` pentru funcții (`#if:`),
/// cuvinte magice (`PAGENAME`, `DEFAULTSORT:…`), `subst:` / `safesubst:` sau nume goale.
pub fn nume_format(chemare: &str) -> Option<String> {
    let t = chemare.trim();
    if t.is_empty() || t.starts_with('#') {
        return None;
    }
    let t = t.strip_prefix(':').unwrap_or(t);
    let mut t = t;
    loop {
        match prefix_mic(t) {
            Some((pre, rest)) if pre == "subst" || pre == "safesubst" || pre == "msgnw" || pre == "msg" => t = rest,
            _ => break,
        }
    }
    if let Some((pre, rest)) = prefix_mic(t) {
        if FORMAT.contains(&pre.as_str()) {
            let n = normalizeaza(rest);
            return if n.is_empty() { None } else { Some(n) };
        }
        return None; // `DEFAULTSORT:`, `Wikipedia:…`, `int:` …: nu e format obișnuit
    }
    // cuvintele magice fără `:` sunt scrise cu litere mari (PAGENAME, CURRENTYEAR, !, =)
    if MAGICE.contains(&t) {
        return None;
    }
    let n = normalizeaza(t);
    if n.is_empty() {
        None
    } else {
        Some(n)
    }
}

/// Formatele chemate în pagină, la orice adâncime, în ordinea primei apariții, fiecare o dată.
pub fn formate_folosite(w: &str) -> Vec<String> {
    let t = pregatit(w);
    let mut v = Vec::new();
    let mut vaz = BTreeSet::new();
    parcurge(&t, |_, _| {}, |n, _| {
        if let Some(n) = nume_format(n) {
            adauga_unic(&mut v, &mut vaz, n);
        }
    });
    v
}

fn fara_eticheta_cu_continut(s: &str, et: &str) -> String {
    let deschis = alloc::format!("<{}>", et);
    let inchis = alloc::format!("</{}>", et);
    let mut o = String::with_capacity(s.len());
    let mut i = 0;
    let m: String = s.to_ascii_lowercase();
    while let Some(a) = m[i..].find(&deschis) {
        let a = i + a;
        o.push_str(&s[i..a]);
        match m[a..].find(&inchis) {
            Some(z) => i = a + z + inchis.len(),
            None => return o,
        }
    }
    o.push_str(&s[i..]);
    o
}

fn doar_onlyinclude(s: &str) -> Option<String> {
    let m = s.to_ascii_lowercase();
    if !m.contains("<onlyinclude>") {
        return None;
    }
    let mut o = String::new();
    let mut i = 0;
    while let Some(a) = m[i..].find("<onlyinclude>") {
        let a = i + a + "<onlyinclude>".len();
        match m[a..].find("</onlyinclude>") {
            Some(z) => {
                o.push_str(&s[a..a + z]);
                i = a + z + "</onlyinclude>".len();
            }
            None => {
                o.push_str(&s[a..]);
                break;
            }
        }
    }
    Some(o)
}

/// Ce intră din sursa unui format în pagina care îl cheamă: comentariile scoase, `<noinclude>…</noinclude>` scos, doar
/// `<onlyinclude>` dacă există; etichetele `<includeonly>` dispar, conținutul lor rămâne.
pub fn sursa_inclusa(w: &str) -> String {
    let t = fara_comentarii(w);
    let t = match doar_onlyinclude(&t) {
        Some(x) => x,
        None => fara_eticheta_cu_continut(&t, "noinclude"),
    };
    t.replace("<includeonly>", "").replace("</includeonly>", "")
}

/// Categoriile pe care formatul le pune sigur paginii care îl cheamă (în afara oricărui `{{…}}`).
pub fn din_format(w: &str) -> Vec<String> {
    let t = literal(&sursa_inclusa(w));
    let mut v = Vec::new();
    let mut vaz = BTreeSet::new();
    parcurge(&t, |inter, adanc| {
        if adanc == 0 {
            if let Some(n) = categorie_din_tinta(inter) {
                adauga_unic(&mut v, &mut vaz, n);
            }
        }
    }, |_, _| {});
    v
}

/// Formatele chemate de un format în afara oricărui alt `{{…}}` (chemate deci de fiecare dată), fiecare o dată.
pub fn chemari_sigure(w: &str) -> Vec<String> {
    let t = literal(&sursa_inclusa(w));
    let mut v = Vec::new();
    let mut vaz = BTreeSet::new();
    parcurge(&t, |_, _| {}, |n, adanc| {
        if adanc == 0 {
            if let Some(n) = nume_format(n) {
                adauga_unic(&mut v, &mut vaz, n);
            }
        }
    });
    v
}

/// Ținta unei redirecționări (`#REDIRECT [[X]]` / `#REDIRECTEAZA [[X]]`), din atributul arhivei sau din text.
pub fn tinta_redirect(redirect: Option<&str>) -> Option<String> {
    redirect.map(normalizeaza)
}

/// Ce știm despre formate: pentru fiecare format (numele fără `Format:`), categoriile lui sigure, chemările lui sigure
/// și ținta, dacă e redirecționare.
#[derive(Default, Clone, Debug)]
pub struct Formate {
    pub sigure: alloc::collections::BTreeMap<String, (Vec<String>, Vec<String>)>,
    pub redirect: alloc::collections::BTreeMap<String, String>,
}

/// Câte formate imbricate se urmează cel mult (format → format → …).
pub const ADANCIME_FORMATE: usize = 6;

impl Formate {
    /// Adaugă pagina unui format (`titlu` cu sau fără `Format:`).
    pub fn adauga(&mut self, titlu: &str, text: &str, redirect: Option<&str>) {
        let n = match prefix_mic(titlu) {
            Some((pre, rest)) if FORMAT.contains(&pre.as_str()) => normalizeaza(rest),
            _ => normalizeaza(titlu),
        };
        if let Some(r) = redirect {
            let r = match prefix_mic(r) {
                Some((pre, rest)) if FORMAT.contains(&pre.as_str()) => normalizeaza(rest),
                _ => normalizeaza(r),
            };
            self.redirect.insert(n, r);
            return;
        }
        self.sigure.insert(n, (din_format(text), chemari_sigure(text)));
    }

    fn rezolva<'a>(&'a self, n: &'a str) -> Option<&'a str> {
        let mut n = n;
        for _ in 0..ADANCIME_FORMATE {
            match self.redirect.get(n) {
                Some(r) => n = r,
                None => return Some(n),
            }
        }
        None
    }

    /// Categoriile puse sigur de formatul `n` (cu lanțul format → format, cel mult [`ADANCIME_FORMATE`], fără bucle).
    pub fn categorii(&self, n: &str) -> Vec<String> {
        let mut v = Vec::new();
        let mut vaz = BTreeSet::new();
        let mut vizitate = BTreeSet::new();
        self.urmeaza(n, 0, &mut v, &mut vaz, &mut vizitate);
        v
    }

    fn urmeaza(&self, n: &str, ad: usize, v: &mut Vec<String>, vaz: &mut BTreeSet<String>,
               vizitate: &mut BTreeSet<String>) {
        if ad >= ADANCIME_FORMATE {
            return;
        }
        let Some(r) = self.rezolva(n) else { return };
        if !vizitate.insert(String::from(r)) {
            return;
        }
        if let Some((cat, chem)) = self.sigure.get(r) {
            for c in cat {
                adauga_unic(v, vaz, c.clone());
            }
            for c in chem {
                self.urmeaza(c, ad + 1, v, vaz, vizitate);
            }
        }
    }
}
