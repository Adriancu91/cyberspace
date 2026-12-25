//! Desfacerea „plină” a wikitext-ului (runda a șaptesprezecea, `../TABELE-SABLOANE.md`): aceiași pași ca
//! [`crate::wikitext::desface`] (forma W2, neschimbată), dar pasul 4 nu mai aruncă totul:
//! - **tabelele** `{| … |}` simple devin rânduri de text, câte un rând de tabel pe rând, celulele despărțite de ` | `
//!   (titlul tabelului pe primul rând; `rowspan` umplut pe rândurile de dedesubt); un tabel cu alt tabel înăuntru nu se
//!   desface (se numără, iar articolul care rămâne fără text primește semnul `SCHELET`);
//! - **șabloanele dese de valori** (numere, unități, date, limbi, secole, traduceri lipsă …) sunt desfăcute în textul lor,
//!   după regulile scrise de noi în [`regula`]; cele care nu au text de afișat (note, steaguri, „necesită citare” …) dispar
//!   fără urmă;
//! - un șablon necunoscut pus **în mijlocul unui rând de text** nu mai lasă fraza ciuntită în tăcere: în locul lui rămâne
//!   [`GOL`] (`[…]`), iar [`Desfacut::goluri`] îl numără. Șabloanele pe rândul lor (casete, navigări) dispar ca înainte.
//!
//! Fără `std`, fără dependențe. Nu e copia niciunei unelte: regulile sunt citite din paginile publice ale șabloanelor
//! (arhiva Wikipediei, spațiul „Format:”) și scrise de noi, doar pentru ce se poate desface sigur.

use alloc::string::String;
use alloc::vec::Vec;

use crate::wikitext;

/// Ce scriu programele la `desfacere` când folosesc desfacerea plină.
pub const DESFACERE_PLIN: &str = "pachet_kronos::plin v4 (TABELE-SABLOANE.md, peste wikitext v1; formule: gol)";

/// Ce scriu programele la `desfacere` pentru felul de formule ales (`--formule gol|latex`, nota centrului 25 dec 03:41).
pub fn desfacere_plin(f: Formule) -> &'static str {
    match f {
        Formule::Gol => DESFACERE_PLIN,
        Formule::Latex => "pachet_kronos::plin v4 (TABELE-SABLOANE.md, peste wikitext v1; formule: latex)",
    }
}

/// Ce se face cu formulele `<math>` (și `<chem>` / `<ce>`), care în desfacerea de azi dispar fără urmă (`../FORMULE.md`).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum Formule {
    /// (a), implicit: în locul formulei rămâne [`GOL`], numărat ca orice gol (numele golului: `<math>` / `<chem>`).
    #[default]
    Gol,
    /// (b): sursa LaTeX rămâne în text, între `\(` … `\)` (în rând) sau `\[` … `\]` (formulă pe rândul ei sau
    /// `display="block"`); `<chem>X</chem>` / `<ce>X</ce>` → `\(\ce{X}\)`. Spațiile din formulă: câte unul.
    Latex,
}

impl Formule {
    /// `gol` / `latex` (opțiunea `--formule` a programelor).
    pub fn din(s: &str) -> Option<Formule> {
        match s {
            "gol" => Some(Formule::Gol),
            "latex" => Some(Formule::Latex),
            _ => None,
        }
    }
}

/// Ce scriu programele la `desfacere` pentru felul de formule și de cod ales (`--cod pastrat`, nota centrului 25 dec
/// 13:03, cererea bibliotecii). Fără cod păstrat: exact [`desfacere_plin`] (ieșirea e la octet cea de azi).
pub fn desfacere_plin_opt(o: Optiuni) -> &'static str {
    match (o.formule, o.cod) {
        (f, false) => desfacere_plin(f),
        (Formule::Gol, true) => "pachet_kronos::plin v4 (TABELE-SABLOANE.md, peste wikitext v1; formule: gol; cod: pastrat)",
        (Formule::Latex, true) => "pachet_kronos::plin v4 (TABELE-SABLOANE.md, peste wikitext v1; formule: latex; cod: pastrat)",
    }
}

/// Opțiunile desfacerii pline.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Optiuni {
    pub formule: Formule,
    /// `--cod pastrat` (`../COD.md`): `<syntaxhighlight>` / `<source>` / `<pre>` și parametrul `code=` al șabloanelor
    /// rămân în text, literă cu literă, între ``` (bloc) sau ` (în rând); `<code>` primește ` … `. Implicit: nu (ca azi).
    pub cod: bool,
}

/// Semnul pus în locul unui șablon necunoscut din mijlocul unui rând de text.
pub const GOL: &str = "[…]";

/// Despărțitorul celulelor unui rând de tabel.
pub const CELULE: &str = " | ";

/// Cât de adânc desfacem șabloane în șabloane (pază împotriva buclelor).
const ADANC: usize = 12;

/// Rezultatul desfacerii pline a unui articol.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Desfacut {
    pub text: String,
    /// câte [`GOL`] au rămas în text
    pub goluri: usize,
    /// câte dintre ele sunt în rândurile venite din tabele (textul de dinainte nu avea tabelele deloc)
    pub goluri_tabel: usize,
    /// numele șabloanelor din goluri, în ordine
    pub nume_goluri: Vec<String>,
    /// pentru fiecare nume din [`Desfacut::nume_goluri`]: golul e într-o celulă de tabel (runda 18, pricinile)
    pub goluri_in_tabel: Vec<bool>,
    /// tabele desfăcute în rânduri / tabele lăsate deoparte (cu alt tabel înăuntru)
    pub tabele: usize,
    pub tabele_complexe: usize,
    /// rânduri de text venite din tabele
    pub randuri_tabel: usize,
    /// șabloane desfăcute în text după [`regula`]
    pub sabloane_desfacute: usize,
    /// articol care rămâne doar cu introducerea și categoriile (un tabel nedesfăcut, sub 300 de litere de text)
    pub schelet: bool,
    /// formulele rămase în text (ca [`GOL`] sau ca LaTeX): `<math>`, `<chem>` / `<ce>`, și câte dintre ele pe rândul lor
    pub formule_math: usize,
    pub formule_chem: usize,
    pub formule_bloc: usize,
    /// bucățile de cod rămase în text (doar cu `--cod pastrat`): blocuri ``` și bucăți în rând ` (din `<source>`,
    /// `<syntaxhighlight>`, `<pre>`, `code=`, `<code>`); câte au venit din parametrul `code=` al unui șablon
    pub cod_bloc: usize,
    pub cod_rand: usize,
    pub cod_sabloane: usize,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Fel {
    Sablon,
    Tabel,
}

/// O bucată de pe nivelul de sus: șablon `{{…}}` (sau parametru `{{{…}}}`) ori tabel `{|…|}`, de la `a` la `z`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Bucata {
    pub a: usize,
    pub z: usize,
    pub fel: Fel,
}

fn la_inceput_de_rand(b: &[u8], i: usize) -> bool {
    let mut k = i;
    while k > 0 {
        match b[k - 1] {
            b'\n' => return true,
            b' ' | b'\t' | b':' => k -= 1,
            _ => return false,
        }
    }
    true
}

/// Capătul bucății care începe la `i` (aceeași stivă ca pasul 4 din `wikitext`).
fn capat(b: &[u8], i: usize) -> Option<usize> {
    let mut stiva: Vec<u8> = Vec::new();
    let mut k = i;
    while k < b.len() {
        if b[k..].starts_with(b"{{{") && !b[k..].starts_with(b"{{{{") {
            stiva.push(b'P');
            k += 3;
        } else if b[k..].starts_with(b"}}}") && stiva.last() == Some(&b'P') {
            stiva.pop();
            k += 3;
        } else if b[k] == b'{' && k + 1 < b.len() && b[k + 1] == b'{' {
            stiva.push(b'T');
            k += 2;
        } else if b[k] == b'{' && k + 1 < b.len() && b[k + 1] == b'|' && la_inceput_de_rand(b, k) {
            stiva.push(b'B');
            k += 2;
        } else if b[k] == b'}' && k + 1 < b.len() && b[k + 1] == b'}' && stiva.last() == Some(&b'T') {
            stiva.pop();
            k += 2;
        } else if b[k] == b'|' && k + 1 < b.len() && b[k + 1] == b'}' && stiva.last() == Some(&b'B')
            && la_inceput_de_rand(b, k)
        {
            stiva.pop();
            k += 2;
        } else {
            k += 1;
        }
        if stiva.is_empty() {
            return Some(k);
        }
    }
    None
}

/// Bucățile de pe nivelul de sus, în ordine (exact cele pe care pasul 4 din `wikitext` le scoate).
pub fn bucati(s: &str) -> Vec<Bucata> {
    let b = s.as_bytes();
    let mut v = Vec::new();
    let mut i = 0;
    while i < b.len() {
        let sablon = b[i] == b'{' && i + 1 < b.len() && b[i + 1] == b'{';
        let tabel = b[i] == b'{' && i + 1 < b.len() && b[i + 1] == b'|' && la_inceput_de_rand(b, i);
        if !sablon && !tabel {
            i += 1;
            continue;
        }
        match capat(b, i) {
            Some(z) => {
                v.push(Bucata { a: i, z, fel: if tabel { Fel::Tabel } else { Fel::Sablon } });
                i = z;
            }
            None => i += 2,
        }
    }
    v
}

/// Funcțiile și cuvintele magice ale analizorului: numele lor e partea dinaintea lui `:` (cu tot cu `:`).
const FUNCTII: &[&str] = &[
    "formatnum", "lc", "uc", "lcfirst", "ucfirst", "padleft", "padright", "urlencode", "anchorencode", "fullurl",
    "localurl", "ns", "plural", "grammar", "gender", "int", "msg", "subst", "safesubst", "msgnw", "raw", "tag",
    "displaytitle", "defaultsort", "sortare implicită", "titlu afișat", "nr", "numberofarticles",
];

/// Numele unui șablon din interiorul lui `{{…}}`: până la primul `|` (sau `:` pentru funcțiile analizorului), fără
/// prefixul `Format:` / `Template:`, cu `_` → spațiu, spațiile strânse, prima literă mare.
pub fn nume(inner: &str) -> String {
    let cap = inner.find('|').unwrap_or(inner.len());
    let mut n = inner[..cap].trim();
    if let Some(p) = n.find(':') {
        let pre = n[..p].trim();
        let mic: String = pre.chars().flat_map(|c| c.to_lowercase()).collect();
        if pre.starts_with('#') || FUNCTII.contains(&mic.as_str()) {
            let mut o = mic;
            o.push(':');
            return o;
        }
        if matches!(mic.as_str(), "format" | "template" | "șablon" | "formate") {
            n = n[p + 1..].trim();
        }
    }
    let mut o = String::with_capacity(n.len());
    let mut spatiu = false;
    for c in n.chars() {
        let c = if c == '_' { ' ' } else { c };
        if c.is_whitespace() {
            spatiu = true;
            continue;
        }
        if spatiu && !o.is_empty() {
            o.push(' ');
        }
        spatiu = false;
        if o.is_empty() {
            o.extend(c.to_uppercase());
        } else {
            o.push(c);
        }
    }
    o
}

/// Împarte la `sep` doar pe nivelul de sus (nu în `[[…]]`, `{{…}}`).
fn imparte<'a>(s: &'a str, sep: &str) -> Vec<&'a str> {
    let b = s.as_bytes();
    let sb = sep.as_bytes();
    let mut v = Vec::new();
    let (mut leg, mut sab) = (0i32, 0i32);
    let mut i = 0;
    let mut ultim = 0;
    while i < b.len() {
        if b[i..].starts_with(b"[[") {
            leg += 1;
            i += 2;
            continue;
        }
        if b[i..].starts_with(b"]]") && leg > 0 {
            leg -= 1;
            i += 2;
            continue;
        }
        if b[i..].starts_with(b"{{") {
            sab += 1;
            i += 2;
            continue;
        }
        if b[i..].starts_with(b"}}") && sab > 0 {
            sab -= 1;
            i += 2;
            continue;
        }
        if leg == 0 && sab == 0 && b[i..].starts_with(sb) {
            v.push(&s[ultim..i]);
            i += sb.len();
            ultim = i;
            continue;
        }
        i += 1;
    }
    v.push(&s[ultim..]);
    v
}

/// Parametrii unui șablon: cei fără nume (în ordine) și cei cu nume (`nume = valoare`).
#[derive(Debug, Default)]
pub struct Parametri<'a> {
    /// partea dinaintea primului `|` (numele, cu tot cu argumentul funcțiilor: `#tag:ref`)
    pub cap: &'a str,
    pub poz: Vec<&'a str>,
    pub numite: Vec<(String, &'a str)>,
}

impl<'a> Parametri<'a> {
    pub fn din(inner: &'a str) -> Self {
        let mut p = Parametri::default();
        let parti = imparte(inner, "|");
        p.cap = parti[0];
        for x in parti.into_iter().skip(1) {
            // `nume=valoare` doar dacă `=` e înaintea oricărui `[[` / `{{` / `<`
            let eg = x.find('=');
            let alt = [x.find("[["), x.find("{{"), x.find('<')].into_iter().flatten().min();
            match eg {
                Some(e) if alt.map_or(true, |a| e < a) && !x[..e].trim().is_empty() => {
                    p.numite.push((String::from(x[..e].trim()), &x[e + 1..]));
                }
                _ => p.poz.push(x),
            }
        }
        // `1=…`, `2=…` țin locul celor fără nume
        p
    }
    /// Parametrul fără nume `k` (de la 1), sau cel numit „k”.
    pub fn n(&self, k: usize) -> Option<&'a str> {
        let mut c = [0u8; 4];
        let _ = &mut c;
        let kk = alloc::format!("{}", k);
        if let Some((_, v)) = self.numite.iter().rev().find(|(n, _)| *n == kk) {
            return Some(v);
        }
        self.poz.get(k - 1).copied()
    }
    pub fn numit(&self, n: &str) -> Option<&'a str> {
        self.numite.iter().rev().find(|(x, _)| x.as_str() == n).map(|x| x.1)
    }
}

/// Ce face desfacerea plină cu un șablon.
pub enum Regula {
    /// nu are text de afișat (note, steaguri, semne de întreținere): dispare fără gol
    Nimic,
    /// textul lui (wikitext, desfăcut mai departe); `None` = nu se poate desface sigur → gol
    Text(fn(&Parametri) -> Option<String>),
    /// șablon de limbă: `în <limba> <text>` (`true`) sau `<limba> <text>` (`false`, felul `lang-xx`)
    Limba(&'static str, bool),
}

fn param(p: &Parametri, k: usize) -> Option<String> {
    p.n(k).map(|x| String::from(x.trim())).filter(|x| !x.is_empty())
}

fn numit(p: &Parametri, n: &str) -> Option<String> {
    p.numit(n).map(|x| String::from(x.trim())).filter(|x| !x.is_empty())
}

/// Șabloanele care nu afișează text de citit: note și trimiteri, semne de întreținere, steaguri mici, „(în engleză)” din
/// bibliografii, arhivări, spații de aliniere. Dispar fără gol.
pub const NIMIC: &[&str] = &[
    "Sfn", "Sfnp", "Sfnm", "Rp", "R", "Refn", "Efn", "Note label", "Ref label", "Notă", "Nota", "Webarchive",
    "Legătură nefuncțională", "Necesită citare", "Nc", "Citation needed", "Cn", "Clarificare", "Control de autoritate",
    "Referințe", "Anchor", "0", "Flagicon", "Drapel", "Lire en ligne", "Ien", "En icon", "Ro icon", "Fr icon",
    "De icon", "Hu icon", "Es icon", "Ru icon", "It icon", "Pl icon", "Bg icon", "Pt icon", "Nl icon", "Sv icon",
    "Creștere", "Scădere", "Increase", "Decrease", "Steady", "Constant",
    "Uk icon", "Ja icon", "Cs icon", "Flagicon image", "Flagdeco", "Verify credibility", "Ciot-geo-SUA", "Ciot", "Clear", "-",
];

const LUNI: &[&str] = &[
    "ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie",
    "noiembrie", "decembrie",
];

/// Limbile șabloanelor scurte (`{{hu|…}}`, `{{lang-en|…}}`, `{{langx|en|…}}`).
const LIMBI: &[(&str, &str)] = &[
    ("hu", "maghiară"), ("en", "engleză"), ("la", "latină"), ("uk", "ucraineană"), ("de", "germană"),
    ("bg", "bulgară"), ("ru", "rusă"), ("fr", "franceză"), ("ro", "română"), ("ar", "arabă"), ("el", "greacă"),
    ("grc", "greacă veche"), ("pl", "poloneză"), ("it", "italiană"), ("es", "spaniolă"), ("pt", "portugheză"),
    ("sr", "sârbă"), ("tr", "turcă"), ("ja", "japoneză"), ("zh", "chineză"), ("he", "ebraică"), ("cs", "cehă"),
    ("sk", "slovacă"), ("nl", "neerlandeză"), ("sv", "suedeză"), ("fa", "persană"), ("th", "thailandeză"),
    ("ko", "coreeană"), ("hr", "croată"), ("sl", "slovenă"), ("fi", "finlandeză"), ("da", "daneză"), ("no", "norvegiană"),
    ("yi", "idiș"), ("hy", "armeană"), ("ka", "georgiană"), ("be", "belarusă"), ("lt", "lituaniană"), ("lv", "letonă"),
    ("et", "estonă"), ("sq", "albaneză"), ("mk", "macedoneană"), ("rup", "aromână"), ("ga", "irlandeză"),
];

fn limba(cod: &str) -> Option<&'static str> {
    let c: String = cod.trim().chars().flat_map(|c| c.to_lowercase()).collect();
    let c = if c == "gr" { String::from("el") } else { c };
    LIMBI.iter().find(|x| x.0 == c).map(|x| x.1)
}

/// Un număr scris ca în română: mii despărțite cu `.`, zecimalele cu `,` (`formatnum`). Altceva decât un număr → `None`.
pub fn numar_ro(x: &str) -> Option<String> {
    let x = x.trim();
    let (semn, x) = match x.strip_prefix('-').or_else(|| x.strip_prefix('−')) {
        Some(r) => ("−", r),
        None => ("", x),
    };
    let (int, frac) = match x.find('.') {
        Some(k) => (&x[..k], Some(&x[k + 1..])),
        None => (x, None),
    };
    // `,` doar ca despărțitor de mii, în grupe de câte 3 („1,234,567”); „12,5” nu e număr de formatat
    let grupe: Vec<&str> = int.split(',').collect();
    if grupe.len() > 1 && (grupe[0].is_empty() || grupe[0].len() > 3 || grupe[1..].iter().any(|g| g.len() != 3)) {
        return None;
    }
    let int = int.replace(',', "");
    if int.is_empty() || !int.bytes().all(|c| c.is_ascii_digit()) || frac.is_some_and(|f| f.is_empty() || !f.bytes().all(|c| c.is_ascii_digit())) {
        return None;
    }
    let mut o = String::from(semn);
    let n = int.len();
    for (k, c) in int.chars().enumerate() {
        if k > 0 && (n - k) % 3 == 0 && n > 4 {
            o.push('.');
        }
        o.push(c);
    }
    if let Some(f) = frac {
        o.push(',');
        o.push_str(f);
    }
    Some(o)
}

fn data_ro(an: &str, luna: &str, zi: &str) -> Option<String> {
    let l: usize = luna.trim().parse().ok().filter(|&l| (1..=12).contains(&l))?;
    let mut o = String::new();
    if !zi.trim().is_empty() {
        let z: usize = zi.trim().parse().ok().filter(|&z| (1..=31).contains(&z))?;
        o.push_str(&alloc::format!("{} ", z));
    }
    o.push_str(LUNI[l - 1]);
    if !an.trim().is_empty() {
        o.push(' ');
        o.push_str(an.trim());
    }
    Some(o)
}

fn r_formatnum(p: &Parametri) -> Option<String> {
    // `{{formatnum:1234}}` (argumentul e în `cap`, după `:`) sau `{{Formatnum|1234}}`
    let v = match p.cap.find(':') {
        Some(k) if p.cap.trim_start().starts_with(['f', 'F']) && p.cap[..k].trim().eq_ignore_ascii_case("formatnum") => &p.cap[k + 1..],
        _ => p.n(1)?,
    };
    if v.contains("{{") {
        return None;
    }
    numar_ro(v).or_else(|| Some(String::from(v.trim())))
}
fn r_p1(p: &Parametri) -> Option<String> {
    param(p, 1)
}
fn r_p2(p: &Parametri) -> Option<String> {
    param(p, 2)
}
fn r_mp(p: &Parametri) -> Option<String> {
    Some(alloc::format!("{}{}", param(p, 1)?, param(p, 2).unwrap_or_default()))
}
fn r_ill_wd(p: &Parametri) -> Option<String> {
    numit(p, "3").or_else(|| numit(p, "text")).or_else(|| p.poz.get(2).map(|x| String::from(x.trim())).filter(|x| !x.is_empty()))
}
fn r_ill(p: &Parametri) -> Option<String> {
    // v4 (M-57, „rest de legătură cu bară, textul legăturii dublat”): `{{ill|en|Țintă{{!}}Text afișat|…}}` — titlul
    // local poate purta textul de afișat după `{{!}}`, ca o legătură `[[Țintă|Text]]`: se vede doar textul
    param(p, 4).or_else(|| param(p, 2)).map(|t| dupa_bara(&t))
}

/// Partea de după ultimul `{{!}}` (bara scrisă ca șablon), dacă e.
fn dupa_bara(t: &str) -> String {
    match t.rfind("{{!}}") {
        Some(k) if !t[k + 5..].trim().is_empty() => String::from(t[k + 5..].trim()),
        _ => String::from(t),
    }
}
fn r_data(p: &Parametri) -> Option<String> {
    let a = param(p, 1)?;
    if let (Some(l), z) = (param(p, 2), param(p, 3)) {
        return data_ro(&a, &l, &z.unwrap_or_default());
    }
    let parti: Vec<&str> = a.split('-').collect();
    if parti.len() == 3 && parti.iter().all(|x| !x.is_empty() && x.bytes().all(|c| c.is_ascii_digit())) {
        return data_ro(parti[0], parti[1], parti[2]);
    }
    if a.bytes().all(|c| c.is_ascii_digit()) || a.chars().any(|c| c.is_alphabetic()) {
        return Some(a); // „12 martie 2008”, „2008”
    }
    None
}
fn r_dts_ro(p: &Parametri) -> Option<String> {
    // `{{{1}}} {{MONTHNAME|{{{2}}}}} {{{3|}}}`: ziua, luna (număr), anul
    let z = param(p, 1).unwrap_or_default();
    data_ro(&param(p, 3).unwrap_or_default(), &param(p, 2)?, &z)
}
fn r_dim(p: &Parametri) -> Option<String> {
    let a = param(p, 1)?;
    let f = |x: &str| numar_ro(x).unwrap_or_else(|| String::from(x));
    match (param(p, 2), param(p, 3)) {
        (Some(b), Some(u)) => Some(alloc::format!("{}–{} {}", f(&a), f(&b), unitate(&u))),
        (Some(u), None) => Some(alloc::format!("{} {}", f(&a), unitate(&u))),
        _ => Some(f(&a)),
    }
}
fn r_conversie(p: &Parametri) -> Option<String> {
    let a = param(p, 1)?;
    let f = |x: &str| numar_ro(x).unwrap_or_else(|| String::from(x));
    let b = param(p, 2)?;
    if matches!(b.as_str(), "-" | "–" | "to" | "and" | "și" | "or" | "sau" | "x" | "by") {
        let c = param(p, 3)?;
        let u = param(p, 4)?;
        let leg = match b.as_str() { "-" | "–" => "–", "to" => " la ", "and" | "și" => " și ", "x" | "by" => " × ", _ => " sau " };
        return Some(alloc::format!("{}{}{} {}", f(&a), leg, f(&c), unitate(&u)));
    }
    Some(alloc::format!("{} {}", f(&a), unitate(&b)))
}

/// Unitățile scrise scurt în `{{conversie}}`: `C` → `°C`, `km2` → `km²` …
fn unitate(u: &str) -> String {
    let u = u.trim();
    String::from(match u {
        "C" | "°C" | "degC" => "°C",
        "F" | "°F" | "degF" => "°F",
        "km2" | "sqkm" => "km²",
        "m2" | "sqm" => "m²",
        "mi2" | "sqmi" => "mi²",
        "ft2" | "sqft" => "ft²",
        "m3" => "m³",
        "km/h" | "kph" | "kmh" => "km/h",
        "mph" => "mph",
        _ => u,
    })
}
fn r_limba_scurta(p: &Parametri, l: &str) -> Option<String> {
    // „în” îl scriu autorii înaintea șablonului: „(în {{bg|Плевен}})” → „(în bulgară Плевен)”
    match param(p, 1) {
        Some(t) => Some(alloc::format!("{} {}", l, t)),
        None => Some(String::from(l)),
    }
}
fn r_lang(p: &Parametri) -> Option<String> {
    param(p, 2).or_else(|| numit(p, "text"))
}
fn r_langx(p: &Parametri) -> Option<String> {
    // v3: ca `{{hu|…}}` (același modul): „<limba> <text>”, fără „în” — „în” îl scriu autorii înaintea șablonului
    // („în {{langx|hu|Szörényvár}}”); v2 punea „în” și ieșea „în în maghiară” (Laboratorul, M-57). Al treilea
    // parametru (sau `translit=`): „, transliterat: …”.
    let l = limba(&param(p, 1)?)?;
    let mut o = alloc::format!("{} {}", l, param(p, 2).or_else(|| numit(p, "text"))?);
    if let Some(t) = param(p, 3).or_else(|| numit(p, "translit")) {
        o.push_str(", transliterat: ");
        o.push_str(&t);
    }
    Some(o)
}
fn r_isbn(p: &Parametri) -> Option<String> {
    Some(alloc::format!("ISBN {}", param(p, 1)?))
}
fn r_plural(p: &Parametri) -> Option<String> {
    let n = param(p, 1)?;
    let v: u64 = n.replace(['.', ' '], "").parse().ok()?;
    let sg = param(p, 2)?;
    let pl = param(p, 3).unwrap_or_else(|| sg.clone());
    let de = param(p, 4).unwrap_or_else(|| alloc::format!("de {}", pl));
    let r = v % 100;
    let forma = if v == 1 { sg } else if v != 0 && (r == 0 || r >= 20) { de } else { pl };
    Some(alloc::format!("{} {}", numar_ro(&n).unwrap_or(n), forma))
}
fn r_nihongo(p: &Parametri) -> Option<String> {
    let a = param(p, 1)?;
    match (param(p, 2), param(p, 3)) {
        (Some(k), Some(r)) => Some(alloc::format!("{} ({}, {})", a, k, r)),
        (Some(k), None) => Some(alloc::format!("{} ({})", a, k)),
        _ => Some(a),
    }
}
fn r_alt(p: &Parametri) -> Option<String> {
    Some(alloc::format!("altitudinea de {} m {} nivelul mării", param(p, 1)?, param(p, 2).unwrap_or_else(|| String::from("deasupra"))))
}
fn r_codlmi(p: &Parametri) -> Option<String> {
    Some(alloc::format!("{} {}", param(p, 2).unwrap_or_else(|| String::from("cod LMI")), param(p, 1)?))
}
fn r_flag(p: &Parametri) -> Option<String> {
    // `{{Drapel|X|name=Y}}` afișează Y (v3; v2 scria X și ieșea „Palestina Palestina” lângă `{{sort|Palestina|}}`)
    numit(p, "name").or_else(|| param(p, 1))
}
fn r_coord(p: &Parametri) -> Option<String> {
    // {{coord|45|N|25|E}}, {{coord|45|30|N|25|10|E}}, {{coord|45|30|10|N|…}}; zecimal {{coord|45.5|25.1}}
    let mut o = String::new();
    let mut nr: Vec<String> = Vec::new();
    let mut emisfere = 0;
    for x in &p.poz {
        let x = x.trim();
        if matches!(x, "N" | "S" | "E" | "W" | "V") {
            if nr.is_empty() || nr.len() > 3 {
                return None;
            }
            let semne = ["°", "′", "″"];
            if !o.is_empty() {
                o.push(' ');
            }
            for (k, v) in nr.iter().enumerate() {
                o.push_str(v);
                o.push_str(semne[k]);
            }
            o.push_str(match x { "N" => "N", "S" => "S", "E" => "E", _ => "V" });
            nr.clear();
            emisfere += 1;
        } else if !x.is_empty() && x.bytes().all(|c| c.is_ascii_digit() || c == b'.' || c == b'-') {
            nr.push(String::from(x).replace('.', ","));
        } else {
            break;
        }
    }
    if emisfere == 2 {
        return Some(o);
    }
    if emisfere == 0 && nr.len() == 2 {
        return Some(alloc::format!("{}°, {}°", nr[0], nr[1]));
    }
    None
}
fn r_tag(p: &Parametri) -> Option<String> {
    let _ = p;
    None
}
fn r_server(_: &Parametri) -> Option<String> {
    Some(String::from("https://ro.wikipedia.org"))
}
fn r_localurl(_: &Parametri) -> Option<String> {
    Some(String::from("/wiki/"))
}
fn r_snd(_: &Parametri) -> Option<String> {
    Some(String::from(" – "))
}
fn r_ndash(_: &Parametri) -> Option<String> {
    Some(String::from("–"))
}
fn r_punct(_: &Parametri) -> Option<String> {
    Some(String::from(" · "))
}
fn r_puncte(_: &Parametri) -> Option<String> {
    Some(String::from("..."))
}
fn r_val(p: &Parametri) -> Option<String> {
    let v = param(p, 1)?;
    let v = numar_ro(&v).unwrap_or(v);
    match numit(p, "u").or_else(|| numit(p, "ul")) {
        Some(u) => Some(alloc::format!("{} {}", v, u)),
        None => Some(v),
    }
}
fn r_afi(p: &Parametri) -> Option<String> {
    // `{{AFI|ˈbukureʃtʲ}}` sau `{{AFI|fr|fʁɑ̃s}}`: transcrierea e ultimul parametru fără nume
    let t = p.poz.iter().rev().map(|x| x.trim()).find(|x| !x.is_empty())?;
    Some(alloc::format!("[{}]", t))
}
fn r_bara(_: &Parametri) -> Option<String> {
    Some(String::from("|"))
}
fn r_legend(p: &Parametri) -> Option<String> {
    param(p, 2)
}

/// Regula pentru șablonul `n` (numele dat de [`nume`]); `None` = necunoscut. Regulile sunt ale noastre, scrise după ce
/// afișează șablonul (pagina lui din spațiul „Format:” și documentația ei); lista e în `../TABELE-SABLOANE.md` §3.
pub fn regula(n: &str) -> Option<Regula> {
    if NIMIC.contains(&n) {
        return Some(Regula::Nimic);
    }
    let r: fn(&Parametri) -> Option<String> = match n {
        "formatnum:" | "Formatnum" | "Nts" => r_formatnum,
        "Mp" => r_mp,
        "Ill-wd" | "Ill-WD" => r_ill_wd,
        "Ill" => r_ill,
        "Dată" => r_data,
        "Dts-ro" => r_dts_ro,
        "Dim" => r_dim,
        "Conversie" | "Convert" => r_conversie,
        "Lang" => r_lang,
        "Langx" => r_langx,
        "Mvar" | "Math" | "Small" | "Nowrap" | "Nobr" | "Trim" | "Yes2" | "Big" | "Sub" | "Sup" | "Abbr" | "Nowrap begin" => r_p1,
        "Flag" | "Flagcountry" | "Steag" => r_flag,
        "Flagathlete" => r_p1,
        "ISBN" => r_isbn,
        "Plural" => r_plural,
        "Nihongo" => r_nihongo,
        "Alt" => r_alt,
        "CodLMI" => r_codlmi,
        "Coord" => r_coord,
        "#tag:" => r_tag,
        "SERVER" => r_server,
        "localurl:" => r_localurl,
        "Snd" => r_snd,
        "Ndash" => r_ndash,
        "·" => r_punct,
        "..." => r_puncte,
        "Val" => r_val,
        "AFI" | "IPA" => r_afi,
        "Legend" => r_legend,
        "F1" => r_p1,
        "!" => r_bara,
        "Sort" => r_sort,
        "Br" => r_spatiu,
        "Sortname" => r_sortname,
        "FlagIOCathlete" | "Tooltip" | "Center" => r_p1,
        "Dts" => r_data,
        "Percentage bar" => r_procent,
        "Limba" => r_limba,
        // v4 (M-57, „titlul casetei lipsește”): șabloanele de culoare a textului afișează textul
        "White" | "Black" | "Alb" | "Negru" => r_p1,
        "Color" | "Colour" | "Culoare" | "Font color" => r_p2,
        _ => {
            // `{{hu|…}}`, `{{gr|…}}`: „în maghiară …”; `{{lang-en|…}}`: „engleză …”
            let mic: String = n.chars().flat_map(|c| c.to_lowercase()).collect();
            // doar forma „Hu” (nu „HU” / „UK”, care sunt coduri de țări cu steag)
            let forma: String = mic.chars().enumerate().flat_map(|(k, c)| if k == 0 { c.to_uppercase().collect::<Vec<_>>() } else { alloc::vec![c] }).collect();
            if forma == n {
                if let Some(l) = limba(&mic) {
                    return Some(Regula::Limba(l, true));
                }
            }
            if let Some(c) = mic.strip_prefix("lang-") {
                if let Some(l) = limba(c) {
                    return Some(Regula::Limba(l, false));
                }
            }
            return None;
        }
    };
    Some(Regula::Text(r))
}
fn r_sort(p: &Parametri) -> Option<String> {
    // `{{sort|cheie|text}}`: se vede textul; fără al doilea parametru, cheia. Un al doilea parametru scris, dar gol
    // (`{{sort|Palestina|}}`), afișează nimic (pagina șablonului: `{{{2|[[{{{1}}}]]}}}`) — v2 scria cheia și dubla
    // textul de după („Palestina Palestina”, „GLOBAL GLOBAL”; Laboratorul, M-57).
    match p.n(2) {
        Some(t) => Some(String::from(t.trim())),
        None => param(p, 1),
    }
}
fn r_spatiu(_: &Parametri) -> Option<String> {
    Some(String::from(" "))
}
fn r_sortname(p: &Parametri) -> Option<String> {
    Some(alloc::format!("{} {}", param(p, 1)?, param(p, 2)?))
}
fn r_procent(p: &Parametri) -> Option<String> {
    Some(alloc::format!("{}%", param(p, 1)?))
}
fn r_limba(p: &Parametri) -> Option<String> {
    Some(alloc::format!("{} {}", param(p, 1)?, param(p, 2)?))
}

#[derive(Default)]
struct Stare {
    goluri: usize,
    /// câte dintre goluri sunt în celule de tabel (adâncimea tabelelor în care suntem)
    goluri_tabel: usize,
    in_tabel: usize,
    nume_goluri: Vec<String>,
    goluri_in_tabel: Vec<bool>,
    tabele: usize,
    tabele_complexe: usize,
    randuri_tabel: usize,
    sabloane_desfacute: usize,
    /// `--cod pastrat`
    cod: bool,
    cod_sabloane: usize,
}

/// Rândul pe care stă poziția `a` în `s`: are text (altceva decât spații / semne de listă) înainte, pe același rând?
fn text_inainte(s: &str, a: usize) -> bool {
    let inceput = s[..a].rfind('\n').map_or(0, |k| k + 1);
    s[inceput..a].chars().any(|c| !c.is_whitespace() && !matches!(c, '*' | '#' | ':' | ';'))
}

fn text_dupa(s: &str, z: usize) -> bool {
    let sfarsit = s[z..].find('\n').map_or(s.len(), |k| z + k);
    let r = &s[z..sfarsit];
    // un alt șablon lipit după nu e text
    r.trim().len() > 0 && !r.trim_start().starts_with("{{")
}

/// Pasul 4 al desfacerii pline: bucățile de pe nivelul de sus, tratate după fel. `in_text`: suntem într-o celulă sau
/// într-un parametru (orice șablon necunoscut lasă gol).
fn sabloane_plin(s: &str, st: &mut Stare, adanc: usize, in_text: bool) -> String {
    let mut o = String::with_capacity(s.len());
    let mut ultim = 0;
    for bu in bucati(s) {
        // (`ultim` trece de `bu.a` doar după acoladele luate în cod, mai jos)
        o.push_str(&s[ultim.min(bu.a)..bu.a]);
        ultim = bu.z;
        match bu.fel {
            Fel::Tabel => {
                if adanc >= ADANC {
                    st.tabele_complexe += 1;
                    continue;
                }
                st.in_tabel += 1;
                let r = tabel(&s[bu.a..bu.z], st, adanc);
                st.in_tabel -= 1;
                match r {
                    Some(r) => {
                        st.tabele += 1;
                        o.push_str("\n\n");
                        o.push_str(&r);
                        o.push_str("\n\n");
                    }
                    None => st.tabele_complexe += 1,
                }
            }
            Fel::Sablon => {
                let x = &s[bu.a..bu.z];
                if x.starts_with("{{{") && !x.starts_with("{{{{") {
                    continue; // parametru al unei pagini de șablon: nimic
                }
                let inner = &x[2..x.len() - 2];
                let n = nume(inner);
                let pe_rand = !x.contains('\n') && (text_inainte(s, bu.a) || text_dupa(s, bu.z));
                let in_rand = in_text || pe_rand;
                let r = regula(&n);
                if st.cod && r.is_none() {
                    if let Some(mut c) = cod_din_sablon(inner) {
                        st.cod_sabloane += 1;
                        // `{{LaTeX/LaTeX|code=\~{}}}`: șablonul se închide la primele `}}`, iar acolada rămasă se vede
                        // imediat după cod; o luăm în cod cât timp codul are acolade deschise fără pereche
                        let mut lipsa = c.matches('{').count().saturating_sub(c.matches('}').count());
                        while lipsa > 0 && s[ultim..].starts_with('}') {
                            c.push('}');
                            ultim += 1;
                            lipsa -= 1;
                        }
                        let bloc = c.contains('\n') && st.in_tabel == 0;
                        emite_cod(&c, "", bloc, &mut o);
                        continue;
                    }
                }
                match r {
                    Some(Regula::Nimic) => {}
                    Some(r @ (Regula::Text(_) | Regula::Limba(..))) => {
                        let p = Parametri::din(inner);
                        let t = match r {
                            Regula::Text(f) => f(&p),
                            Regula::Limba(l, true) => r_limba_scurta(&p, l),
                            Regula::Limba(l, false) => param(&p, 1).map(|t| alloc::format!("{} {}", l, t)),
                            Regula::Nimic => None,
                        };
                        let t = if n == "#tag:" && p.cap.trim_start_matches(|c: char| c != ':').trim_start_matches(':').trim().starts_with("ref") {
                            st.sabloane_desfacute += 1;
                            continue;
                        } else {
                            t
                        };
                        match t {
                            Some(t) if adanc < ADANC => {
                                st.sabloane_desfacute += 1;
                                o.push_str(&sabloane_plin(&t, st, adanc + 1, true));
                            }
                            _ if in_rand => {
                                st.goluri += 1;
                                st.goluri_tabel += (st.in_tabel > 0) as usize;
                                st.goluri_in_tabel.push(st.in_tabel > 0);
                                st.nume_goluri.push(n);
                                o.push_str(GOL);
                            }
                            _ => {}
                        }
                    }
                    None if in_rand => {
                        st.goluri += 1;
                        st.goluri_tabel += (st.in_tabel > 0) as usize;
                        st.goluri_in_tabel.push(st.in_tabel > 0);
                        st.nume_goluri.push(n);
                        o.push_str(GOL);
                    }
                    None => {}
                }
            }
        }
    }
    o.push_str(&s[ultim..]);
    o
}

/// Valoarea unui atribut numeric dintr-o listă de atribute (`rowspan="2"`, `colspan=3`).
fn atribut_numar(attr: &str, nume: &str) -> usize {
    let m: String = attr.chars().flat_map(|c| c.to_lowercase()).collect();
    let Some(p) = m.find(nume) else { return 1 };
    let r = m[p + nume.len()..].trim_start();
    let Some(r) = r.strip_prefix('=') else { return 1 };
    let r = r.trim_start().trim_start_matches(['"', '\'']);
    let d: String = r.chars().take_while(|c| c.is_ascii_digit()).collect();
    d.parse::<usize>().ok().filter(|&n| (1..=500).contains(&n)).unwrap_or(1)
}

/// Textul e doar unul sau mai multe șabloane `{{…}}` (și spații)?
fn doar_sabloane(a: &str) -> bool {
    let t = a.trim();
    if !t.starts_with("{{") {
        return false;
    }
    let mut rest = String::from(t);
    for b in bucati(t).iter().rev() {
        if b.fel != Fel::Sablon {
            return false;
        }
        rest.replace_range(b.a..b.z, "");
    }
    rest.trim().is_empty()
}

/// O celulă: (atributele, conținutul). Atributele sunt partea dinaintea unui `|` singur de pe nivelul de sus, dacă nu
/// conține legături sau șabloane.
fn celula(x: &str) -> (&str, &str) {
    let p = imparte(x, "|");
    if p.len() >= 2 {
        let a = p[0];
        if !a.contains("[[") && !a.contains("{{") && (a.contains('=') || a.trim().is_empty()) {
            return (a, &x[a.len() + 1..]);
        }
        // v4: partea dinainte e doar un șablon (`| {{culori partide/PSD}} | &nbsp;`): analizorul îl desface înaintea
        // tabelului, deci e tot o listă de atribute (culoarea celulei), nu text
        if doar_sabloane(a) && !x[a.len() + 1..].trim().is_empty() {
            return ("", &x[a.len() + 1..]);
        }
    }
    ("", x)
}

/// Textul unei celule: șabloanele desfăcute, `<br>` → spațiu, rândurile lipite (fără semnele de listă de la început).
fn text_celula(c: &str, st: &mut Stare, adanc: usize) -> String {
    turteste(&sabloane_plin(c, st, adanc + 1, true))
}

/// O celulă care are doar spații, `&nbsp;` și rudele lui (v4: Laboratorul, M-57 — „caseta de început cu o coloană goală”,
/// „celule goale în plus” la consiliile comunelor: celulele `| &nbsp;` de despărțire sau de culoare a partidului).
fn doar_spatii(t: &str) -> bool {
    let mut r = String::from(t);
    for e in ["&nbsp;", "&#160;", "&#xa0;", "&#xA0;", "&ensp;", "&emsp;", "&thinsp;", "&zwj;", "&zwnj;"] {
        r = r.replace(e, "");
    }
    // apostrofurile singure (bold / cursiv rămas fără text, `[[Fișier:…]]'''`) nu sunt text
    r.chars().all(|c| c.is_whitespace() || matches!(c, '\'' | '\u{a0}' | '\u{200b}' | '\u{2002}' | '\u{2003}' | '\u{2009}'))
}

/// Textul unei celule păstrat pe paragrafe (v4, tabelul de așezare cu o singură coloană plină): `<br>` → rând nou,
/// liniile orizontale scoase, semnele de listă lăsate pentru pașii de după.
fn bloc_celula(t: &str) -> String {
    let mut o = String::with_capacity(t.len());
    let m: Vec<u8> = t.bytes().map(|b| b.to_ascii_lowercase()).collect();
    let mut i = 0;
    while i < t.len() {
        if m[i..].starts_with(b"<br") && matches!(m.get(i + 3), Some(b' ' | b'/' | b'>')) {
            if let Some(k) = t[i..].find('>') {
                o.push('\n');
                i += k + 1;
                continue;
            }
        }
        let c = t[i..].chars().next().unwrap();
        o.push(c);
        i += c.len_utf8();
    }
    let r: Vec<&str> = o
        .split('\n')
        .map(|r| r.trim())
        .filter(|r| !(r.len() >= 4 && r.bytes().all(|c| c == b'-')))
        .collect();
    String::from(r.join("\n").trim())
}

/// Semnul temporar pentru un `<br>` dintr-o celulă (zona privată), ca la lipire să se știe că acolo era o despărțire.
const F_BR: char = '\u{F010B}';

/// Rândurile unei celule lipite pe un rând. v4 (M-57, „perechile nu au despărțitor”, „listele din celule lipite”): după
/// un `<br>` sau între elementele unei liste din celulă vine `, ` (dacă bucata de dinainte nu se termină deja cu un semn
/// de punctuație și dacă cea de după începe cu literă mare, cifră sau ghilimele); un rând care doar continuă textul se lipește cu un spațiu, ca în v3. Spațiile duble rămase după un
/// steag scos se strâng; spațiul de lângă apostrofurile de la margini (`'''␣Coco Gauff'''`) iese.
fn turteste(t: &str) -> String {
    let mut fara_br = String::with_capacity(t.len());
    let m: Vec<u8> = t.bytes().map(|b| b.to_ascii_lowercase()).collect();
    let mut i = 0;
    while i < t.len() {
        if m[i..].starts_with(b"<br") && matches!(m.get(i + 3), Some(b' ' | b'/' | b'>')) {
            if let Some(k) = t[i..].find('>') {
                fara_br.push('\n');
                fara_br.push(F_BR);
                i += k + 1;
                continue;
            }
        }
        let c = t[i..].chars().next().unwrap();
        fara_br.push(c);
        i += c.len_utf8();
    }
    let mut o = String::new();
    for r in fara_br.split('\n') {
        let dupa_br = r.starts_with(F_BR);
        let r = fara_imagini_in_fata(r.trim_start_matches(F_BR)).trim();
        if r.len() >= 4 && r.bytes().all(|c| c == b'-') {
            continue; // linia orizontală
        }
        // semnele de listă de la începutul unui rând din celulă, doar dacă după ele mai e ceva („#” singur rămâne)
        let fara = r.trim_start_matches(['*', '#', ':', ';']).trim();
        let lista = !fara.is_empty() && fara.len() < r.len() && r.starts_with(['*', '#']);
        let r = if fara.is_empty() { r } else { fara };
        if r.is_empty() {
            continue;
        }
        if !o.is_empty() {
            let ultim = o.trim_end_matches(['\'', ' ']).chars().last();
            let punct = ultim.is_some_and(|c| matches!(c, '.' | ',' | ';' | ':' | '!' | '?' | '–' | '-' | '(' | '/' | '|'));
            // doar înaintea unei bucăți care începe ca un element nou (literă mare, cifră, ghilimele), nu ca o continuare
            // („Ana<br>(1901)”, „Ion<br>a doua linie” rămân cu spațiu)
            let nou = r.trim_start_matches(['\'', '[', ' ']).chars().next().is_some_and(|c| c.is_uppercase() || c.is_ascii_digit() || c == '„' || c == '"');
            if (dupa_br || lista) && !punct && nou {
                o.push_str(", ");
            } else {
                o.push(' ');
            }
        }
        o.push_str(r);
    }
    strange_spatii(&o)
}

/// O imagine (steag, stemă) la începutul unei bucăți de celulă iese aici (v4), ca să nu lase un spațiu sau o virgulă în
/// față după pasul legăturilor.
fn fara_imagini_in_fata(t: &str) -> &str {
    let mut o = t.trim_start();
    loop {
        let m: String = o.chars().take(12).flat_map(|c| c.to_lowercase()).collect();
        if !["[[fișier:", "[[file:", "[[imagine:", "[[image:"].iter().any(|p| m.starts_with(p)) {
            return o;
        }
        let b = o.as_bytes();
        let (mut ad, mut k) = (0i32, 0);
        while k + 1 < b.len() {
            if b[k] == b'[' && b[k + 1] == b'[' {
                ad += 1;
                k += 2;
            } else if b[k] == b']' && b[k + 1] == b']' {
                ad -= 1;
                k += 2;
                if ad == 0 {
                    break;
                }
            } else {
                k += 1;
            }
        }
        if ad != 0 {
            return o;
        }
        o = o[k..].trim_start();
    }
}

/// Spațiile duble → unul; spațiul dintre apostrofurile de la începutul / sfârșitul celulei și text iese.
fn strange_spatii(t: &str) -> String {
    let mut o = String::with_capacity(t.len());
    let mut sp = false;
    for c in t.chars() {
        if c == ' ' {
            if !sp {
                o.push(' ');
            }
            sp = true;
        } else {
            sp = false;
            o.push(c);
        }
    }
    let mut o = String::from(fara_imagini_in_fata(&o));
    let ap = o.len() - o.trim_start_matches('\'').len();
    if ap >= 2 && o[ap..].starts_with(' ') {
        o.remove(ap);
    }
    let ap = o.len() - o.trim_end_matches('\'').len();
    if ap >= 2 && o[..o.len() - ap].ends_with(' ') {
        o.remove(o.len() - ap - 1);
    }
    String::from(o.trim())
}

/// Un semn de la începutul unui rând de tabel care ar fi luat drept semn de listă sau de titlu: ferit (zona privată).
fn fereste_inceput(r: &mut String) {
    if let Some(c) = r.chars().next() {
        if matches!(c, '*' | '#' | ':' | ';' | '=' | '-') {
            r.replace_range(..c.len_utf8(), &String::from(char::from_u32(0xF_0000 + c as u32).unwrap()));
        }
    }
}

/// Un tabel `{| … |}` → rândurile lui de text; `None` dacă are alt tabel înăuntru.
fn tabel(t: &str, st: &mut Stare, adanc: usize) -> Option<String> {
    // conținutul, fără `{|atribute` și fără `|}`
    let corp = &t[2..t.len() - 2];
    let corp = match corp.find('\n') {
        Some(k) => &corp[k + 1..],
        None => "",
    };
    // rândurile tabelului, cu celulele brute (atribute, conținut)
    let mut titlu: Option<String> = None;
    let mut randuri: Vec<Vec<(String, bool)>> = Vec::new(); // celule brute, (conținut, e celulă de cap `!`)
    let mut curent: Vec<(String, bool)> = Vec::new();
    // un tabel înăuntru (pe nivelul de sus al corpului) → nu desfacem
    for bu in bucati(corp) {
        if bu.fel == Fel::Tabel {
            return None;
        }
    }
    // rândurile fizice, dar un șablon / o legătură pe mai multe rânduri rămâne întreg
    let mut fizice: Vec<String> = Vec::new();
    {
        let mut ultim = 0;
        let mut ascunse: Vec<(usize, usize)> = bucati(corp).iter().map(|b| (b.a, b.z)).collect();
        ascunse.sort();
        let b = corp.as_bytes();
        let mut i = 0;
        let mut k = 0;
        while i < b.len() {
            if k < ascunse.len() && i == ascunse[k].0 {
                i = ascunse[k].1;
                k += 1;
                continue;
            }
            if b[i] == b'\n' {
                fizice.push(String::from(&corp[ultim..i]));
                ultim = i + 1;
            }
            i += 1;
        }
        fizice.push(String::from(&corp[ultim..]));
    }
    let mut ultima: Option<usize> = None; // continuarea celulei de pe rândul de dinainte
    for r in fizice {
        let rt = r.trim_start();
        if rt.starts_with("|+") {
            let (_, c) = celula(&rt[2..]);
            titlu = Some(String::from(c));
            ultima = None;
        } else if rt.starts_with("|-") {
            if !curent.is_empty() {
                randuri.push(core::mem::take(&mut curent));
            }
            ultima = None;
        } else if let Some(x) = rt.strip_prefix('!') {
            for c in imparte(x, "!!").into_iter().flat_map(|y| imparte(y, "||")) {
                curent.push((String::from(c), true));
            }
            ultima = Some(curent.len() - 1);
        } else if let Some(x) = rt.strip_prefix('|') {
            for c in imparte(x, "||") {
                curent.push((String::from(c), false));
            }
            ultima = Some(curent.len() - 1);
        } else if let Some(u) = ultima {
            curent[u].0.push('\n');
            curent[u].0.push_str(&r);
        } else if let Some(tl) = titlu.as_mut() {
            tl.push('\n');
            tl.push_str(&r);
        }
    }
    if !curent.is_empty() {
        randuri.push(curent);
    }
    // grila: rowspan umplut în jos, colspan sărit
    #[derive(Clone)]
    struct Cel {
        col: usize,
        cs: usize,
        /// câte rânduri ține (`rowspan`); 1 la copiile purtate
        rs: usize,
        text: String,
        /// textul pe paragrafe (v4, tabelul cu o singură coloană plină)
        bloc: String,
        cap: bool,
        purtata: bool,
    }
    let mut purtate: Vec<(usize, usize, String, bool)> = Vec::new(); // (coloana, rânduri rămase, text, de cap)
    let mut iesire: Vec<String> = Vec::new();
    let are_titlu = titlu.is_some();
    if let Some(tl) = titlu {
        let t = text_celula(&tl, st, adanc);
        if !t.is_empty() {
            iesire.push(t);
        }
    }
    let mut grila: Vec<Vec<Cel>> = Vec::new();
    for rand in randuri {
        let mut celule: Vec<Cel> = Vec::new();
        let mut col = 0;
        let pune_purtate = |col: &mut usize, celule: &mut Vec<Cel>, purtate: &mut Vec<(usize, usize, String, bool)>| {
            while let Some(p) = purtate.iter_mut().find(|p| p.0 == *col && p.1 > 0) {
                celule.push(Cel { col: *col, cs: 1, rs: 1, text: p.2.clone(), bloc: p.2.clone(), cap: p.3, purtata: true });
                p.1 -= 1;
                *col += 1;
            }
        };
        for (c, cap) in rand {
            pune_purtate(&mut col, &mut celule, &mut purtate);
            let (attr, cont) = celula(&c);
            let desfacut = sabloane_plin(cont, st, adanc + 1, true);
            let mut text = turteste(&desfacut);
            let mut bloc = bloc_celula(&desfacut);
            // o celulă care după desfacere nu mai are nimic (doar o imagine, un steag, un `&nbsp;`) e goală
            if doar_spatii(&text) || (text.contains(['[', '{', '<', '&']) && doar_spatii(&wikitext::desface(&text))) {
                text.clear();
                bloc.clear();
            }
            let rs = atribut_numar(attr, "rowspan");
            let cs = atribut_numar(attr, "colspan");
            if rs > 1 {
                purtate.push((col, rs - 1, text.clone(), cap));
            }
            celule.push(Cel { col, cs, rs, text, bloc, cap, purtata: false });
            col += cs;
        }
        // purtatele de după ultima celulă
        loop {
            let urm = purtate.iter().filter(|p| p.0 >= col && p.1 > 0).map(|p| p.0).min();
            let Some(c) = urm else { break };
            col = c;
            pune_purtate(&mut col, &mut celule, &mut purtate);
        }
        purtate.retain(|p| p.1 > 0);
        grila.push(celule);
    }
    // coloanele goale (stemă, steag, imagine) ies cu totul, și din capul de tabel. v3 (Laboratorul, M-57: „coloană
    // goală / steag pierdut”, „infocasetă ca tabel cu coloana din mijloc goală”): o coloană e plină doar dacă are text
    // într-o celulă de date a ei — nu în rândurile de cap (toate celulele `!`), nu într-o celulă întinsă peste mai
    // multe coloane (titlurile `colspan` de deasupra tabelelor de ieșiri), nu într-o copie purtată de un `rowspan` din cap.
    // v2 sărea doar primul rând, așa că un al doilea rând de titlu (sau de cap) ținea toate coloanele „pline”.
    let coloane = grila.iter().flatten().map(|c| c.col + c.cs).max().unwrap_or(0);
    let de_date = |r: &Vec<Cel>| {
        let proprii: Vec<&Cel> = r.iter().filter(|c| !c.purtata).collect();
        !proprii.is_empty() && !proprii.iter().all(|c| c.cap) && !(proprii.len() == 1 && proprii[0].cs > 1)
    };
    let mut plina = alloc::vec![!grila.iter().any(de_date); coloane];
    for r in grila.iter().filter(|r| de_date(r)) {
        for c in r {
            if !c.text.is_empty() && c.cs == 1 && !(c.purtata && c.cap) {
                plina[c.col] = true;
            }
        }
    }
    // v4: o celulă de date întinsă peste coloane (`colspan`) pe care nicio celulă simplă nu le face pline („Campioană: |
    // &nbsp; | colspan=9 | Nume”, „colspan=2 | Total” peste coloanele steag + stemă) rămâne în rândul ei, fără să facă
    // pline coloanele acelea în celelalte rânduri
    let vizibila = |c: &Cel| (c.col..c.col + c.cs).any(|k| plina[k]) || (c.cs > 1 && !c.text.is_empty() && !c.cap && !c.purtata);
    let pline = plina.iter().filter(|&&p| p).count();
    // v4: tabel de așezare = o singură coloană plină, sau un singur rând fără nicio celulă de cap și fără titlu, cu cel puțin
    // o celulă pe mai multe rânduri (listele puse pe coloane: M-57, „lista spartă în două coloane”) → celulele ies ca text,
    // pe paragrafe
    // celulele `colspan` care se văd doar prin regula de mai sus țin și ele o coloană
    let extra = grila.iter().flatten().any(|c| !(c.col..c.col + c.cs).any(|k| plina[k]) && vizibila(c));
    let asezare = (pline == 1 && !extra)
        || (!are_titlu && grila.len() == 1 && grila[0].iter().all(|c| !c.cap) && grila[0].iter().any(|c| c.bloc.contains('\n')));
    // v4: un rând de cap = toate celulele lui (și cele purtate) sunt `!`, cel puțin două
    let e_cap = |r: &Vec<Cel>| r.len() >= 2 && r.iter().all(|c| c.cap);
    let mut k = 0;
    while k < grila.len() {
        let r = &grila[k];
        // v4 (M-57, „cap de tabel dublat”): capul pe mai multe rânduri (`rowspan` / `colspan` în cap) iese pe un singur
        // rând: pentru fiecare coloană, textele de sus în jos, fără repetarea aceleiași celule
        // („Film | Data lansării | Încasări Statele Unite | Încasări Extern | Încasări Global | Buget”)
        if e_cap(r) && pline > 1 {
            let mut j = k;
            while j < grila.len() && e_cap(&grila[j]) {
                j += 1;
            }
            if j - k >= 2 {
                // pentru fiecare coloană: (textul unit, cheia celulelor din care vine)
                let mut cols: Vec<(String, Vec<(usize, usize)>)> = Vec::new();
                for col in 0..coloane {
                    if !plina[col] {
                        continue;
                    }
                    let mut t: Vec<&str> = Vec::new();
                    let mut cheie = Vec::new();
                    for (ri, rr) in grila[k..j].iter().enumerate() {
                        if let Some((ci, c)) = rr.iter().enumerate().find(|(_, c)| c.col <= col && col < c.col + c.cs) {
                            cheie.push((ri, if c.purtata { usize::MAX } else { ci }));
                            if !c.text.is_empty() && t.last() != Some(&c.text.as_str()) {
                                t.push(&c.text);
                            }
                        }
                    }
                    let text = t.join(" ");
                    if cols.last().is_some_and(|x| x.1 == cheie && x.0 == text) {
                        continue; // aceeași celulă întinsă peste coloane
                    }
                    cols.push((text, cheie));
                }
                let mut texte: Vec<String> = cols.into_iter().map(|x| x.0).collect();
                while texte.last().is_some_and(|x| x.is_empty()) {
                    texte.pop();
                }
                if !texte.iter().all(|x| x.is_empty()) {
                    let mut linie = texte.join(CELULE);
                    fereste_inceput(&mut linie);
                    iesire.push(linie);
                }
                k = j;
                continue;
            }
        }
        // v4 (M-57, „celula dublată pe rând separat”): un rând doar cu celule `rowspan` (fără altele) nu se mai scrie
        // singur, dacă rândul de sub el are celule proprii: copiile purtate apar acolo
        let proprii: Vec<&Cel> = r.iter().filter(|c| !c.purtata).collect();
        if !proprii.is_empty()
            && proprii.len() == r.len()
            && proprii.iter().all(|c| c.rs > 1)
            && grila.get(k + 1).is_some_and(|u| u.iter().any(|c| !c.purtata) && u.iter().filter(|c| c.purtata).count() >= proprii.len())
        {
            k += 1;
            continue;
        }
        // v4 (M-57, „rândul de stemă: numele lipit de descriere”, „lista spartă în două coloane”): tabelul de așezare
        // iese ca text obișnuit, cu paragrafele celulelor păstrate
        if asezare {
            let texte: Vec<String> = r
                .iter()
                .filter(|c| vizibila(c) && !c.bloc.is_empty())
                .map(|c| c.bloc.clone())
                .collect();
            if !texte.is_empty() {
                iesire.push(texte.join("\n"));
            }
            k += 1;
            continue;
        }
        let mut texte: Vec<String> = r
            .iter()
            .filter(|c| vizibila(c))
            .map(|c| c.text.clone())
            .collect();
        while texte.last().is_some_and(|x| x.is_empty()) {
            texte.pop();
        }
        k += 1;
        if texte.iter().all(|x| x.is_empty()) {
            continue;
        }
        let mut linie = texte.join(CELULE);
        fereste_inceput(&mut linie);
        iesire.push(linie);
    }
    st.randuri_tabel += iesire.len();
    Some(iesire.join("\n"))
}

/// Literele unui text (pentru `SCHELET`).
fn litere(s: &str) -> usize {
    s.chars().filter(|c| c.is_alphabetic()).count()
}

/// Literele numelor de categorii scrise în articol (`[[Categorie:X|…]]`), ca să nu fie numărate drept text.
fn litere_categorii(w: &str) -> usize {
    let m: String = w.chars().flat_map(|c| c.to_lowercase()).collect();
    let mut n = 0;
    for pre in ["[[categorie:", "[[category:"] {
        let mut i = 0;
        while let Some(k) = m[i..].find(pre) {
            let a = i + k + pre.len();
            let z = m[a..].find("]]").map_or(m.len(), |x| a + x);
            let nume = m[a..z].split('|').next().unwrap_or("");
            n += litere(nume);
            i = z.min(m.len());
            if i >= m.len() {
                break;
            }
        }
    }
    n
}

/// Pragul de litere sub care un articol cu un tabel nedesfăcut e `SCHELET`.
pub const PRAG_SCHELET: usize = 300;

/// Etichetele de formule (nota centrului 25 dec 03:41): `<math>`, iar `<chem>` / `<ce>` (formule chimice) la fel.
pub const FORMULE: &[&str] = &["math", "chem", "ce"];

// Semnele puse temporar în locul formulelor (zona privată, în afara celor 128 de semne ferite de `wikitext`), ca pașii
// de după să nu le atingă și ca un rând rămas doar cu o formulă să nu fie luat drept rând de șablon.
const F_GOL_MATH: char = '\u{F0102}';
const F_GOL_CHEM: char = '\u{F0103}';
const F_RAND_A: char = '\u{F0104}';
const F_RAND_Z: char = '\u{F0105}';
const F_BLOC_A: char = '\u{F0106}';
const F_BLOC_Z: char = '\u{F0107}';
const F_RAND_A_CHEM: char = '\u{F0108}';
const F_BLOC_A_CHEM: char = '\u{F0109}';
/// pus înaintea unui gol de formulă care stătea pe rândul ei (doar pentru numărare; dispare la sfârșit)
const F_BLOC_SEMN: char = '\u{F010A}';

/// Formula de la `a` la `dz` stă singură pe rândul ei (înainte doar spații / `:` de indentare, după doar spații și
/// semne de punctuație)?
fn singura_pe_rand(s: &str, a: usize, dz: usize) -> bool {
    let inceput = s[..a].rfind('\n').map_or(0, |k| k + 1);
    let sfarsit = s[dz..].find('\n').map_or(s.len(), |k| dz + k);
    s[inceput..a].chars().all(|c| c.is_whitespace() || c == ':')
        && s[dz..sfarsit].chars().all(|c| c.is_whitespace() || matches!(c, '.' | ',' | ';' | ':'))
}

/// Pasul 3a (înaintea pasului 3 din `wikitext`): formulele `<math>` / `<chem>` / `<ce>` → semnele temporare de mai sus,
/// după felul ales. Una goală sau închisă singură (`<math/>`) dispare; una neînchisă rămâne pentru pasul 3 (ca azi).
fn formule(s: &str, fel: Formule) -> String {
    let m = wikitext::mic(s);
    let b = s.as_bytes();
    let mut o = String::with_capacity(s.len());
    let mut i = 0;
    let mut j = 0;
    while let Some(a) = wikitext::gaseste(&m, b"<", j) {
        let Some(nume) = FORMULE.iter().find(|n| wikitext::e_deschidere(&m, a, n.as_bytes())) else {
            j = a + 1;
            continue;
        };
        let Some((dupa, singur)) = wikitext::capat_eticheta(b, a) else {
            j = a + 1;
            continue;
        };
        if singur {
            o.push_str(&s[i..a]);
            i = dupa;
            j = i;
            continue;
        }
        let Some((z, dz)) = wikitext::inchidere(&m, nume.as_bytes(), dupa) else {
            j = a + 1;
            continue;
        };
        o.push_str(&s[i..a]);
        i = dz;
        j = i;
        let sursa: Vec<&str> = s[dupa..z].split_whitespace().collect();
        if sursa.is_empty() {
            continue;
        }
        let chem = *nume != "math";
        let atribute: String = String::from_utf8_lossy(&m[a..dupa]).replace(['"', '\''], "");
        let bloc = atribute.contains("display=block") || singura_pe_rand(s, a, dz);
        match fel {
            Formule::Gol => {
                if bloc {
                    o.push(F_BLOC_SEMN);
                }
                o.push(if chem { F_GOL_CHEM } else { F_GOL_MATH });
            }
            Formule::Latex => {
                o.push(match (bloc, chem) {
                    (true, false) => F_BLOC_A,
                    (false, false) => F_RAND_A,
                    (true, true) => F_BLOC_A_CHEM,
                    (false, true) => F_RAND_A_CHEM,
                });
                let mut x = sursa.join(" ");
                if chem {
                    x = alloc::format!("\\ce{{{}}}", x);
                }
                wikitext::fereste(&x, &mut o);
                o.push(if bloc { F_BLOC_Z } else { F_RAND_Z });
            }
        }
    }
    o.push_str(&s[i..]);
    o
}

// Semnele temporare ale codului (`--cod pastrat`), tot în zona privată, în afara celor 128 ferite de `wikitext`:
// începutul unui bloc / al unei bucăți în rând (doar pentru numărare; dispar la sfârșit), și `<code>` / `</code>`
// (devin ` la sfârșit; conținutul lui `<code>` e wikitext și trece prin pașii obișnuiți, ca la MediaWiki).
const C_BLOC: char = '\u{F010B}';
const C_RAND: char = '\u{F010C}';
const C_CODE_A: char = '\u{F010D}';
const C_CODE_Z: char = '\u{F010E}';
// la fel, pentru un `<code>` care are ` înăuntru: `` … ``
const C_CODE_A2: char = '\u{F010F}';
const C_CODE_Z2: char = '\u{F0110}';

/// Etichetele de cod luate literă cu literă (`--cod pastrat`).
pub const COD: &[&str] = &["syntaxhighlight", "source", "pre"];

/// Valoarea unui atribut (`lang="latex"`, `lang = latex`), cu litere mici; `None` dacă lipsește.
fn atribut_text(attr: &str, nume: &str) -> Option<String> {
    let m: String = attr.chars().flat_map(|c| c.to_lowercase()).collect();
    let mut de_la = 0;
    while let Some(p) = m[de_la..].find(nume).map(|p| p + de_la) {
        de_la = p + nume.len();
        if p > 0 && m.as_bytes()[p - 1].is_ascii_alphanumeric() {
            continue;
        }
        let r = m[de_la..].trim_start();
        let Some(r) = r.strip_prefix('=') else { continue };
        let r = r.trim_start();
        let v: String = if let Some(q) = r.strip_prefix(['"', '\'']) {
            let g = r.as_bytes()[0] as char;
            q.chars().take_while(|&c| c != g).collect()
        } else {
            r.chars().take_while(|c| !c.is_whitespace() && *c != '/' && *c != '>').collect()
        };
        return Some(String::from(v.trim()));
    }
    None
}

/// Atributul fără valoare (`<syntaxhighlight inline>`).
fn atribut_gol(attr: &str, nume: &str) -> bool {
    let m: String = attr.chars().flat_map(|c| c.to_lowercase()).collect();
    m.split(|c: char| c.is_whitespace() || c == '>' || c == '/').any(|x| x == nume)
}

/// Scrie o bucată de cod: bloc (rând nou, ```lang, liniile neschimbate, ```, rând nou) sau în rând (` … `, rândurile
/// unite cu un spațiu; ``` `` … `` ``` dacă are ` înăuntru). Literele sunt ferite de pașii de după.
fn emite_cod(cod: &str, lang: &str, bloc: bool, o: &mut String) {
    if bloc {
        // rândurile goale (doar spații) de la capete se scot; spațiile din fața primului rând rămân
        let mut r: Vec<&str> = cod.split('\n').collect();
        while r.first().is_some_and(|x| x.trim().is_empty()) {
            r.remove(0);
        }
        while r.last().is_some_and(|x| x.trim().is_empty()) {
            r.pop();
        }
        if r.is_empty() {
            return;
        }
        let corp: Vec<&str> = r.iter().map(|x| x.trim_end()).collect();
        o.push('\n');
        o.push(C_BLOC);
        o.push_str("```");
        wikitext::fereste(lang, o);
        o.push('\n');
        wikitext::fereste(&corp.join("\n"), o);
        o.push_str("\n```\n");
    } else {
        let c: Vec<&str> = cod.split_whitespace().collect();
        if c.is_empty() {
            return;
        }
        let c = c.join(" ");
        let g = if c.contains('`') { "`` " } else { "`" };
        o.push(C_RAND);
        o.push_str(g);
        wikitext::fereste(&c, o);
        o.push_str(&g.chars().rev().collect::<String>());
    }
}

/// Parametrul `code=` (sau `cod=`) al unui șablon (cărțile de LaTeX: `{{LaTeX/LaTeX|code=…}}`, `{{LaTeX/Exemplu|code=…|
/// render=…}}`): valoarea, dacă nu e goală și nu mai are alte șabloane înăuntru (`{{!}}` → `|`, `{{=}}` → `=`).
fn cod_din_sablon(inner: &str) -> Option<String> {
    let p = Parametri::din(inner);
    let v = p.numit("code").or_else(|| p.numit("cod"))?;
    let v = v.replace("{{!}}", "|").replace("{{=}}", "=");
    if v.trim().is_empty() || v.contains("{{") || v.contains("}}") {
        return None;
    }
    Some(v)
}

/// Pasul 0 (`--cod pastrat`, înaintea comentariilor): de la stânga la dreapta, comentariile și `<nowiki>` sunt sărite
/// (rămân pentru pașii lor), iar `<syntaxhighlight>` / `<source>` / `<pre>` devin cod (bloc, sau în rând la
/// `enclose="none"` / `inline`), cu tot ce e înăuntru literă cu literă (la `<pre>` fără etichetele `<nowiki>`);
/// `<code>…</code>` primește semnele temporare. O etichetă neînchisă rămâne pentru pașii de azi.
fn cod_pre(s: &str) -> String {
    let m = wikitext::mic(s);
    let b = s.as_bytes();
    let mut o = String::with_capacity(s.len() + s.len() / 16);
    let mut i = 0;
    let mut j = 0;
    while let Some(a) = wikitext::gaseste(&m, b"<", j) {
        if m[a..].starts_with(b"<!--") {
            j = wikitext::gaseste(&m, b"-->", a + 4).map_or(m.len(), |z| z + 3);
            continue;
        }
        if wikitext::e_deschidere(&m, a, b"nowiki") {
            j = match wikitext::capat_eticheta(b, a) {
                Some((d, true)) => d,
                Some((d, false)) => wikitext::inchidere(&m, b"nowiki", d).map_or(d, |x| x.1),
                None => a + 1,
            };
            continue;
        }
        if wikitext::e_deschidere(&m, a, b"code") {
            if let Some((d, false)) = wikitext::capat_eticheta(b, a) {
                if let Some((z, dz)) = wikitext::inchidere(&m, b"code", d) {
                    if !s[d..z].trim().is_empty() && !s[d..z].contains("\n\n") {
                        // spațiile de la capetele lui `<code>` rămân în afara semnelor (`<code> ls </code>` → ` `ls` `)
                        let x = &s[d..z];
                        let t = x.trim();
                        let st = x.find(t).unwrap_or(0);
                        let dublu = t.contains('`');
                        o.push_str(&s[i..a]);
                        if !o.ends_with(char::is_whitespace) {
                            o.push_str(&x[..st]);
                        }
                        o.push(if dublu { C_CODE_A2 } else { C_CODE_A });
                        o.push_str(t);
                        o.push(if dublu { C_CODE_Z2 } else { C_CODE_Z });
                        if !s[dz..].starts_with(char::is_whitespace) {
                            o.push_str(&x[st + t.len()..]);
                        }
                        i = dz;
                        j = dz;
                        continue;
                    }
                }
            }
            j = a + 1;
            continue;
        }
        let Some(nume) = COD.iter().find(|n| wikitext::e_deschidere(&m, a, n.as_bytes())) else {
            j = a + 1;
            continue;
        };
        let Some((d, singur)) = wikitext::capat_eticheta(b, a) else {
            j = a + 1;
            continue;
        };
        if singur {
            o.push_str(&s[i..a]);
            i = d;
            j = d;
            continue;
        }
        let Some((z, dz)) = wikitext::inchidere(&m, nume.as_bytes(), d) else {
            j = a + 1;
            continue;
        };
        let attr = &s[a + 1 + nume.len()..d - 1];
        let corp = &s[d..z];
        let corp = if *nume == "pre" {
            let mut c = String::from(corp);
            for x in ["<nowiki>", "</nowiki>", "<nowiki/>", "<nowiki />"] {
                c = c.replace(x, "");
            }
            c
        } else {
            String::from(corp)
        };
        let lang = atribut_text(attr, "lang").unwrap_or_default();
        // în rând la `enclose="none"` / `inline`; dar unul pe mai multe rânduri care stă singur pe rândurile lui (paragraf
        // fără alt text) se citește ca bloc
        let rand = *nume != "pre"
            && (atribut_gol(attr, "inline") || atribut_text(attr, "enclose").is_some_and(|v| v == "none"))
            && !(corp.trim().contains('\n') && singura_pe_rand(s, a, dz));
        o.push_str(&s[i..a]);
        emite_cod(&corp, if rand { "" } else { &lang }, !rand, &mut o);
        i = dz;
        j = dz;
    }
    o.push_str(&s[i..]);
    o
}

/// Wikitext → text, desfacerea plină (`../TABELE-SABLOANE.md`), cu formulele ca [`GOL`] (felul implicit, (a)).
pub fn desface_plin(w: &str) -> Desfacut {
    desface_plin_cu(w, Formule::Gol)
}

/// Wikitext → text, desfacerea plină, cu felul de formule ales (`../FORMULE.md`).
pub fn desface_plin_cu(w: &str, fel: Formule) -> Desfacut {
    desface_plin_opt(w, Optiuni { formule: fel, cod: false })
}

/// Wikitext → text, desfacerea plină, cu opțiunile alese (formulele: `../FORMULE.md`; codul: `../COD.md`).
pub fn desface_plin_opt(w: &str, opt: Optiuni) -> Desfacut {
    let fel = opt.formule;
    let mut st = Stare { cod: opt.cod, ..Stare::default() };
    let pre;
    let w0 = if opt.cod {
        pre = cod_pre(w);
        pre.as_str()
    } else {
        w
    };
    let t = wikitext::fara_comentarii(w0);
    let t = wikitext::literal(&t);
    let t = formule(&t, fel);
    let t = wikitext::fara_scoase(&t);
    let t = sabloane_plin(&t, &mut st, 0, false);
    let t = wikitext::fara_legaturi(&t);
    let t = wikitext::fara_externe(&t);
    let t = wikitext::fara_magice(&t);
    let t = wikitext::randuri(&t);
    let t = wikitext::fara_apostrofuri(&t);
    let t = wikitext::fara_html(&t);
    let t = wikitext::entitati(&t);
    let t = wikitext::pune_la_loc(&t);
    let text = wikitext::randuri_goale(&t);
    // un rând rămas doar cu `[…]` (un șablon pe rândul lui, lângă etichete sau formatare) nu e o frază ciuntită
    let singure = text.split('\n').filter(|r| r.trim() == GOL).count();
    let text = if singure > 0 {
        let r: Vec<&str> = text.split('\n').filter(|r| r.trim() != GOL).collect();
        wikitext::randuri_goale(&r.join("\n"))
    } else {
        text
    };
    st.goluri = st.goluri.saturating_sub(singure);
    let goluri_sabloane = text.matches(GOL).count().min(st.goluri);
    // formulele: se numără semnele rămase (cele din șabloanele / tabelele scoase au dispărut cu ele), apoi se pun în text
    let mut formule_math = 0;
    let mut formule_chem = 0;
    let mut formule_bloc = 0;
    let (mut cod_bloc, mut cod_rand) = (0, 0);
    let mut gata = String::with_capacity(text.len());
    for c in text.chars() {
        match c {
            F_GOL_MATH | F_GOL_CHEM => {
                if c == F_GOL_MATH {
                    formule_math += 1;
                    st.nume_goluri.push(String::from("<math>"));
                } else {
                    formule_chem += 1;
                    st.nume_goluri.push(String::from("<chem>"));
                }
                st.goluri_in_tabel.push(false);
                gata.push_str(GOL);
            }
            F_BLOC_SEMN => formule_bloc += 1,
            F_RAND_A | F_BLOC_A | F_RAND_A_CHEM | F_BLOC_A_CHEM => {
                let bloc = c == F_BLOC_A || c == F_BLOC_A_CHEM;
                if c == F_RAND_A_CHEM || c == F_BLOC_A_CHEM {
                    formule_chem += 1;
                } else {
                    formule_math += 1;
                }
                if bloc {
                    formule_bloc += 1;
                }
                gata.push_str(if bloc { "\\[" } else { "\\(" });
            }
            F_RAND_Z => gata.push_str("\\)"),
            F_BLOC_Z => gata.push_str("\\]"),
            C_BLOC => cod_bloc += 1,
            C_RAND => cod_rand += 1,
            C_CODE_A => {
                cod_rand += 1;
                gata.push('`');
            }
            C_CODE_Z => gata.push('`'),
            C_CODE_A2 => {
                cod_rand += 1;
                gata.push_str("`` ");
            }
            C_CODE_Z2 => gata.push_str(" ``"),
            _ => gata.push(c),
        }
    }
    let text = gata;
    let goluri_formule = if fel == Formule::Gol { formule_math + formule_chem } else { 0 };
    let corp = litere(&text).saturating_sub(litere_categorii(w));
    let schelet = st.tabele_complexe > 0 && corp < PRAG_SCHELET;
    Desfacut {
        goluri: goluri_sabloane + goluri_formule,
        goluri_tabel: st.goluri_tabel.min(st.goluri),
        text,
        nume_goluri: st.nume_goluri,
        goluri_in_tabel: st.goluri_in_tabel,
        tabele: st.tabele,
        tabele_complexe: st.tabele_complexe,
        randuri_tabel: st.randuri_tabel,
        sabloane_desfacute: st.sabloane_desfacute,
        schelet,
        formule_math,
        formule_chem,
        formule_bloc,
        cod_bloc,
        cod_rand,
        cod_sabloane: st.cod_sabloane,
    }
}

/// Pentru măsură: literele de text ale desfacerii de azi (forma W2), fără numele categoriilor.
pub fn litere_corp_w2(w: &str) -> usize {
    litere(&wikitext::desface(w)).saturating_sub(litere_categorii(w))
}

/// Pentru măsură: șabloanele de pe nivelul de sus (după pașii 1–3) care stau în mijlocul unui rând de text, cu
/// (numele, rândul, propoziția din rând); și câte tabele are articolul și câte litere au tabelele (brut).
pub struct Masura {
    pub goluri: Vec<(String, usize, usize)>,
    pub tabele: usize,
    pub litere_tabele: usize,
}

pub fn masoara(w: &str) -> Masura {
    let t = wikitext::fara_comentarii(w);
    let t = wikitext::literal(&t);
    let t = wikitext::fara_scoase(&t);
    let mut m = Masura { goluri: Vec::new(), tabele: 0, litere_tabele: 0 };
    for bu in bucati(&t) {
        let x = &t[bu.a..bu.z];
        match bu.fel {
            Fel::Tabel => {
                m.tabele += 1;
                if let Some(r) = tabel(x, &mut Stare::default(), 0) {
                    m.litere_tabele += litere(&wikitext::desface(&r));
                }
            }
            Fel::Sablon => {
                if x.starts_with("{{{") && !x.starts_with("{{{{") || x.contains('\n') {
                    continue;
                }
                if !(text_inainte(&t, bu.a) || text_dupa(&t, bu.z)) {
                    continue;
                }
                let rand = t[..bu.a].matches('\n').count();
                let inceput = t[..bu.a].rfind('\n').map_or(0, |k| k + 1);
                let b = t[inceput..bu.a].as_bytes();
                let prop = (1..b.len()).filter(|&i| matches!(b[i - 1], b'.' | b'!' | b'?') && b[i] == b' ').count();
                m.goluri.push((nume(&x[2..x.len() - 2]), rand, prop));
            }
        }
    }
    m
}

/// Un rând `articole.jsonl` al desfacerii pline: ca `xml_wiki::rand_jsonl`, plus `goluri` (câte [`GOL`]) și `semne`
/// (`["SCHELET"]` sau `[]`), ca cititorii și programele de după să poată alege.
pub fn rand_jsonl_plin(id: &str, titlu: &str, d: &Desfacut) -> String {
    let mut s = crate::xml_wiki::rand_jsonl(id, titlu, &d.text);
    s.truncate(s.len() - 2); // fără `}\n`
    s.push_str(&alloc::format!(", \"goluri\": {}, \"semne\": [{}]}}\n", d.goluri, if d.schelet { "\"SCHELET\"" } else { "" }));
    s
}
