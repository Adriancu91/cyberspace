//! Scoaterea numelor de utilizator din replicile firelor de discuții (runda a șaisprezecea; regulile în `../ANONIM.md`,
//! scrise de noi). Programul nu ghicește nume: pornește de la semnele puse de `discutii` acolo unde arhiva arată un
//! utilizator (o legătură spre pagina lui, un șablon de mențiune, un nume din lista vorbitorilor) și pune fraza la loc,
//! în română, fără nume și fără vreun semn de umplutură.
//!
//! Două semne intră aici (caractere din zona de uz privat a lui Unicode, care nu apar în texte):
//! - [`MARCA`] — un nume pomenit (legătură spre utilizator, nume scris simplu);
//! - [`MARCA_ADRESARE`] — un nume căruia i se vorbește (`@Nume`, `{{ping|Nume}}`, `{{re|Nume}}` …).
//!
//! Ce iese: textul fără semne; unde fraza nu se poate pune la loc, [`SEMN_NUME`] în locul numelui (cititorul îl vede),
//! iar firul primește semnul `NUME`.

use alloc::string::String;
use alloc::vec::Vec;

/// Un nume pomenit.
pub const MARCA: char = '\u{E000}';
/// Un nume căruia i se vorbește (`@`, șabloanele de mențiune).
pub const MARCA_ADRESARE: char = '\u{E001}';
/// Ce rămâne în text unde numele nu se poate scoate fără să strice fraza.
pub const SEMN_NUME: &str = "[NUME]";
/// Cuvântul neutru pus în locul unui nume pomenit în frază (forma articulată, nehotărâtă, genitiv-dativ, plural).
pub const NEUTRU: [&str; 6] =
    ["interlocutorul", "interlocutor", "interlocutorului", "interlocutorii", "interlocutori", "interlocutorilor"];

/// Versiunea regulilor (intră în manifest).
pub const REGULI: &str = "pachet_kronos::anonim v1 (ANONIM.md, reguli scrise de e25-pachete)";

/// Câte nume au fost scoase, pe fiecare regulă (ANONIM.md §2).
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Contori {
    /// (a) adresarea de la începutul replicii / rândului („Nume:”, „@Nume,”).
    pub adresari: u64,
    /// (b) după un salut („Salut, Nume!”, „Mulțumesc Nume.”).
    pub dupa_salut: u64,
    /// (b') „Stimate Nume,” / „Dragă Nume,” — formula întreagă scoasă.
    pub formule: u64,
    /// (c) vocativul din frază („…, Nume.”, „Cred, Nume, că …”), `(Nume)`, `— Nume` la capăt.
    pub vocative: u64,
    /// (d) pomenirea în frază, înlocuită cu un cuvânt neutru („interlocutorul”).
    pub pomeniri: u64,
    /// (f) apoziția („utilizatorul Nume”): numele scos, substantivul rămas.
    pub apozitii: u64,
    /// (g) resturi de semnătură: un rând numai din nume și semne („Nume • Nume”), sau 2+ nume lipite doar cu spații,
    /// paranteze, `•`, `/` („Nume (Nume)”): scoase întregi.
    pub resturi_semnatura: u64,
    /// Din cele de mai sus: grupuri de 2+ nume („Ana și Ion”) puse la plural.
    pub grupuri: u64,
    /// (e) nu s-a putut: [`SEMN_NUME`] rămas în text.
    pub ramase: u64,
}

impl Contori {
    pub fn aduna(&mut self, o: &Contori) {
        self.adresari += o.adresari;
        self.dupa_salut += o.dupa_salut;
        self.formule += o.formule;
        self.vocative += o.vocative;
        self.pomeniri += o.pomeniri;
        self.apozitii += o.apozitii;
        self.resturi_semnatura += o.resturi_semnatura;
        self.grupuri += o.grupuri;
        self.ramase += o.ramase;
    }
    pub fn scoase(&self) -> u64 {
        self.adresari + self.dupa_salut + self.formule + self.vocative + self.pomeniri + self.apozitii + self.resturi_semnatura
    }
}

fn e_marca(c: char) -> bool {
    c == MARCA || c == MARCA_ADRESARE
}

fn mic(s: &str) -> String {
    s.chars().flat_map(|c| c.to_lowercase()).collect()
}

/// Saluturile și mulțumirile după care un nume e vocativ: numele dispare, salutul rămâne.
const SALUTURI: &[&str] = &[
    "salut", "salutare", "salutări", "bună", "buna", "servus", "hello", "hi", "hey", "hei", "ziua", "seara", "dimineața",
    "dimineaţa", "mersi", "merci", "mulțumesc", "mulţumesc", "multumesc", "mulțumim", "mulţumim", "mulțumiri",
    "mulţumiri", "mulțam", "mulțumesc frumos", "thanks", "felicitări", "felicitari", "bravo", "scuze", "pardon", "noroc",
];
/// Mulțumirile: „Mersi, Nume, pentru ajutor!” → „Mersi pentru ajutor!” (fără virgulă după ele).
const MULTUMIRI: &[&str] = &["mersi", "merci", "mulțumesc", "mulţumesc", "multumesc", "mulțumim", "mulţumim", "mulțumiri",
    "mulţumiri", "mulțam", "thanks", "felicitări", "felicitari", "bravo", "scuze", "pardon"];
/// Cuvinte scurte după care numele e vocativ doar dacă urmează un semn („Da, Nume.”, „Ok Nume!”).
const SALUTURI_SLABE: &[&str] = &["da", "nu", "ok", "okay", "pa", "frumos"];
/// Formulele de adresare care cer numele după ele: se scot întregi, cu numele.
const FORMULE: &[&str] = &["stimate", "stimată", "stimata", "stimați", "stimaţi", "dragă", "draga", "dragi", "dragul",
    "iubite", "domnule", "doamnă", "doamna", "domnișoară"];
/// Substantivele după care numele e o apoziție („utilizatorul Nume a scris”): numele dispare, substantivul rămâne.
const APOZITIE: &[&str] = &["utilizatorul", "utilizatoarea", "utilizatorului", "utilizatoarei", "userul", "userului",
    "colegul", "colega", "colegului", "colegei", "domnul", "doamna", "domnului", "doamnei", "dl", "d-l", "d-le", "d-lui",
    "d-na", "d-nei", "dna", "domnule", "doamnă", "administratorul", "administratorului", "adminul", "prietenul",
    "prietenului", "autorul", "autorului", "editorul", "editorului", "contribuitorul", "contribuitorului", "ip-ul", "ip-ului",
    "contul", "contului", "robotul", "robotului", "botul", "botului", "d-ul", "dl.", "dlui", "d-nul", "domn", "doamnă"];
/// Prepozițiile după care substantivul stă nearticulat („pentru interlocutor”).
const PREP_NEARTICULAT: &[&str] = &["pentru", "despre", "către", "catre", "la", "pe", "de", "din", "prin", "în", "in",
    "spre", "fără", "fara", "după", "dupa", "între", "intre", "contra", "asupra", "sub", "peste"];

/// Un grup de nume: semnele de la `a` la `b` (octeți, `b` după ultimul semn), câte nume, dacă unul e adresare.
struct Grup {
    a: usize,
    b: usize,
    cate: usize,
    adresare: bool,
}

/// Grupurile de semne dintr-un rând: semne despărțite doar de „, ”, „ și ”, „ sau ”, „ ori ”, „/”, „ / ”.
fn grupuri(r: &str) -> Vec<Grup> {
    const LEG: &[&str] = &[", ", ",", " și ", " şi ", " si ", " sau ", " ori ", " / ", "/", " și lui ", " şi lui ", " si lui "];
    let mut v = Vec::new();
    let mut i = 0;
    while i < r.len() {
        let c = r[i..].chars().next().unwrap();
        if !e_marca(c) {
            i += c.len_utf8();
            continue;
        }
        let a = i;
        let mut b = i + c.len_utf8();
        let mut cate = 1;
        let mut adresare = c == MARCA_ADRESARE;
        'ext: loop {
            for l in LEG {
                if r[b..].starts_with(l) {
                    if let Some(d) = r[b + l.len()..].chars().next() {
                        if e_marca(d) {
                            adresare |= d == MARCA_ADRESARE;
                            b += l.len() + d.len_utf8();
                            cate += 1;
                            continue 'ext;
                        }
                    }
                }
            }
            break;
        }
        v.push(Grup { a, b, cate, adresare });
        i = b;
    }
    v
}

/// Ultimul cuvânt din `s` (litere), cu poziția lui.
fn ultimul_cuvant(s: &str) -> Option<(usize, &str)> {
    let t = s.trim_end();
    let z = t.len();
    let mut a = t.char_indices().rev().take_while(|(_, c)| c.is_alphabetic() || *c == '-').last().map(|(i, _)| i)?;
    while t[a..].starts_with('-') {
        a += 1;
    }
    if a >= z {
        return None;
    }
    Some((a, &t[a..z]))
}

fn sfarsit_de_propozitie(s: &str) -> bool {
    let t = s.trim_end();
    t.is_empty() || t.ends_with(['.', '!', '?', '\n', ':']) || t.ends_with("...") || t.ends_with('…')
}

fn cu_majuscula(s: &str) -> String {
    let mut c = s.chars();
    match c.next() {
        Some(p) => p.to_uppercase().chain(c).collect(),
        None => String::new(),
    }
}

/// Pune majusculă primei litere din `s` (sărind spațiile și semnele de deschidere).
fn majuscula_la_inceput(s: &str) -> String {
    let p = s.char_indices().find(|(_, c)| c.is_alphanumeric()).map(|(i, _)| i);
    match p {
        Some(p) if !s[..p].chars().any(|c| c.is_alphanumeric()) => {
            let mut o = String::from(&s[..p]);
            o.push_str(&cu_majuscula(&s[p..]));
            o
        }
        _ => String::from(s),
    }
}

/// Lipește `stanga` de `dreapta` cu un singur spațiu între ele (dacă e nevoie).
fn lipeste(stanga: &str, dreapta: &str) -> String {
    let st = stanga.trim_end_matches(' ');
    let dr = dreapta.trim_start_matches(' ');
    let mut o = String::from(st);
    let fara_spatiu = st.is_empty() || st.ends_with(['\n', '(', '„', '"', '«']) || st.ends_with(char::is_whitespace) || dr.is_empty()
        || dr.starts_with([',', '.', '!', '?', ';', ':', ')', '”', '»', '\n']);
    if !fara_spatiu {
        o.push(' ');
    }
    o.push_str(dr);
    o
}

/// Despărțitorii dintre numele unei semnături rămase („Nume (Nume)”, „Nume • Nume”, „Nume / Nume”).
fn despartitor_semnatura(d: &str) -> bool {
    !d.contains('\n') && d.chars().all(|c| " \t\u{a0}•·/|()[]-–—~:".contains(c))
        && ![", ", ",", " / ", "/"].contains(&d)
}

/// (g) Șirurile de 2+ semne lipite doar prin [`despartitor_semnatura`]: scoase cu tot cu despărțitori.
fn fara_resturi_semnatura(r: &str, k: &mut Contori) -> String {
    let poz: Vec<(usize, usize)> = r.char_indices().filter(|(_, c)| e_marca(*c)).map(|(i, c)| (i, i + c.len_utf8())).collect();
    let mut o = String::with_capacity(r.len());
    let mut de_la = 0;
    let mut i = 0;
    while i < poz.len() {
        let mut j = i;
        while j + 1 < poz.len() && despartitor_semnatura(&r[poz[j].1..poz[j + 1].0]) {
            j += 1;
        }
        if j > i {
            k.resturi_semnatura += (j - i + 1) as u64;
            o.push_str(&r[de_la..poz[i].0]);
            // și parantezele / semnele lipite la capăt („… (Nume)” → „…”)
            let mut z = poz[j].1;
            while let Some(c) = r[z..].chars().next() {
                if ")]•·|/ ".contains(c) {
                    z += c.len_utf8();
                } else {
                    break;
                }
            }
            while o.ends_with(['(', '[', ' ', '•', '/', '-', '—', '–', '~']) {
                o.pop();
            }
            if !o.is_empty() && z < r.len() && !o.ends_with(char::is_whitespace) {
                o.push(' ');
            }
            de_la = z;
        }
        i = j + 1;
    }
    o.push_str(&r[de_la..]);
    o
}

/// Un rând: semnele scoase după reguli.
fn rand(r: &str, k: &mut Contori) -> String {
    // (g) un rând numai din nume și semne („Nume •”, „# Nume”): iese întreg
    if !r.chars().any(|c| c.is_alphanumeric()) {
        k.resturi_semnatura += r.chars().filter(|c| e_marca(*c)).count() as u64;
        return String::new();
    }
    let r = &fara_resturi_semnatura(r, k);
    if !r.chars().any(|c| c.is_alphanumeric()) {
        return String::new();
    }
    let mut s = String::from(r);
    // de la dreapta la stânga, ca pozițiile grupurilor din stânga să rămână bune
    loop {
        let g = grupuri(&s);
        let Some(g) = g.last() else { break };
        let (st, dr) = (&s[..g.a], &s[g.b..]);
        let plural = g.cate >= 2;
        if plural {
            k.grupuri += 1;
        }
        // (e) lipit de o literă sau de o cratimă cu literă („Nume-ul”, „Nume-a”): nu se poate
        let lipit_dr = dr.chars().next().is_some_and(|c| c.is_alphanumeric() || c == '_')
            || (dr.starts_with(['-', '\'']) && dr[1..].chars().next().is_some_and(|c| c.is_alphabetic()));
        // într-o adresă de pagină („…&target=Nume&…”, „http://…/Nume”): nu se poate
        let jeton_st = &st[st.char_indices().rev().find(|(_, c)| c.is_whitespace()).map(|(x, c)| x + c.len_utf8()).unwrap_or(0)..];
        let jeton_dr = &dr[..dr.find(char::is_whitespace).unwrap_or(dr.len())];
        let in_adresa = ["://", "index.php", "www.", "&", "%", "="].iter().any(|x| jeton_st.contains(x))
            || (jeton_dr.contains('&') || jeton_dr.contains("%2") || jeton_dr.starts_with('/')) && !jeton_dr.starts_with("/ ");
        let lipit_st = in_adresa || st.chars().last().is_some_and(|c| c.is_alphanumeric() || c == '_');
        if lipit_dr || lipit_st {
            // doar semnul lipit devine [`SEMN_NUME`]; celelalte din grup se judecă la rândul lor
            let (a, b) = if lipit_dr && g.cate > 1 {
                let u = s[g.a..g.b].char_indices().rev().find(|(_, c)| e_marca(*c)).map(|(i, _)| g.a + i).unwrap();
                (u, g.b)
            } else if lipit_st && g.cate > 1 {
                let c0 = s[g.a..].chars().next().unwrap();
                (g.a, g.a + c0.len_utf8())
            } else {
                (g.a, g.b)
            };
            k.ramase += 1;
            s = alloc::format!("{}{}{}", &s[..a], SEMN_NUME, &s[b..]);
            continue;
        }
        // „@ Nume” (cu spațiu după `@`): adresare
        if st.trim_end_matches(' ').ends_with('@') {
            let fara = String::from(st.trim_end_matches(' ').trim_end_matches('@'));
            let rest = alloc::format!("{}{}", MARCA_ADRESARE, &s[g.a + s[g.a..].chars().next().unwrap().len_utf8()..]);
            s = alloc::format!("{}{}", fara, rest);
            continue;
        }
        let st_t = st.trim_end_matches(' ');
        let dr_t = dr.trim_start_matches(' ');
        let punct_dr = dr_t.starts_with([':', ',', '!', '—', '–', '.', ';', '?']) || dr_t.starts_with(" -");
        let dr_gol = dr_t.trim().is_empty();
        // urmează o propoziție nouă, fără semn („Ion Oare cine e…”, „Dragă Ion Îți mulțumesc”)
        let dr_majuscula = dr.starts_with(' ') && dr_t.chars().next().is_some_and(|c| c.is_uppercase());
        // (a) adresarea: la începutul rândului (după prefixele scoase deja), urmată de semn sau anunțată cu `@` / ping
        if st_t.trim_start_matches(['*', '#', ':', ' ', '\t', '(', '[', '„', '"', '«']).is_empty() && (punct_dr || g.adresare || dr_gol || dr_majuscula) {
            k.adresari += g.cate as u64;
            let rest = dr_t.trim_start_matches([':', ',', '!', '—', '–', '-', '.', ';', ' ']);
            s = alloc::format!("{}{}", st, majuscula_la_inceput(rest));
            continue;
        }
        // (b') „Stimate Nume,” / „Dragă Nume,”: formula cu tot cu nume
        if let Some((p, w)) = ultimul_cuvant(st_t) {
            let wm = mic(w);
            if FORMULE.contains(&wm.as_str()) && st_t.len() == p + w.len() && (dr_t.starts_with([',', '!', ':']) || dr_majuscula) {
                let inainte = &st[..p];
                if sfarsit_de_propozitie(inainte) || inainte.trim_end().ends_with(',') {
                    k.formule += g.cate as u64;
                    let rest = dr_t.trim_start_matches([',', '!', ':', ' ']);
                    let rest = if sfarsit_de_propozitie(inainte) { majuscula_la_inceput(rest) } else { String::from(rest) };
                    s = lipeste(inainte, &rest);
                    continue;
                }
            }
        }
        {
            // (b) după un salut: numele dispare (cu virgula dintre salut și nume), salutul rămâne
            let fara_virgula = st_t.trim_end_matches(',').trim_end();
            if let Some((p2, w2)) = ultimul_cuvant(fara_virgula) {
                let w2m = mic(w2);
                let tare = SALUTURI.contains(&w2m.as_str());
                let slab = SALUTURI_SLABE.contains(&w2m.as_str()) && (punct_dr || dr_gol || g.adresare);
                if (tare || slab) && fara_virgula.len() == p2 + w2.len() {
                    k.dupa_salut += g.cate as u64;
                    let dr2 = if dr_t.starts_with(',') && !st_t.ends_with(',') { dr_t } else { dr_t.trim_start_matches(',') };
                    let multumire = MULTUMIRI.contains(&w2m.as_str());
                    let dr2 = if st_t.ends_with(',') && !multumire && !dr2.trim_start().starts_with([',', '.', '!', '?']) && !dr2.trim().is_empty() {
                        alloc::format!(",{}", if dr2.starts_with(' ') { String::from(dr2) } else { alloc::format!(" {}", dr2) })
                    } else {
                        String::from(dr2)
                    };
                    s = lipeste(fara_virgula, &dr2);
                    continue;
                }
            }
        }
        // (f) apoziția: „utilizatorul Nume a scris” → „utilizatorul a scris”
        if let Some((p, w)) = ultimul_cuvant(st_t.trim_end_matches('.')) {
            if APOZITIE.contains(&mic(w).as_str()) && st_t.trim_end_matches('.').len() == p + w.len() {
                k.apozitii += g.cate as u64;
                s = lipeste(st_t, dr);
                continue;
            }
        }
        // (c) vocativul: „…, Nume.” / „…, Nume, …” / „(Nume)” / „— Nume” la capăt / o adresare în frază
        if st_t.ends_with(',') && (punct_dr || dr_gol) {
            k.vocative += g.cate as u64;
            let fara = st_t.trim_end_matches(',');
            let dr2 = dr_t.strip_prefix(',').unwrap_or(dr_t);
            s = lipeste(fara, dr2);
            continue;
        }
        if st_t.ends_with('(') && dr_t.starts_with(')') {
            k.vocative += g.cate as u64;
            s = lipeste(st_t.trim_end_matches('('), &dr_t[1..]);
            continue;
        }
        if (st_t.ends_with(['—', '–', '-', '~']) || st_t.ends_with("--")) && dr_gol {
            k.vocative += g.cate as u64;
            s = alloc::format!("{}{}", st_t.trim_end_matches(['—', '–', '-', '~', ' ']), dr);
            continue;
        }
        if g.adresare {
            // o adresare cu `@` / ping în mijlocul frazei: numele dispare
            k.vocative += g.cate as u64;
            let dr2 = if st_t.ends_with(',') || sfarsit_de_propozitie(st_t) { dr_t.trim_start_matches([',', ':']) } else { dr_t };
            let dr2 = if sfarsit_de_propozitie(st_t) { majuscula_la_inceput(dr2) } else { String::from(dr2) };
            s = lipeste(st_t, &dr2);
            continue;
        }
        // (d) pomenirea în frază: un cuvânt neutru, în forma cerută de ce stă înainte
        k.pomeniri += g.cate as u64;
        let (mut inainte, mut cuv) = (String::from(st), if plural { NEUTRU[3] } else { NEUTRU[0] });
        let mut majuscula = sfarsit_de_propozitie(st_t);
        if let Some((p, w)) = ultimul_cuvant(st_t) {
            let wm = mic(w);
            if st_t.len() == p + w.len() {
                if wm == "lui" {
                    majuscula = w.starts_with('L');
                    inainte = String::from(&st[..p]);
                    cuv = if plural { NEUTRU[5] } else { NEUTRU[2] };
                } else if PREP_NEARTICULAT.contains(&wm.as_str()) {
                    cuv = if plural { NEUTRU[4] } else { NEUTRU[1] };
                }
            }
        }
        let cuv = if majuscula { cu_majuscula(cuv) } else { String::from(cuv) };
        let st2 = lipeste(&inainte, &cuv);
        s = alloc::format!("{}{}", st2, if dr.starts_with(|c: char| c.is_alphanumeric()) { alloc::format!(" {}", dr) } else { String::from(dr) });
    }
    s
}

/// Textul unei replici, cu semnele [`MARCA`] / [`MARCA_ADRESARE`] puse de `discutii`: fără nume. Întoarce textul și
/// contorii; `contori.ramase > 0` înseamnă că textul are [`SEMN_NUME`].
pub fn anonimizeaza(t: &str) -> (String, Contori) {
    let mut k = Contori::default();
    let mut o = String::with_capacity(t.len());
    for (i, r) in t.split('\n').enumerate() {
        if i > 0 {
            o.push('\n');
        }
        if r.contains([MARCA, MARCA_ADRESARE]) {
            let x = rand(r, &mut k);
            // spațiile dublate de scoateri și spațiul dinaintea semnelor de punctuație
            let mut y = String::with_capacity(x.len());
            for c in x.trim().chars() {
                if c == ' ' && y.ends_with(' ') {
                    continue;
                }
                if [',', '.', '!', '?', ';', ':', ')'].contains(&c) && y.ends_with(' ') && !y.ends_with(" ...") {
                    y.pop();
                }
                y.push(c);
            }
            o.push_str(&y);
        } else {
            o.push_str(r);
        }
    }
    // rândurile rămase goale după scoatere
    let mut z = String::with_capacity(o.len());
    for r in o.split('\n') {
        if r.trim().is_empty() {
            if !z.is_empty() && !z.ends_with("\n\n") {
                z.push('\n');
            }
            continue;
        }
        if !z.is_empty() && !z.ends_with('\n') {
            z.push('\n');
        }
        z.push_str(r);
    }
    (String::from(z.trim_end()), k)
}

/// Bucățile unui nume de vorbitor care pot apărea singure în text („Andrei” din „Andrei Ionescu”): cuvintele de cel
/// puțin 4 litere, cu literă mare, numai din litere.
pub fn parti_nume(n: &str) -> Vec<String> {
    let c: Vec<&str> = n.split([' ', '_', '.']).filter(|x| !x.is_empty()).collect();
    if c.len() < 2 {
        return Vec::new();
    }
    c.into_iter()
        .filter(|w| w.chars().count() >= 4 && w.chars().next().is_some_and(|x| x.is_uppercase()) && w.chars().all(|x| x.is_alphabetic()))
        .map(String::from)
        .collect()
}
