//! „Doar ce s-a schimbat” (runda 18, partea a doua, `../RAMASE.md` §5): pentru un text citit deja (forma veche) și
//! același text desfăcut din nou (`desface --plin`), frazele **noi sau schimbate**, cu o frază de context înainte și după,
//! ca cititorul să citească doar atât și să spună dacă verdictul vechi rămâne.
//!
//! Pașii, toți scriși de noi:
//! 1. amândouă textele trec prin aceeași curățare ca la `wiki_nou` (`strip` + `normalizeaza`), ca o deosebire venită doar
//!    din curățare să nu apară ca schimbare;
//! 2. textul se desparte în **fraze** ([`desparte`]): un rând de tabel (cu ` | `) e o frază; un rând de text se taie după
//!    `.` / `!` / `?` / `…` urmate de spațiu și de o literă mare, o cifră sau o ghilimea, afară de prescurtările din
//!    [`PRESCURTARI`] și de inițiale („I. L. Caragiale”);
//! 3. cel mai lung șir comun de fraze ([`lcs`], pe biți, ca în algoritmul public al lui Allison și Dix / Hyyrö); tot ce e
//!    în afara lui e „nou” (în textul nou) sau „scos” (doar în cel vechi);
//! 4. în fiecare bucată dintre două fraze comune, o frază nouă care are cel puțin jumătate din cuvintele unei fraze scoase
//!    e „schimbată” (perechea lor); în ea, fiecare șir de cuvinte adăugat (care nu e doar `[…]`) e o **valoare pusă**.
//!
//! Fără `std`, fără dependențe.

use alloc::collections::BTreeMap;
use alloc::string::String;
use alloc::vec;
use alloc::vec::Vec;

use crate::curatare::normalizeaza;
use crate::plin::{CELULE, GOL};
use crate::text_py::strip;

/// Ce scrie programul `fraze_noi` în sumar.
pub const REGULI: &str = "pachet_kronos::fraze v1 (RAMASE.md §5, reguli scrise de e25-pachete)";

/// Cuvintele după care un punct nu încheie fraza (scrise cu literă mică, fără punct).
pub const PRESCURTARI: &[&str] = &[
    "nr", "ex", "dl", "dna", "dră", "dr", "prof", "conf", "lect", "ing", "st", "sf", "sfânt", "art", "alin", "lit", "pag",
    "p", "pp", "vol", "cap", "cca", "aprox", "str", "bd", "bld", "jud", "mun", "com", "sat", "gen", "lt", "col", "cpt",
    "mr", "mrs", "sec", "id", "ibid", "cf", "vs", "lat", "gr", "engl", "fr", "germ", "it", "rus", "magh", "pl", "sg",
    "ed", "trad", "coord", "înv", "reg", "pop", "fam", "ord", "subord", "sp", "var", "nom", "syn", "hr", "e.n", "î.e.n",
    "î.hr", "d.hr", "a.c", "lb", "max", "min", "ș.a", "s.a", "sk", "ș.u", "km", "mil", "mld", "tel", "fig", "tab",
];

/// O frază din text.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Fraza {
    pub text: String,
    /// rând venit dintr-un tabel (celulele despărțite de ` | `)
    pub tabel: bool,
    /// începe un rând nou în text (pentru afișare)
    pub rand_nou: bool,
}

fn e_mare(c: char) -> bool {
    c.is_uppercase() || c.is_ascii_digit() || matches!(c, '„' | '"' | '«' | '“' | '(' | '[' | '\'' | '‘' | '—' | '–' | '-')
}

/// Cuvântul (fără punct) dinaintea poziției `fin` (exclusiv), cu literă mică.
fn cuvant_inainte(r: &[char], fin: usize) -> String {
    let mut i = fin;
    while i > 0 && !r[i - 1].is_whitespace() && !matches!(r[i - 1], '(' | '„' | '"' | '«') {
        i -= 1;
    }
    r[i..fin].iter().flat_map(|c| c.to_lowercase()).collect()
}

/// Fraza se încheie la `r[k]` (un semn de încheiere)?
fn se_incheie(r: &[char], k: usize) -> Option<usize> {
    // semnele de încheiere și ce le urmează (ghilimele, paranteze de închidere)
    let mut j = k + 1;
    while j < r.len() && matches!(r[j], '.' | '!' | '?' | '…') {
        j += 1;
    }
    while j < r.len() && matches!(r[j], '"' | '”' | '»' | ')' | '\'' | '’' | ']') {
        j += 1;
    }
    if j >= r.len() || !r[j].is_whitespace() {
        return None;
    }
    let mut u = j;
    while u < r.len() && r[u].is_whitespace() {
        u += 1;
    }
    if u >= r.len() || !e_mare(r[u]) {
        return None;
    }
    if r[k] == '.' {
        let c = cuvant_inainte(r, k);
        // inițială („I.”, „C.A.”) sau prescurtare
        let fara: Vec<char> = c.chars().filter(|&x| x != '.').collect();
        if fara.len() == 1 && fara[0].is_alphabetic() {
            return None;
        }
        if PRESCURTARI.contains(&c.as_str()) {
            return None;
        }
        // „d.Hr.”, „î.e.n.” scrise cu majuscule
        let c2: String = c.chars().collect();
        if c2.contains('.') && c2.chars().filter(|x| x.is_alphabetic()).count() <= 4 {
            return None;
        }
    }
    Some(j)
}

/// Desparte un text (deja curățat) în fraze, în ordine.
pub fn desparte(text: &str) -> Vec<Fraza> {
    let mut v = Vec::new();
    for rand in text.split('\n') {
        let rand = rand.trim();
        if rand.is_empty() {
            continue;
        }
        if rand.contains(CELULE) {
            v.push(Fraza { text: String::from(rand), tabel: true, rand_nou: true });
            continue;
        }
        let r: Vec<char> = rand.chars().collect();
        let mut st = 0usize;
        let mut prima = true;
        let mut k = 0usize;
        while k < r.len() {
            if matches!(r[k], '.' | '!' | '?' | '…') {
                if let Some(j) = se_incheie(&r, k) {
                    let f: String = r[st..j].iter().collect();
                    let f = String::from(f.trim());
                    if !f.is_empty() {
                        v.push(Fraza { text: f, tabel: false, rand_nou: prima });
                        prima = false;
                    }
                    st = j;
                    k = j;
                    continue;
                }
            }
            k += 1;
        }
        let f: String = r[st..].iter().collect();
        let f = String::from(f.trim());
        if !f.is_empty() {
            v.push(Fraza { text: f, tabel: false, rand_nou: prima });
        }
    }
    v
}

/// Cuvintele unui text (despărțite de spații), ca `len(text.split())`.
pub fn cuvinte(s: &str) -> usize {
    s.split_whitespace().count()
}

/// Cel mai lung șir comun dintre `a` și `b` (numere de simbol): perechile `(i, j)` cu `a[i] == b[j]`, în ordine.
/// Pe biți (o linie de `a.len()` biți pentru fiecare element al lui `b`), ca algoritmul public Allison–Dix / Hyyrö;
/// memoria e `b.len() × a.len() / 8` octeți. Dacă ar trece de `max_octeti`, se întoarce `None`.
pub fn lcs(a: &[u32], b: &[u32], max_octeti: usize) -> Option<Vec<(usize, usize)>> {
    let n = a.len();
    let m = b.len();
    if n == 0 || m == 0 {
        return Some(Vec::new());
    }
    let w = (n + 63) / 64;
    if w.saturating_mul(m).saturating_mul(8) > max_octeti {
        return None;
    }
    // potrivirile fiecărui simbol din a
    let mut potr: BTreeMap<u32, Vec<u64>> = BTreeMap::new();
    for (i, &s) in a.iter().enumerate() {
        potr.entry(s).or_insert_with(|| vec![0u64; w])[i / 64] |= 1u64 << (i % 64);
    }
    let gol = vec![0u64; w];
    // V: bitul i = 1 înseamnă „nicio creștere la i”; începe cu toți 1
    let mut linii: Vec<u64> = Vec::with_capacity(w * (m + 1));
    let mut v = vec![!0u64; w];
    if n % 64 != 0 {
        v[w - 1] = (1u64 << (n % 64)) - 1;
    }
    let masca_sus = v[w - 1];
    linii.extend_from_slice(&v);
    for &s in b {
        let mm = potr.get(&s).unwrap_or(&gol);
        // V' = (V + (V & M)) | (V & !M), cu transport între cuvinte
        let mut transport = 0u64;
        for t in 0..w {
            let u = v[t] & mm[t];
            let (s1, c1) = v[t].overflowing_add(u);
            let (s2, c2) = s1.overflowing_add(transport);
            transport = (c1 as u64) | (c2 as u64);
            v[t] = s2 | (v[t] & !mm[t]);
        }
        v[w - 1] &= masca_sus;
        linii.extend_from_slice(&v);
    }
    // L[j][i] = zerourile din primii i biți ai liniei j
    let lung = |j: usize, i: usize| -> usize {
        let l = &linii[j * w..(j + 1) * w];
        let mut z = 0usize;
        let plin = i / 64;
        for t in 0..plin {
            z += (!l[t]).count_ones() as usize;
        }
        if i % 64 != 0 {
            let m = (1u64 << (i % 64)) - 1;
            z += ((!l[plin]) & m).count_ones() as usize;
        }
        z
    };
    let mut rez = Vec::new();
    let (mut i, mut j) = (n, m);
    let mut l_ij = lung(j, i);
    while i > 0 && j > 0 && l_ij > 0 {
        if a[i - 1] == b[j - 1] {
            let d = lung(j - 1, i - 1);
            if d + 1 == l_ij {
                rez.push((i - 1, j - 1));
                i -= 1;
                j -= 1;
                l_ij = d;
                continue;
            }
        }
        let sus = lung(j - 1, i);
        if sus == l_ij {
            j -= 1;
        } else {
            i -= 1;
            l_ij = lung(j, i);
        }
    }
    rez.reverse();
    Some(rez)
}

/// Când tabelul pe biți ar fi prea mare: potrivire lacomă în ordine (fiecare frază nouă caută prima apariție a ei în
/// textul vechi după ultima potrivire, dar nu mai departe de `fereastra` fraze).
fn lacom(a: &[u32], b: &[u32], fereastra: usize) -> Vec<(usize, usize)> {
    let mut unde: BTreeMap<u32, Vec<usize>> = BTreeMap::new();
    for (i, &s) in a.iter().enumerate() {
        unde.entry(s).or_default().push(i);
    }
    let mut rez = Vec::new();
    let mut dupa = 0usize;
    for (j, s) in b.iter().enumerate() {
        if let Some(l) = unde.get(s) {
            let p = l.partition_point(|&x| x < dupa);
            if p < l.len() && l[p] - dupa <= fereastra {
                rez.push((l[p], j));
                dupa = l[p] + 1;
            }
        }
    }
    rez
}

/// Felul unei fraze în textul de citit.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Semn {
    /// frază comună, arătată ca context
    Context,
    /// frază nouă (`+`)
    Noua,
    /// frază schimbată (`~`): are o pereche scoasă din textul vechi
    Schimbata,
    /// frază scoasă (`-`): era doar în textul vechi
    Scoasa,
    /// fraze comune sărite (`…`)
    Sarit,
}

impl Semn {
    pub fn semn(self) -> &'static str {
        match self {
            Semn::Context => " ",
            Semn::Noua => "+",
            Semn::Schimbata => "~",
            Semn::Scoasa => "-",
            Semn::Sarit => "…",
        }
    }
}

/// Numărătorile unui text.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Numaratori {
    pub fraze_vechi: usize,
    pub fraze_noi_tot: usize,
    /// fraze noi (fără pereche), dintre care din tabele
    pub noi: usize,
    pub noi_din_tabel: usize,
    /// fraze schimbate și valorile puse în ele
    pub schimbate: usize,
    pub valori_puse: usize,
    /// fraze doar în textul vechi
    pub scoase: usize,
    /// `[…]` în frazele noi / schimbate și în tot textul nou
    pub goluri_aratate: usize,
    pub goluri_text: usize,
    /// cuvintele de citit (tot ce e arătat, cu contextul) și ale textului nou întreg
    pub cuvinte_de_citit: usize,
    pub cuvinte_text: usize,
    /// s-a folosit potrivirea lacomă (text prea lung pentru tabelul pe biți)
    pub lacom: bool,
}

/// Rezultatul pentru un text: rândurile de citit (semnul și fraza) și numărătorile.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Diferente {
    pub randuri: Vec<(Semn, String)>,
    pub n: Numaratori,
}

fn simboluri<'a>(v: &'a [Fraza], harta: &mut BTreeMap<&'a str, u32>) -> Vec<u32> {
    v.iter()
        .map(|f| {
            let k = harta.len() as u32;
            *harta.entry(f.text.as_str()).or_insert(k)
        })
        .collect()
}

fn cuvinte_mici(s: &str) -> Vec<String> {
    s.split_whitespace().map(|w| w.chars().filter(|c| c.is_alphanumeric()).flat_map(|c| c.to_lowercase()).collect::<String>())
        .filter(|w| !w.is_empty())
        .collect()
}

/// Câte din cuvintele lui `vechi` sunt în `nou` (ca mulțime cu repetiții), din câte.
fn acoperire(vechi: &[String], nou: &[String]) -> (usize, usize) {
    let mut m: BTreeMap<&str, usize> = BTreeMap::new();
    for w in nou {
        *m.entry(w.as_str()).or_default() += 1;
    }
    let mut c = 0;
    for w in vechi {
        if let Some(x) = m.get_mut(w.as_str()) {
            if *x > 0 {
                *x -= 1;
                c += 1;
            }
        }
    }
    (c, vechi.len())
}

/// Câte șiruri de cuvinte are `nou` în plus față de `vechi` (cuvintele întregi, cu semne), fără șirurile care sunt
/// doar `[…]`.
pub fn valori_puse(vechi: &str, nou: &str) -> usize {
    let a: Vec<&str> = vechi.split_whitespace().collect();
    let b: Vec<&str> = nou.split_whitespace().collect();
    fn cheie<'x>(x: &'x str) -> &'x str {
        // cuvântul fără semnele de la capete, ca „15.904,8” să se potrivească și cu „15.904,8,”
        let t = x.trim_matches(|c: char| !c.is_alphanumeric() && c != '…');
        if t.is_empty() { x } else { t }
    }
    let mut h: BTreeMap<&str, u32> = BTreeMap::new();
    let mut sa = Vec::with_capacity(a.len());
    for x in &a {
        let k = h.len() as u32;
        sa.push(*h.entry(cheie(x)).or_insert(k));
    }
    let mut sb = Vec::with_capacity(b.len());
    for x in &b {
        let k = h.len() as u32;
        sb.push(*h.entry(cheie(x)).or_insert(k));
    }
    let comun = lcs(&sa, &sb, 1 << 24).unwrap_or_else(|| lacom(&sa, &sb, usize::MAX));
    let mut in_comun = vec![false; b.len()];
    for &(_, j) in &comun {
        in_comun[j] = true;
    }
    let mut n = 0;
    let mut j = 0;
    while j < b.len() {
        if in_comun[j] {
            j += 1;
            continue;
        }
        let st = j;
        while j < b.len() && !in_comun[j] {
            j += 1;
        }
        let doar_gol = b[st..j].iter().all(|w| w.trim_matches(|c: char| !c.is_alphanumeric() && c != '…') == "…"
            || w.contains(GOL) && w.chars().filter(|c| c.is_alphanumeric()).count() == 0);
        if !doar_gol {
            n += 1;
        }
    }
    n
}

/// Curățarea comună (ca la `wiki_nou`).
pub fn curata(text: &str) -> String {
    normalizeaza(strip(text)).0
}

/// Frazele noi sau schimbate din `nou` față de `vechi`, cu `context` fraze comune înainte și după fiecare bucată.
/// Textele se curăță aici ([`curata`]).
pub fn diferente(vechi: &str, nou: &str, context: usize) -> Diferente {
    let fv = desparte(&curata(vechi));
    let fnn = desparte(&curata(nou));
    let mut harta = BTreeMap::new();
    let sa = simboluri(&fv, &mut harta);
    let sb = simboluri(&fnn, &mut harta);
    // capetele comune întâi (de cele mai multe ori aproape tot textul), apoi tabelul pe biți pe mijloc
    let mut pre = 0;
    while pre < sa.len() && pre < sb.len() && sa[pre] == sb[pre] {
        pre += 1;
    }
    let mut suf = 0;
    while suf < sa.len() - pre && suf < sb.len() - pre && sa[sa.len() - 1 - suf] == sb[sb.len() - 1 - suf] {
        suf += 1;
    }
    let mut n = Numaratori { fraze_vechi: fv.len(), fraze_noi_tot: fnn.len(), ..Default::default() };
    let ma = &sa[pre..sa.len() - suf];
    let mb = &sb[pre..sb.len() - suf];
    let mijloc = match lcs(ma, mb, 256 << 20) {
        Some(x) => x,
        None => {
            n.lacom = true;
            lacom(ma, mb, 2_000)
        }
    };
    let mut perechi: Vec<(usize, usize)> = (0..pre).map(|i| (i, i)).collect();
    perechi.extend(mijloc.iter().map(|&(i, j)| (i + pre, j + pre)));
    perechi.extend((0..suf).map(|k| (sa.len() - suf + k, sb.len() - suf + k)));

    // semnul fiecărei fraze noi; frazele scoase puse înaintea frazei noi de după ele
    let mut semn_nou = vec![Semn::Noua; fnn.len()];
    let mut scoase_inainte: Vec<Vec<usize>> = vec![Vec::new(); fnn.len() + 1];
    let mut pereche_veche: Vec<Option<usize>> = vec![None; fnn.len()];
    let (mut pi, mut pj) = (0usize, 0usize);
    let mut bucati: Vec<((usize, usize), (usize, usize))> = Vec::new();
    for &(i, j) in perechi.iter().chain(core::iter::once(&(fv.len(), fnn.len()))) {
        if i > pi || j > pj {
            bucati.push(((pi, i), (pj, j)));
        }
        if j < fnn.len() {
            semn_nou[j] = Semn::Context;
        }
        pi = i + 1;
        pj = j + 1;
    }
    for &((a0, a1), (b0, b1)) in &bucati {
        let vechi_c: Vec<Vec<String>> = (a0..a1).map(|i| cuvinte_mici(&fv[i].text)).collect();
        let mut folosit = vec![false; a1 - a0];
        for j in b0..b1 {
            if fnn[j].tabel && !fv[a0..a1].iter().any(|f| f.tabel) {
                continue;
            }
            let cn = cuvinte_mici(&fnn[j].text);
            let mut best: Option<(usize, usize, usize)> = None;
            for (k, cv) in vechi_c.iter().enumerate() {
                if folosit[k] || cv.is_empty() {
                    continue;
                }
                let (c, t) = acoperire(cv, &cn);
                if 2 * c >= t && best.map_or(true, |(_, bc, bt)| c * bt > bc * t) {
                    best = Some((k, c, t));
                }
            }
            if let Some((k, _, _)) = best {
                folosit[k] = true;
                semn_nou[j] = Semn::Schimbata;
                pereche_veche[j] = Some(a0 + k);
            }
        }
        for k in 0..(a1 - a0) {
            if !folosit[k] {
                scoase_inainte[b1.min(fnn.len())].push(a0 + k);
                n.scoase += 1;
            }
        }
    }
    // ce se arată: frazele noi / schimbate, cele scoase, și contextul
    let mut arata = vec![false; fnn.len()];
    for j in 0..=fnn.len() {
        let schimb = j < fnn.len() && semn_nou[j] != Semn::Context;
        if schimb {
            let lo = j.saturating_sub(context);
            let hi = (j + context + 1).min(fnn.len());
            for x in &mut arata[lo..hi] {
                *x = true;
            }
        }
        if !scoase_inainte[j].is_empty() {
            // frazele scoase stau între j - 1 și j: context de o parte și de alta
            let lo = j.saturating_sub(context);
            let hi = (j + context).min(fnn.len());
            for x in &mut arata[lo..hi] {
                *x = true;
            }
        }
    }
    // a doua trecere, curată: rândurile în ordine
    let mut d = Diferente::default();
    n.cuvinte_de_citit = 0;
    let mut sarit = false;
    let mut ceva = false;
    for j in 0..=fnn.len() {
        let are_scoase = !scoase_inainte[j].is_empty();
        let se_arata = j < fnn.len() && arata[j];
        if !se_arata && !are_scoase {
            if j < fnn.len() {
                sarit = true;
            }
            continue;
        }
        if sarit && ceva {
            d.randuri.push((Semn::Sarit, String::new()));
        }
        sarit = false;
        for &k in &scoase_inainte[j] {
            n.cuvinte_de_citit += cuvinte(&fv[k].text);
            d.randuri.push((Semn::Scoasa, fv[k].text.clone()));
            ceva = true;
        }
        if se_arata {
            let f = &fnn[j];
            let s = semn_nou[j];
            n.cuvinte_de_citit += cuvinte(&f.text);
            match s {
                Semn::Noua => {
                    n.noi += 1;
                    if f.tabel {
                        n.noi_din_tabel += 1;
                    }
                    n.goluri_aratate += f.text.matches(GOL).count();
                }
                Semn::Schimbata => {
                    n.schimbate += 1;
                    if let Some(k) = pereche_veche[j] {
                        n.valori_puse += valori_puse(&fv[k].text, &f.text);
                    }
                    n.goluri_aratate += f.text.matches(GOL).count();
                }
                _ => {}
            }
            d.randuri.push((s, f.text.clone()));
            ceva = true;
        }
    }
    if d.randuri.iter().all(|(s, _)| *s == Semn::Context || *s == Semn::Sarit) {
        d.randuri.clear();
        n.cuvinte_de_citit = 0;
    }
    n.goluri_text = fnn.iter().map(|f| f.text.matches(GOL).count()).sum();
    n.cuvinte_text = fnn.iter().map(|f| cuvinte(&f.text)).sum();
    d.n = n;
    d
}

/// Rândul de rezumat al unui text, pentru cititor.
pub fn rezumat(id: &str, titlu: &str, n: &Numaratori) -> String {
    alloc::format!(
        "### {} · {} · noi {} (din tabel {}) · schimbate {} (valori puse {}) · scoase {} · […] rămași {} · cuvinte de citit {} din {}",
        id, titlu, n.noi, n.noi_din_tabel, n.schimbate, n.valori_puse, n.scoase, n.goluri_aratate, n.cuvinte_de_citit,
        n.cuvinte_text
    )
}

/// Textul de citit al unui text: rândul de rezumat, apoi rândurile cu semnul în față (` `, `+`, `~`, `-`, `…`).
pub fn de_citit(id: &str, titlu: &str, d: &Diferente) -> String {
    let mut s = rezumat(id, titlu, &d.n);
    s.push('\n');
    for (semn, t) in &d.randuri {
        s.push_str(semn.semn());
        if !t.is_empty() {
            s.push(' ');
            s.push_str(t);
        }
        s.push('\n');
    }
    s.push('\n');
    s
}
