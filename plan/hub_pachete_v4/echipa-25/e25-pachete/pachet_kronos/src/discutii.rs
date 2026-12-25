//! Conversație scrisă de oameni din paginile de discuții ale Wikipediei (runda a unsprezecea; regulile în
//! `../DISCUTII.md`, scrise de noi): pagina „Wikipedia:Oracol…” / „Wikipedia:Cafenea…” → fire (titlul secțiunii,
//! întrebarea, răspunsurile în ordine), cu semnăturile, numele de utilizator și datele semnăturilor scoase.
//!
//! Un fir = o secțiune `== … ==`. O replică se termină la o semnătură (data „9 decembrie 2021 17:09 (EET)”), la un
//! șablon „nesemnat”, sau acolo unde se schimbă adâncimea (numărul de `:` de la începutul rândului). Prima replică e
//! întrebarea. Numele din semnături se folosesc doar ca să se știe dacă o replică e a celui care a întrebat
//! (`de_la_intrebator`); nu ies nicăieri.

use alloc::format;
use alloc::string::String;
use alloc::vec::Vec;

use crate::pyjson;
use crate::wikitext;

/// Versiunea regulilor (intră în manifest).
pub const REGULI: &str = "pachet_kronos::discutii v1 (DISCUTII.md, reguli scrise de e25-pachete)";

/// Paginile luate implicit: titlurile din spațiul 4 („Wikipedia:”) care încep așa.
pub const PREFIXE: &[&str] = &["Wikipedia:Oracol", "Wikipedia:Cafenea"];

const LUNI: &[&str] = &[
    "ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie",
    "noiembrie", "decembrie", "january", "february", "march", "april", "may", "june", "july", "september",
    "october", "november", "december",
];

/// Începuturile legăturilor care duc la un utilizator (fără `[[`, comparate fără deosebire de litere mari).
const SPRE_UTILIZATOR: &[&str] = &[
    "utilizator:", "user:", "discuție utilizator:", "discuţie utilizator:", "discuție utilizator:",
    "discuţie utilizator:", "user talk:", "utilizator discuție:", "special:contribuții/", "special:contribuţii/",
    "special:contributions/", "special:contribuții/", "special:contribuţii/",
];

#[derive(Clone, Debug, PartialEq)]
pub struct Replica {
    pub text: String,
    /// Numărul de `:` de la începutul primului rând.
    pub adancime: u32,
    pub de_la_intrebator: bool,
    pub semnata: bool,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Fir {
    /// Al câtelea fir din pagină (de la 1).
    pub nr: usize,
    pub titlu: String,
    /// Anul din semnătura întrebării (sau din prima semnătură a firului); `None` = nicio semnătură.
    pub an: Option<u32>,
    pub intrebare: String,
    pub raspunsuri: Vec<Replica>,
    /// Semnele pentru cititor (`NUME`: a rămas [`crate::anonim::SEMN_NUME`] în text).
    pub semne: Vec<String>,
}

/// Ce s-a lăsat deoparte dintr-o pagină.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Numaratori {
    pub sectiuni: u64,
    pub fara_raspuns: u64,
    pub fara_intrebare: u64,
    pub replici_goale: u64,
    pub semnaturi: u64,
    /// Nume de utilizator scrise simplu în text, înlocuite cu [`LOC_NUME`] (sau cu semnul lui `anonim`).
    pub nume_inlocuite: u64,
    /// Din ele: bucăți de nume ale vorbitorilor firului („Andrei” din „Andrei Ionescu”; doar cu `anonim`).
    pub parti_nume: u64,
    /// Ce a făcut `anonim` cu numele (doar cu [`Optiuni::anonim`]).
    pub anonim: crate::anonim::Contori,
    /// Fire cu semnul `NUME` (un nume n-a putut fi scos fără să strice fraza).
    pub fire_cu_nume: u64,
    // regulile discuțiilor articolelor (RETETA.md §3; doar cu [`Optiuni::articole`])
    /// Fire aruncate întregi pentru o adresă de e-mail / un telefon / o adresă poștală.
    pub fire_email: u64,
    pub fire_telefon: u64,
    pub fire_adresa: u64,
    /// Replici scoase: semnate de un robot, doar un șablon, sub 3 cuvinte.
    pub replici_robot: u64,
    pub replici_sablon: u64,
    pub replici_scurte: u64,
    /// Fire lăsate deoparte: un singur vorbitor; niciun răspuns de peste 20 de cuvinte al altcuiva.
    pub fire_un_vorbitor: u64,
    pub fire_fara_raspuns_lung: u64,
}

/// Cum se citesc firele.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Optiuni {
    /// Numele scoase cu `anonim` (fraza pusă la loc), nu înlocuite cu [`LOC_NUME`].
    pub anonim: bool,
    /// Regulile discuțiilor articolelor (`biblioteca/retete/discutii-articole/RETETA.md` §3, regulile 4–6).
    pub articole: bool,
    /// Cu `anonim`: numele de căutat în plus față de cele din pagina însăși (de exemplu numele din legăturile tuturor
    /// paginilor citite; vezi [`nume_globale`]).
    pub nume_globale: Vec<String>,
}

/// Numele utilizatorilor spre care duc legături într-un wikitext (normalizate, de cel puțin 3 litere).
pub fn nume_din_legaturi(w: &str) -> Vec<String> {
    legaturi_utilizator(&wikitext::fara_comentarii(w)).into_iter().map(|(_, _, n)| n)
        .filter(|n| n.chars().count() >= 3 && n.chars().any(|c| c.is_alphabetic())).collect()
}

/// Numele din legăturile tuturor paginilor, fără cele care sunt și cuvinte obișnuite: un nume de un singur cuvânt
/// care apare scris cu literă mică, ca vorbă, de cel puțin `prag` ori în aceleași pagini („Nord”, „Bine”) nu se caută
/// în afara paginilor în care are legătură. Întoarce lista și câte nume au fost lăsate deoparte așa.
pub fn nume_globale(pagini: &[&str], prag: usize) -> (Vec<String>, usize) {
    let mut toate: alloc::collections::BTreeSet<String> = alloc::collections::BTreeSet::new();
    for w in pagini {
        toate.extend(nume_din_legaturi(w));
    }
    // cuvintele scrise cu literă mică din pagini, numărate
    let mici: alloc::collections::BTreeSet<String> = toate.iter().filter(|n| !n.contains(' ')).map(|n| mic(n)).collect();
    let mut frecv: alloc::collections::BTreeMap<String, usize> = alloc::collections::BTreeMap::new();
    // doar cuvintele din proză: nu cele lipite de `:` `/` `.` `@` `=` `_` `|` `[` `]` `#` `&` `%` (ținte de legături,
    // adrese, semnături scrise cu literă mică)
    let lipit = |c: Option<char>| c.is_some_and(|x| ":/.@=_|[]#&%~".contains(x));
    for w in pagini {
        let mut i = 0;
        let b = w.as_bytes();
        while i < w.len() {
            let c0 = w[i..].chars().next().unwrap();
            if !c0.is_alphanumeric() {
                i += c0.len_utf8();
                continue;
            }
            let z = w[i..].char_indices().find(|(_, c)| !c.is_alphanumeric()).map(|(k, _)| i + k).unwrap_or(w.len());
            let cuv = &w[i..z];
            let _ = b;
            let mut dupa = w[z..].chars();
            let d0 = dupa.next();
            let lipit_dupa = d0.is_some_and(|x| x != '.' && lipit(Some(x)))
                || (d0 == Some('.') && dupa.next().is_some_and(|x| x.is_alphanumeric()));
            if c0.is_lowercase() && mici.contains(cuv) && !lipit(w[..i].chars().last()) && !lipit_dupa {
                *frecv.entry(String::from(cuv)).or_default() += 1;
            }
            i = z;
        }
    }
    let mut v = Vec::new();
    let mut lasate = 0;
    for n in toate {
        if !n.contains(' ') && frecv.get(&mic(&n)).copied().unwrap_or(0) >= prag {
            lasate += 1;
            continue;
        }
        v.push(n);
    }
    v.sort_by(|a, b| b.len().cmp(&a.len()).then(a.cmp(b)));
    (v, lasate)
}

impl Numaratori {
    pub fn aduna(&mut self, n: &Numaratori) {
        self.sectiuni += n.sectiuni;
        self.fara_raspuns += n.fara_raspuns;
        self.fara_intrebare += n.fara_intrebare;
        self.replici_goale += n.replici_goale;
        self.semnaturi += n.semnaturi;
        self.nume_inlocuite += n.nume_inlocuite;
        self.parti_nume += n.parti_nume;
        self.anonim.aduna(&n.anonim);
        self.fire_cu_nume += n.fire_cu_nume;
        self.fire_email += n.fire_email;
        self.fire_telefon += n.fire_telefon;
        self.fire_adresa += n.fire_adresa;
        self.replici_robot += n.replici_robot;
        self.replici_sablon += n.replici_sablon;
        self.replici_scurte += n.replici_scurte;
        self.fire_un_vorbitor += n.fire_un_vorbitor;
        self.fire_fara_raspuns_lung += n.fire_fara_raspuns_lung;
    }
}

/// O pagină se ia dacă e în spațiul 4, nu e redirecționare și titlul începe cu unul din `prefixe`.
pub fn se_ia(titlu: &str, ns: &str, redirect: bool, prefixe: &[&str]) -> bool {
    ns == "4" && !redirect && prefixe.iter().any(|p| titlu.starts_with(p))
}

fn mic(s: &str) -> String {
    s.chars().flat_map(|c| c.to_lowercase()).collect()
}

/// O dată de semnătură care începe la octetul `i` din `s`: `ZZ luna AAAA HH:MM (ZONA)`; întoarce (sfârșitul, anul).
/// Prescurtările lunilor primite doar în forma „largă” (cu `anonim`): „14 Dec 2004 22:35 (UTC)”, „3 ian. 2008 …”.
const LUNI_SCURTE: &[&str] = &["ian", "feb", "mar", "apr", "iun", "iul", "aug", "sep", "sept", "oct", "noi", "nov", "dec",
    "jan", "jun", "jul"];

/// Ca [`data_la`]; `larg` primește și lunile prescurtate și o virgulă după an („17 ianuarie 2009, 15:25 (EET)”).
fn data_la_cu(s: &str, i: usize, larg: bool) -> Option<(usize, u32)> {
    let b = s.as_bytes();
    let cifre = |mut j: usize, min: usize, max: usize| -> Option<(usize, u32)> {
        let st = j;
        let mut v = 0u32;
        while j < b.len() && b[j].is_ascii_digit() && j - st < max {
            v = v * 10 + (b[j] - b'0') as u32;
            j += 1;
        }
        if j - st >= min && !(j < b.len() && b[j].is_ascii_digit()) {
            Some((j, v))
        } else {
            None
        }
    };
    if i > 0 && b[i - 1].is_ascii_digit() {
        return None;
    }
    let (j, zi) = cifre(i, 1, 2)?;
    if !(1..=31).contains(&zi) || b.get(j) != Some(&b' ') {
        return None;
    }
    let rest = &s[j + 1..];
    let potriveste = |l: &&str| rest.len() > l.len() && rest.get(..l.len()).is_some_and(|x| x.eq_ignore_ascii_case(l))
        && (rest.as_bytes()[l.len()] == b' ' || (larg && rest.as_bytes()[l.len()] == b'.'));
    let luna = match LUNI.iter().find(|l| potriveste(l)) {
        Some(l) => *l,
        None if larg => *LUNI_SCURTE.iter().find(|l| potriveste(l))?,
        None => return None,
    };
    let mut j = j + 1 + luna.len();
    if larg && b.get(j) == Some(&b'.') {
        j += 1;
    }
    if b.get(j) != Some(&b' ') {
        return None;
    }
    let (mut j, an) = cifre(j + 1, 4, 4)?;
    if larg && b.get(j) == Some(&b',') {
        j += 1;
    }
    if b.get(j) != Some(&b' ') {
        return None;
    }
    let (j, _) = cifre(j + 1, 1, 2)?;
    if b.get(j) != Some(&b':') {
        return None;
    }
    let (j, _) = cifre(j + 1, 2, 2)?;
    // zona: „ (EET)”, „ (EEST)”, „ (UTC)” … (2–5 litere mari)
    if s[j..].starts_with(" (") {
        let mut k = j + 2;
        while k < b.len() && b[k].is_ascii_uppercase() && k - (j + 2) < 5 {
            k += 1;
        }
        if k - (j + 2) >= 2 && b.get(k) == Some(&b')') {
            return Some((k + 1, an));
        }
        // zona scrisă de un șablon: „ ({{#ifeq:…}})”
        if s[j + 2..].starts_with("{{") {
            let (mut k, mut ad) = (j + 2, 0i32);
            while k + 1 < b.len() && k - j < 2000 {
                if b[k] == b'{' && b[k + 1] == b'{' {
                    ad += 1;
                    k += 2;
                } else if b[k] == b'}' && b[k + 1] == b'}' {
                    ad -= 1;
                    k += 2;
                    if ad == 0 {
                        break;
                    }
                } else {
                    k += 1;
                }
            }
            if ad == 0 && b.get(k) == Some(&b')') {
                return Some((k + 1, an));
            }
        }
    }
    // forma largă: fără zonă, dacă după oră nu mai urmează text pe rând („… 21 decembrie 2007 20:18”)
    if larg && !s[j..].split('\n').next().unwrap_or("").chars().take(3).any(|c| c.is_alphanumeric()) {
        return Some((j, an));
    }
    None
}

const ZILE: &[&str] = &["luni", "marți", "marţi", "miercuri", "joi", "vineri", "sâmbătă", "duminică", "monday",
    "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"];

/// Începutul datei care începe la `d0`, mutat înaintea zilei săptămânii („joi, ”), dacă e scrisă.
fn cu_ziua(r: &str, d0: usize) -> usize {
    let t = &r[..d0];
    let t2 = t.trim_end();
    let Some(t3) = t2.strip_suffix(',') else { return d0 };
    for z in ZILE {
        if t3.len() >= z.len() && t3.get(t3.len() - z.len()..).is_some_and(|x| mic(x) == *z)
            && !t3[..t3.len() - z.len()].chars().last().is_some_and(|c| c.is_alphanumeric())
        {
            return t3.len() - z.len();
        }
    }
    d0
}

/// Toate datele de semnătură din `s`: (început, sfârșit, anul).
pub fn date_semnatura(s: &str) -> Vec<(usize, usize, u32)> {
    date_semnatura_cu(s, false)
}

/// Ca [`date_semnatura`], cu forma „largă” a datelor (vezi [`data_la_cu`]).
pub fn date_semnatura_cu(s: &str, larg: bool) -> Vec<(usize, usize, u32)> {
    let mut v = Vec::new();
    let mut i = 0;
    while i < s.len() {
        if s.as_bytes()[i].is_ascii_digit() {
            if let Some((j, an)) = data_la_cu(s, i, larg) {
                v.push((i, j, an));
                i = j;
                continue;
            }
        }
        i += 1;
    }
    v
}

/// Legăturile spre utilizatori din `s`: (început `[[`, sfârșit după `]]`, numele utilizatorului).
fn legaturi_utilizator(s: &str) -> Vec<(usize, usize, String)> {
    let mut v = Vec::new();
    let mut i = 0;
    while let Some(p) = s[i..].find("[[") {
        let a = i + p;
        let dupa = &s[a + 2..];
        let Some(inchis) = dupa.find("]]") else { break };
        let corp = &dupa[..inchis];
        let corp_t = corp.trim_start_matches(':');
        let m: String = mic(corp_t).chars().map(|c| if c == '_' { ' ' } else { c }).collect();
        if let Some(pref) = SPRE_UTILIZATOR.iter().find(|x| m.starts_with(*x)) {
            // prefixul are aceleași litere și în textul mic (litere românești cu aceeași lungime în UTF-8)
            let rest = corp_t.get(pref.len()..).unwrap_or("");
            let nume = rest.split(['|', '#', '/']).next().unwrap_or("").trim();
            v.push((a, a + 2 + inchis + 2, normalizeaza_nume(nume)));
        }
        i = a + 2;
    }
    v
}

fn normalizeaza_nume(n: &str) -> String {
    let n: String = n.chars().map(|c| if c == '_' { ' ' } else { c }).collect();
    let mut c = n.trim().chars();
    match c.next() {
        Some(p) => p.to_uppercase().chain(c).collect(),
        None => String::new(),
    }
}

/// Scoate legăturile `[[…]]`, etichetele `<…>`, entitățile `&…;` și apostrofurile: ce rămâne dintr-o semnătură.
fn fara_marcaj(s: &str) -> String {
    let mut o = String::new();
    let mut i = 0;
    let b = s.as_bytes();
    while i < s.len() {
        if s[i..].starts_with("[[") {
            if let Some(j) = s[i..].find("]]") {
                i += j + 2;
                continue;
            }
        }
        if b[i] == b'[' && ["[http://", "[https://", "[//"].iter().any(|x| s[i..].starts_with(x)) {
            if let Some(j) = s[i..].find(']') {
                i += j + 1;
                continue;
            }
        }
        if b[i] == b'<' {
            if let Some(j) = s[i..].find('>') {
                i += j + 1;
                continue;
            }
        }
        if b[i] == b'&' {
            if let Some(j) = s[i..].find(';') {
                if j <= 10 {
                    i += j + 1;
                    continue;
                }
            }
        }
        let c = s[i..].chars().next().unwrap();
        o.push(c);
        i += c.len_utf8();
    }
    o
}

/// Taie din `s` (înainte de `p`) marcajul care stă lipit înaintea unei semnături: `--`, `—`, `//`, `~`, `'''`,
/// `<small>`, `&nbsp;`, `&mdash;`, spațiile.
fn inapoi_peste_marcaj(s: &str, mut p: usize) -> usize {
    loop {
        let t = &s[..p];
        let t2 = t.trim_end();
        if t2.len() != t.len() {
            p = t2.len();
            continue;
        }
        if let Some(c) = t.chars().last() {
            if "-—–~/'‒―·•".contains(c) {
                p -= c.len_utf8();
                continue;
            }
            if c == '>' {
                if let Some(a) = t.rfind('<') {
                    let tag = &t[a + 1..t.len() - 1];
                    if !tag.is_empty() && tag.len() < 400 && !tag.contains('<') && tag.chars().next().is_some_and(|x| x.is_ascii_alphabetic() || x == '/') {
                        p = a;
                        continue;
                    }
                }
            }
            // o imagine mică în semnătură (un steag): `[[Fișier:…]]`
            if t.ends_with("]]") {
                if let Some(a) = t.rfind("[[") {
                    let m = mic(t[a + 2..].trim_start_matches(':'));
                    if wikitext::FARA_TEXT.iter().any(|f| m.starts_with(f) && m[f.len()..].starts_with(':')) {
                        p = a;
                        continue;
                    }
                }
            }
            if c == ';' {
                if let Some(a) = t.rfind('&') {
                    let ent = &t[a + 1..t.len() - 1];
                    if !ent.is_empty() && ent.len() <= 8 && ent.chars().all(|x| x.is_ascii_alphanumeric() || x == '#') {
                        p = a;
                        continue;
                    }
                }
            }
        }
        return p;
    }
}

/// O replică brută: rândurile ei (cu prefixe), adâncimea, numele din semnătură (dacă are), anul.
struct Bruta {
    randuri: Vec<String>,
    adancime: u32,
    nume: Option<String>,
    an: Option<u32>,
    semnata: bool,
}

/// Scoate semnăturile dintr-un rând: (rândul fără ele, numele ultimului semnatar, anul ultimei date, câte semnături).
fn fara_semnaturi(r: &str, larg: bool) -> (String, Option<String>, Option<u32>, u64) {
    let date = date_semnatura_cu(r, larg);
    if date.is_empty() {
        return (String::from(r), None, None, 0);
    }
    let leg = legaturi_utilizator(r);
    let mut out = String::new();
    let mut de_la = 0;
    let (mut nume, mut an) = (None, None);
    for (d0, d1, a) in &date {
        // ziua săptămânii dinaintea datei („joi, 15 ianuarie 2015 …”) face parte din dată
        let d0 = &cu_ziua(r, *d0);
        // cea mai timpurie legătură spre utilizator, după ultima tăietură, de la care până la dată nu mai e text
        let mut start = *d0;
        for (l0, _, n) in leg.iter().filter(|(l0, l1, _)| *l0 >= de_la && *l1 <= *d0) {
            if !fara_marcaj(&r[*l0..*d0]).chars().any(|c| c.is_alphanumeric()) {
                start = *l0;
                nume = Some(n.clone());
                break;
            }
        }
        if start == *d0 {
            // fără legătură: o semnătură doar cu data (un nume scris simplu ar rămâne în text)
            nume = None;
        }
        let mut start = inapoi_peste_marcaj(r, start).max(de_la);
        // semnătura cu numele scris simplu înaintea legăturii: „Nume ([[Discuție utilizator:Nume|discuție]])”
        if let Some(n) = &nume {
            let t = r[de_la..start].trim_end();
            let t = t.strip_suffix('(').unwrap_or(t).trim_end();
            if !n.is_empty() && t.len() >= n.len() && t.get(t.len() - n.len()..).is_some_and(|x| mic(x) == mic(n))
                && !t[..t.len() - n.len()].chars().last().is_some_and(|c| c.is_alphanumeric())
            {
                start = inapoi_peste_marcaj(r, de_la + t.len() - n.len()).max(de_la);
            }
        }
        out.push_str(&r[de_la..start]);
        de_la = *d1;
        an = Some(*a);
    }
    out.push_str(&r[de_la..]);
    (out, nume, an, date.len() as u64)
}

/// Câte `:` sunt la începutul rândului (după ele pot veni `*` / `#`).
fn adancime(r: &str) -> u32 {
    r.bytes().take_while(|&c| c == b':').count() as u32
}

fn e_nesemnat(r: &str) -> bool {
    let m = mic(r);
    m.contains("{{nesemnat") || m.contains("{{unsigned") || m.contains("{{semnătură lipsă")
}

/// „Discuție mutată de la …”, „Mutat de la …”, „Discuție copiată de la …”: nota celui care a mutat discuția.
fn e_nota_mutare(r: &str) -> bool {
    let t = wikitext::desface(r.trim_start_matches([':', '*', '#']));
    let m = mic(t.trim());
    ["discuție mutată", "discuţie mutată", "mutat de la", "mutată de la", "discuție copiată", "discuţie copiată",
     "discuție preluată", "copiat de la"].iter().any(|x| m.starts_with(x))
        && m.chars().count() < 200
}

/// Rândurile de până acum lasă deschis un bloc: un șablon `{{` neînchis sau `<source>` / `<syntaxhighlight>` /
/// `<pre>` / `<blockquote>` / `<poem>` neînchis.
fn bloc_deschis(randuri: &[String]) -> bool {
    let mut ad = 0i64;
    let mut eticheta = 0i64;
    for r in randuri {
        ad += r.matches("{{").count() as i64 - r.matches("}}").count() as i64;
        let m = mic(r);
        for e in ["source", "syntaxhighlight", "pre", "blockquote", "poem"] {
            eticheta += m.matches(&format!("<{}", e)).count() as i64 - m.matches(&format!("</{}", e)).count() as i64;
        }
    }
    ad > 0 || eticheta > 0
}

/// Șabloanele de mențiune (`{{ping|X}}`, `{{ut|X}}`, `{{re|X}}`, `{{u|X}}`, `{{reply to|X}}` …): în locul lor,
/// [`LOC_NUME`].
fn mentiuni(r: &str, loc: &str) -> String {
    const SAB: &[&str] = &["ping", "ut", "u", "re", "reply to", "replyto", "reply", "răspuns", "user", "utilizator",
        "mention", "noping"];
    let mut o = String::new();
    let mut i = 0;
    while let Some(p) = r[i..].find("{{") {
        let a = i + p;
        o.push_str(&r[i..a]);
        let Some(q) = r[a..].find("}}") else {
            i = a;
            break;
        };
        let corp = &r[a + 2..a + q];
        let nume = mic(corp.split('|').next().unwrap_or("").trim());
        if corp.contains('|') && !corp.contains("{{") && SAB.contains(&nume.as_str()) {
            o.push_str(loc);
        } else {
            o.push_str(&r[a..a + q + 2]);
        }
        i = a + q + 2;
    }
    o.push_str(&r[i..]);
    o
}

/// Nivelul unui rând de titlu `== X ==` (1–6) și textul lui, sau `None`.
fn titlu_rand(r: &str) -> Option<(usize, &str)> {
    let t = r.trim_end();
    let n = t.bytes().take_while(|&c| c == b'=').count();
    let m = t.bytes().rev().take_while(|&c| c == b'=').count();
    if n == 0 || m == 0 || t.len() <= n + m || n > 6 {
        return None;
    }
    let k = n.min(m);
    Some((k, t[k..t.len() - k].trim()))
}

/// Textul unei replici: fără legăturile spre utilizatori (mențiuni), fără prefixele `:*#`, desfăcut din wikitext.
fn curata(randuri: &[String], nume: &[String], inlocuite: &mut u64) -> String {
    curata_cu(randuri, nume, inlocuite, None)
}

/// Ca [`curata`]; cu `anonim`, numele devin semnele lui [`crate::anonim`] și fraza e pusă la loc fără ele.
fn curata_cu(randuri: &[String], nume: &[String], inlocuite: &mut u64, anonim: Option<&mut crate::anonim::Contori>) -> String {
    let (loc, loc_at) = if anonim.is_some() {
        (String::from(crate::anonim::MARCA), String::from(crate::anonim::MARCA_ADRESARE))
    } else {
        (String::from(LOC_NUME), String::from(LOC_NUME))
    };
    let mut t = String::new();
    for r in randuri {
        let r = r.trim_start_matches([':', '*', '#', ';']);
        let r = r.strip_prefix(' ').unwrap_or(r);
        // mențiunile și orice altă legătură spre un utilizator (`@[[Utilizator:X|X]]`) devin [`LOC_NUME`]
        let mut fara = String::new();
        let mut de_la = 0;
        for (a, b, _) in legaturi_utilizator(r) {
            let at = r[..a].ends_with('@');
            let a2 = if at { a - 1 } else { a };
            if a2 >= de_la {
                fara.push_str(&r[de_la..a2]);
                fara.push_str(if at { &loc_at } else { &loc });
                de_la = b;
            }
        }
        fara.push_str(&r[de_la..]);
        t.push_str(&mentiuni(&fara, &loc_at));
        t.push('\n');
    }
    let d = wikitext::desface(&t);
    // rândurile goale din interior rămân câte unul; spațiile de la capete dispar
    let mut o = String::new();
    for r in d.split('\n') {
        let r = r.trim();
        if r.is_empty() {
            if !o.is_empty() && !o.ends_with("\n\n") {
                o.push('\n');
            }
            continue;
        }
        if !o.is_empty() && !o.ends_with('\n') {
            o.push('\n');
        }
        o.push_str(r);
    }
    let o = fara_formula_cu_nume(o.trim_end());
    match anonim {
        None => inlocuieste_nume(&o, nume, inlocuite),
        Some(k) => {
            let o = inlocuieste_nume_cu(&o, nume, inlocuite, &loc, &loc_at);
            let (x, c) = crate::anonim::anonimizeaza(&o);
            k.aduna(&c);
            x
        }
    }
}

const FORMULE: &[&str] = &["Cu stimă", "Cu respect", "Cu considerație", "Cu drag", "Toate cele bune", "Toate bune"];

/// „… Cu stimă, Ion Popescu” la sfârșitul replicii: numele de după formulă (1–4 cuvinte cu literă mare) dispare.
pub fn fara_formula_cu_nume(t: &str) -> String {
    for f in FORMULE {
        if let Some(p) = t.rfind(f) {
            let dupa = &t[p + f.len()..];
            let rest = dupa.trim_start_matches([',', '.', '!', ' ', '\u{a0}']);
            let cuv: Vec<&str> = rest.split_whitespace().collect();
            if rest.len() < dupa.len() && (1..=4).contains(&cuv.len())
                && cuv.iter().all(|w| w.chars().next().is_some_and(|c| c.is_uppercase()) && w.chars().all(|c| c.is_alphabetic() || "-.".contains(c)))
            {
                let mut o = String::from(&t[..p + f.len()]);
                o.push('.');
                return o;
            }
        }
    }
    String::from(t)
}

/// Semnul pus în locul unui nume de utilizator scris simplu în text.
pub const LOC_NUME: &str = "[utilizator]";

/// Fiecare apariție ca cuvânt întreg a unui nume din `nume` (cel mai lung întâi), cu `@` dinainte, devine [`LOC_NUME`].
pub fn inlocuieste_nume(t: &str, nume: &[String], inlocuite: &mut u64) -> String {
    inlocuieste_nume_cu(t, nume, inlocuite, LOC_NUME, LOC_NUME)
}

/// Ca [`inlocuieste_nume`], cu semnul ales: `loc` pentru un nume, `loc_at` pentru `@Nume`.
pub fn inlocuieste_nume_cu(t: &str, nume: &[String], inlocuite: &mut u64, loc: &str, loc_at: &str) -> String {
    let mut o = String::with_capacity(t.len());
    let mut i = 0;
    let inainte_ok = |o: &str| !o.chars().last().is_some_and(|c| c.is_alphanumeric() || c == '_');
    'sus: while i < t.len() {
        if inainte_ok(&o) || o.ends_with('@') {
            for n in nume {
                if t[i..].starts_with(n.as_str())
                    && !t[i + n.len()..].chars().next().is_some_and(|c| c.is_alphanumeric() || c == '_')
                {
                    let at = o.ends_with('@');
                    if at {
                        o.pop();
                    }
                    if inainte_ok(&o) {
                        o.push_str(if at { loc_at } else { loc });
                        *inlocuite += 1;
                        i += n.len();
                        continue 'sus;
                    }
                }
            }
        }
        let c = t[i..].chars().next().unwrap();
        o.push(c);
        i += c.len_utf8();
    }
    o
}

/// Firele unei pagini (wikitext-ul ei întreg), cu numărătorile (regulile din DISCUTII.md, numele → [`LOC_NUME`]).
pub fn fire(wikitext_pagina: &str) -> (Vec<Fir>, Numaratori) {
    fire_cu(wikitext_pagina, &Optiuni::default())
}

/// „← Acest comentariu nesemnat a fost adăugat de [[Utilizator:X|X]] (…)”: șablonul „nesemnat” scris ca text. Întoarce
/// rândul fără notă și numele din ea (dacă are o legătură spre un utilizator).
fn nota_nesemnat(r: &str) -> Option<(String, Option<String>)> {
    let m = mic(r);
    // „Acest comentariu [[Ajutor:Semnătura personală|nesemnat]] a fost adăugat de …” (cu legătura în mijloc)
    let p = m.match_indices("acest comentariu").map(|(p, _)| p).find(|&p| {
        let lim = m[p..].char_indices().nth(120).map(|(k, _)| p + k).unwrap_or(m.len());
        m[p..lim].contains("a fost adăugat") || m[p..lim].contains("a fost adaugat")
    }).or_else(|| m.find("preceding unsigned comment added by"))?;
    // pozițiile din textul mic și din cel original sunt aceleași dacă literele mari și mici au aceeași lungime
    if m.len() != r.len() {
        return None;
    }
    let cine = legaturi_utilizator(&r[p..]).into_iter().next().map(|(_, _, n)| n);
    let mut a = inapoi_peste_marcaj(r, p);
    loop {
        let t = r[..a].trim_end();
        if let Some(x) = t.strip_suffix('←') {
            a = inapoi_peste_marcaj(r, x.len());
        } else {
            break;
        }
    }
    Some((String::from(&r[..a]), cine))
}

/// Numele de căutat și fără diacritice („Gikü” → „Giku”), dacă de așa ceva e nevoie.
pub fn fara_diacritice(n: &str) -> String {
    n.chars()
        .map(|c| match c {
            'ă' | 'â' | 'á' | 'à' | 'ä' => 'a',
            'Ă' | 'Â' | 'Á' | 'À' | 'Ä' => 'A',
            'î' | 'í' | 'ì' | 'ï' => 'i',
            'Î' | 'Í' | 'Ì' | 'Ï' => 'I',
            'ș' | 'ş' | 'š' => 's',
            'Ș' | 'Ş' | 'Š' => 'S',
            'ț' | 'ţ' => 't',
            'Ț' | 'Ţ' => 'T',
            'ü' | 'ú' | 'ù' | 'û' => 'u',
            'Ü' | 'Ú' | 'Ù' | 'Û' => 'U',
            'ö' | 'ó' | 'ò' | 'ô' | 'ő' => 'o',
            'Ö' | 'Ó' | 'Ò' | 'Ô' | 'Ő' => 'O',
            'é' | 'è' | 'ê' | 'ë' => 'e',
            'É' | 'È' | 'Ê' | 'Ë' => 'E',
            x => x,
        })
        .collect()
}

/// Cuvintele unui text (bucăți despărțite de spații albe care au măcar o literă sau o cifră).
pub fn cuvinte(t: &str) -> usize {
    t.split_whitespace().filter(|w| w.chars().any(|c| c.is_alphanumeric())).count()
}

/// Ce fel de date personale are un text (RETETA.md §3, regula 4): `email`, `telefon`, `adresa`, sau `None`.
pub fn date_personale(t: &str) -> Option<&'static str> {
    let b = t.as_bytes();
    // e-mail: ceva@ceva.ceva
    for (i, _) in t.match_indices('@') {
        let loc = b[..i].iter().rev().take_while(|c| c.is_ascii_alphanumeric() || b"._%+-".contains(c)).count();
        let dom = &t[i + 1..];
        let d: &str = &dom[..dom.bytes().take_while(|c| c.is_ascii_alphanumeric() || *c == b'.' || *c == b'-').count()];
        let d = d.trim_end_matches(['.', '-']);
        if loc > 0 && d.contains('.') && d.rsplit('.').next().is_some_and(|x| x.len() >= 2 && x.bytes().all(|c| c.is_ascii_alphabetic()))
            && d.split('.').all(|x| !x.is_empty())
        {
            return Some("email");
        }
    }
    // telefon: 9+ cifre cu spații, puncte sau cratime (câte unul) între ele; sau „+40” / „07” urmat de cifre
    let mut i = 0;
    while i < b.len() {
        if b[i].is_ascii_digit() && (i == 0 || !b[i - 1].is_ascii_alphanumeric()) {
            let mut j = i;
            let mut cifre = 0;
            while j < b.len() {
                if b[j].is_ascii_digit() {
                    cifre += 1;
                    j += 1;
                } else if b"- .".contains(&b[j]) && j + 1 < b.len() && b[j + 1].is_ascii_digit() && b[j - 1].is_ascii_digit() {
                    j += 1;
                } else {
                    break;
                }
            }
            let sir = &t[i..j];
            let plus = i > 0 && b[i - 1] == b'+' && sir.starts_with("40") && cifre >= 9;
            let zero7 = sir.starts_with("07") && cifre >= 10;
            if cifre >= 9 || plus || zero7 {
                return Some("telefon");
            }
            i = j.max(i + 1);
        } else {
            i += 1;
        }
    }
    // adresa: „str.” / „strada” / „bd.” / „bulevardul”, apoi în cel mult 40 de caractere „nr.” și o cifră
    let m = mic(t);
    for cuv in ["str.", "strada", "bd.", "bulevardul"] {
        for (p, _) in m.match_indices(cuv) {
            if p > 0 && m[..p].chars().last().is_some_and(|c| c.is_alphanumeric()) {
                continue;
            }
            let dupa = &m[p + cuv.len()..];
            let lim: usize = dupa.char_indices().nth(40).map(|(k, _)| k).unwrap_or(dupa.len());
            if let Some(q) = dupa[..lim].find("nr.") {
                let rest = dupa[q + 3..].trim_start();
                if rest.starts_with(|c: char| c.is_ascii_digit()) {
                    return Some("adresa");
                }
            }
        }
    }
    None
}

/// O replică brută e doar un șablon (avertisment, „propus pentru ștergere”, mesaj automat): în afara șabloanelor nu are
/// nicio literă; sau scrie „mesaj automat”.
fn doar_sablon(randuri: &[String]) -> bool {
    let t: String = randuri.join("\n");
    if mic(&t).contains("mesaj automat") {
        return true;
    }
    if !t.contains("{{") {
        return false;
    }
    let mut ad = 0i32;
    let mut afara = String::new();
    let b = t.as_bytes();
    let mut i = 0;
    while i < b.len() {
        if t[i..].starts_with("{{") {
            ad += 1;
            i += 2;
            continue;
        }
        if t[i..].starts_with("}}") && ad > 0 {
            ad -= 1;
            i += 2;
            continue;
        }
        let c = t[i..].chars().next().unwrap();
        if ad == 0 {
            afara.push(c);
        }
        i += c.len_utf8();
    }
    !afara.chars().any(|c| c.is_alphanumeric())
}

/// Numele unui robot al Wikipediei: se termină în `bot` / `Bot`.
pub fn e_robot(nume: &str) -> bool {
    nume.ends_with("bot") || nume.ends_with("Bot") || nume.ends_with("BOT")
}

/// Firele unei pagini, cu opțiunile alese.
pub fn fire_cu(wikitext_pagina: &str, opt: &Optiuni) -> (Vec<Fir>, Numaratori) {
    let text = wikitext::fara_comentarii(wikitext_pagina);
    let mut num = Numaratori::default();
    // numele tuturor utilizatorilor spre care duce o legătură în pagină (cele de cel puțin 3 litere), cel mai lung întâi
    let mut nume: Vec<String> = legaturi_utilizator(&text).into_iter().map(|(_, _, n)| n)
        .filter(|n| n.chars().count() >= 3 && n.chars().any(|c| c.is_alphabetic())).collect();
    nume.sort_by(|a, b| b.len().cmp(&a.len()).then(a.cmp(b)));
    nume.dedup();
    // secțiunile de nivel 2: (titlu, rânduri)
    let mut sectiuni: Vec<(String, Vec<&str>)> = Vec::new();
    for r in text.split('\n') {
        let r = r.strip_suffix('\r').unwrap_or(r);
        match titlu_rand(r) {
            Some((1 | 2, t)) => sectiuni.push((String::from(t), Vec::new())),
            Some(_) => {
                if let Some(s) = sectiuni.last_mut() {
                    s.1.push(""); // un titlu mai mic închide replica, dar nu începe alt fir
                }
            }
            None => {
                if let Some(s) = sectiuni.last_mut() {
                    s.1.push(r);
                }
            }
        }
    }
    let mut out = Vec::new();
    for (titlu, randuri) in sectiuni {
        num.sectiuni += 1;
        let nr_sectiune = num.sectiuni as usize;
        let mut brute: Vec<Bruta> = Vec::new();
        let mut cur: Option<Bruta> = None;
        for r in randuri {
            if r.trim().is_empty() {
                continue;
            }
            if e_nota_mutare(r) {
                continue;
            }
            let ad = adancime(r);
            let (fara, mut nume, an, mut ns) = fara_semnaturi(r, opt.anonim);
            // nota „Acest comentariu nesemnat a fost adăugat de …” (șablonul „nesemnat” scris ca text): e o semnătură
            let fara = if opt.anonim {
                match nota_nesemnat(&fara) {
                    Some((taiat, cine)) => {
                        ns += 1;
                        if cine.is_some() {
                            nume = cine;
                        }
                        taiat
                    }
                    None => fara,
                }
            } else {
                fara
            };
            num.semnaturi += ns;
            let lista = r.starts_with(['*', '#']);
            let schimba = match &cur {
                // în interiorul unui bloc deschis (cod, citat pe mai multe rânduri) sau la o listă fără `:` după un
                // început nesemnat, rândul ține de aceeași replică, oricare ar fi adâncimea
                Some(c) => {
                    c.adancime != ad && !bloc_deschis(&c.randuri) && !(lista && ad == 0)
                        && !(ad == 0 && bloc_deschis(&[String::from(r)]))
                }
                None => true,
            };
            if schimba {
                if let Some(c) = cur.take() {
                    brute.push(c);
                }
                cur = Some(Bruta { randuri: Vec::new(), adancime: ad, nume: None, an: None, semnata: false });
            }
            let c = cur.as_mut().unwrap();
            c.randuri.push(fara);
            if ns > 0 || e_nesemnat(r) {
                c.nume = nume;
                c.an = an;
                c.semnata = true;
                brute.push(cur.take().unwrap());
            }
        }
        if let Some(c) = cur.take() {
            brute.push(c);
        }
        // o bucată nesemnată care vine după o replică semnată de aceeași adâncime e o completare a aceluiași om
        // („PS: …”, „EDIT: …” scrise sub semnătură): se lipește de replica dinainte
        let mut lipite: Vec<Bruta> = Vec::new();
        for b in brute {
            match lipite.last_mut() {
                Some(p) if !b.semnata && p.semnata && p.adancime == b.adancime => p.randuri.extend(b.randuri),
                _ => lipite.push(b),
            }
        }
        let mut brute = lipite;
        if opt.articole {
            // (4) datele personale: tot firul afară (în textul fără semnături și fără legăturile spre utilizatori)
            let mut tot = String::from(titlu.as_str());
            for b in &brute {
                for r in &b.randuri {
                    let mut x = String::new();
                    let mut de_la = 0;
                    for (a, z, _) in legaturi_utilizator(r) {
                        x.push_str(&r[de_la..a]);
                        x.push(' ');
                        de_la = z;
                    }
                    x.push_str(&r[de_la..]);
                    tot.push('\n');
                    tot.push_str(&x);
                }
            }
            match date_personale(&tot) {
                Some("email") => { num.fire_email += 1; continue; }
                Some("telefon") => { num.fire_telefon += 1; continue; }
                Some(_) => { num.fire_adresa += 1; continue; }
                None => {}
            }
            // (5) roboții și replicile care sunt doar un șablon
            brute.retain(|b| {
                if b.nume.as_deref().is_some_and(e_robot) {
                    num.replici_robot += 1;
                    false
                } else if doar_sablon(&b.randuri) {
                    num.replici_sablon += 1;
                    false
                } else {
                    true
                }
            });
        }
        // numele de căutat în acest fir: ale paginii + bucățile numelor celor care au semnat în fir
        let mut nume_fir = nume.clone();
        if opt.anonim {
            for n in &opt.nume_globale {
                if !nume_fir.contains(n) {
                    nume_fir.push(n.clone());
                }
            }
            for n in &nume {
                let f = fara_diacritice(n);
                if f != *n && f.chars().count() >= 4 && !nume_fir.contains(&f) {
                    nume_fir.push(f);
                }
            }
            for b in &brute {
                if let Some(n) = &b.nume {
                    for p in crate::anonim::parti_nume(n) {
                        if !nume_fir.contains(&p) {
                            nume_fir.push(p);
                        }
                    }
                }
            }
            nume_fir.sort_by(|a, b| b.len().cmp(&a.len()).then(a.cmp(b)));
            nume_fir.dedup();
        }
        let parti: Vec<String> = nume_fir.iter().filter(|x| !nume.contains(x) && !opt.nume_globale.contains(x)).cloned().collect();
        let mut replici: Vec<(String, Bruta)> = Vec::new();
        for b in brute {
            if !parti.is_empty() {
                // câte bucăți de nume sunt în textul brut al replicii (fără legăturile spre utilizatori)
                for r in &b.randuri {
                    let mut x = String::new();
                    let mut de_la = 0;
                    for (a, z, _) in legaturi_utilizator(r) {
                        x.push_str(&r[de_la..a]);
                        x.push(' ');
                        de_la = z;
                    }
                    x.push_str(&r[de_la..]);
                    let _ = inlocuieste_nume_cu(&x, &parti, &mut num.parti_nume, "", "");
                }
            }
            let t = if opt.anonim {
                curata_cu(&b.randuri, &nume_fir, &mut num.nume_inlocuite, Some(&mut num.anonim))
            } else {
                curata(&b.randuri, &nume, &mut num.nume_inlocuite)
            };
            if t.is_empty() {
                num.replici_goale += 1;
                continue;
            }
            if opt.articole && cuvinte(&t) < 3 {
                num.replici_scurte += 1;
                continue;
            }
            replici.push((t, b));
        }
        if replici.is_empty() {
            num.fara_intrebare += 1;
            continue;
        }
        if opt.articole {
            // (6) cel puțin doi vorbitori diferiți (după semnături) și un răspuns de peste 20 de cuvinte al altcuiva
            let mut vorbitori: Vec<&String> = replici.iter().filter_map(|(_, b)| b.nume.as_ref()).collect();
            vorbitori.sort();
            vorbitori.dedup();
            if vorbitori.len() < 2 {
                num.fire_un_vorbitor += 1;
                continue;
            }
            let cine = replici[0].1.nume.clone();
            if !replici[1..].iter().any(|(t, b)| !(cine.is_some() && b.nume == cine) && cuvinte(t) > 20) {
                num.fire_fara_raspuns_lung += 1;
                continue;
            }
        }
        let an_primul = replici.iter().find_map(|(_, b)| b.an);
        let (intrebare, prima) = replici.remove(0);
        if replici.is_empty() {
            num.fara_raspuns += 1;
            continue;
        }
        let an = if opt.articole { an_primul } else { prima.an.or_else(|| replici.iter().find_map(|(_, b)| b.an)) };
        let cine = prima.nume.clone();
        let raspunsuri: Vec<Replica> = replici
            .into_iter()
            .map(|(text, b)| Replica {
                de_la_intrebator: cine.is_some() && b.nume == cine,
                adancime: b.adancime,
                semnata: b.semnata,
                text,
            })
            .collect();
        let titlu = if opt.anonim {
            curata_cu(&[titlu], &nume_fir, &mut num.nume_inlocuite, Some(&mut num.anonim))
        } else {
            curata(&[titlu], &nume, &mut num.nume_inlocuite)
        };
        let mut semne = Vec::new();
        if opt.anonim
            && (titlu.contains(crate::anonim::SEMN_NUME) || intrebare.contains(crate::anonim::SEMN_NUME)
                || raspunsuri.iter().any(|r| r.text.contains(crate::anonim::SEMN_NUME)))
        {
            semne.push(String::from("NUME"));
            num.fire_cu_nume += 1;
        }
        out.push(Fir { nr: nr_sectiune, titlu, an, intrebare, raspunsuri, semne });
    }
    (out, num)
}

/// Un rând din `fire.jsonl` (`json.dumps(…, ensure_ascii=False)` + `\n`): `id`, `pagina`, `titlu`, `an`,
/// `intrebare`, `raspunsuri` (fiecare `text`, `adancime`, `de_la_intrebator`).
pub fn rand_fir(id_pagina: &str, pagina: &str, f: &Fir) -> String {
    use crate::json::Json;
    let r: Vec<Json> = f
        .raspunsuri
        .iter()
        .map(|x| {
            Json::obiect(alloc::vec![
                ("text", Json::text(&x.text)),
                ("adancime", Json::Int(x.adancime as i64)),
                ("de_la_intrebator", Json::Bool(x.de_la_intrebator)),
            ])
        })
        .collect();
    let v = Json::obiect(alloc::vec![
        ("id", Json::Text(format!("{}#{}", id_pagina, f.nr))),
        ("pagina", Json::text(pagina)),
        ("titlu", Json::text(&f.titlu)),
        ("an", f.an.map(|a| Json::Int(a as i64)).unwrap_or(Json::Nul)),
        ("intrebare", Json::text(&f.intrebare)),
        ("raspunsuri", Json::Lista(r)),
    ]);
    let v = match v {
        Json::Obiect(mut o) if !f.semne.is_empty() => {
            o.push((String::from("semne"), Json::Lista(f.semne.iter().map(|x| Json::text(x)).collect())));
            Json::Obiect(o)
        }
        v => v,
    };
    let mut s = pyjson::scrie_pe_rand(&v);
    s.push('\n');
    s
}

/// Primul răspuns care nu e al celui care a întrebat (sau `None`).
pub fn primul_raspuns(f: &Fir) -> Option<&Replica> {
    f.raspunsuri.iter().find(|r| !r.de_la_intrebator)
}

/// `module.model_conversatie.intrebarea(text)`: „Întrebare: …⏎Răspuns:”.
pub fn intrebarea(text: &str) -> String {
    format!("Întrebare: {}\nRăspuns:", text.trim())
}

/// Un rând din `perechi.jsonl`, în forma pe care o citește veriga de conversație a lui Kronos
/// (`unelte/s217_conversatie_pas.py`: `prompt`, `raspuns`, `intrebare`, `fel`, `id`; textul antrenat =
/// `prompt + " " + raspuns.strip() + "\n<|endoftext|>\n"`), cu cheile perechilor C2 / C3 (`fel, tip, prompt,
/// intrebare, raspuns, cheie, subiect, id`).
pub fn rand_pereche(tip: &str, f: &Fir, r: &Replica, id: &str) -> String {
    use crate::json::Json;
    let v = Json::obiect(alloc::vec![
        ("fel", Json::text("discutie")),
        ("tip", Json::text(tip)),
        ("prompt", Json::Text(intrebarea(&f.intrebare))),
        ("intrebare", Json::text(&f.intrebare)),
        ("raspuns", Json::text(&r.text)),
        ("cheie", Json::Lista(Vec::new())),
        ("subiect", Json::text(&f.titlu)),
        ("id", Json::text(id)),
    ]);
    let mut s = pyjson::scrie_pe_rand(&v);
    s.push('\n');
    s
}
