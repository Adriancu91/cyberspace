//! `categorii`: arhiva enciclopediei (`…-pages-articles….xml.bz2`) → pentru fiecare articol: id, titlu, categoriile
//! scrise în el și cele puse sigur de formatele pe care le folosește; plus arborele categoriilor și numărătorile.
//! Regulile: `../CATEGORII.md` (`pachet_kronos::categorii`).
//!
//! ```text
//! cargo run --release --bin categorii -- --arhiva rowiki-…-pages-articles-multistream.xml.bz2 --iesire <dosar gol>
//!     [--sha256-sursa <suma>]
//! ```
//! Scrie în dosar: `categorii.jsonl` (un rând pe articol: `{"id", "title", "categorii": [...], "din_formate": [...]}`),
//! `arbore.tsv` (`categorie<TAB>părinte`, din paginile de categorie) și `numaratori.json`. Nu scrie peste un dosar care
//! are deja aceste fișiere. Arhiva se citește o singură dată; memoria: articolele țin doar numere (nume puse în tabel).

mod comun;

use std::collections::{BTreeMap, HashMap};
use std::fs;
use std::io::{BufWriter, Write};
use std::path::PathBuf;

use pachet_kronos::categorii::{self, Formate};
use pachet_kronos::json::Json;
use pachet_kronos::pyjson;

fn ia(a: &[String], nume: &str) -> Vec<String> {
    a.iter().enumerate().filter(|(_, x)| *x == nume).filter_map(|(i, _)| a.get(i + 1).cloned()).collect()
}

#[derive(Default)]
struct Tabel {
    id: HashMap<String, u32>,
    nume: Vec<String>,
}

impl Tabel {
    fn pune(&mut self, s: String) -> u32 {
        if let Some(&k) = self.id.get(&s) {
            return k;
        }
        let k = self.nume.len() as u32;
        self.id.insert(s.clone(), k);
        self.nume.push(s);
        k
    }
}

struct Articol {
    id: String,
    titlu: String,
    cat: Vec<u32>,
    formate: Vec<u32>,
}

fn opreste(m: &str) -> ! {
    eprintln!("categorii: {}", m);
    std::process::exit(1)
}

fn fara_prefix(titlu: &str, prefixe: &[&str]) -> String {
    if let Some(p) = titlu.find(':') {
        let pre: String = titlu[..p].trim().to_lowercase();
        if prefixe.contains(&pre.as_str()) {
            return categorii::normalizeaza(&titlu[p + 1..]);
        }
    }
    categorii::normalizeaza(titlu)
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let arhive = ia(&a, "--arhiva");
    let iesire = ia(&a, "--iesire");
    if arhive.is_empty() || iesire.len() != 1 {
        eprintln!("categorii --arhiva <arhiva.xml.bz2> [--arhiva …] --iesire <dosar> [--sha256-sursa <suma> …]");
        std::process::exit(2);
    }
    let sume = ia(&a, "--sha256-sursa");
    let dir = PathBuf::from(&iesire[0]);
    for f in ["categorii.jsonl", "arbore.tsv", "numaratori.json"] {
        if dir.join(f).exists() {
            opreste(&format!("{} există deja: nu scriu peste el", dir.join(f).display()));
        }
    }
    fs::create_dir_all(&dir).unwrap_or_else(|e| opreste(&e.to_string()));

    let mut tab = Tabel::default();
    let mut articole: Vec<Articol> = Vec::new();
    let mut formate = Formate::default();
    let mut arbore: Vec<(String, String)> = Vec::new();
    let mut pagini_categorie = 0u64;
    let mut in_arhive = Vec::new();
    for (k, f) in arhive.iter().enumerate() {
        let c = comun::pagini_din_arhiva(f, |p| {
            match p.ns.as_str() {
                "0" if p.redirect.is_none() => {
                    let cat = categorii::din_text(&p.text).into_iter().map(|x| tab.pune(x)).collect();
                    let fo = categorii::formate_folosite(&p.text).into_iter().map(|x| tab.pune(x)).collect();
                    articole.push(Articol { id: p.id.clone(), titlu: p.titlu.clone(), cat, formate: fo });
                }
                "10" => formate.adauga(&p.titlu, &p.text, p.redirect.as_deref()),
                "14" if p.redirect.is_none() => {
                    pagini_categorie += 1;
                    let c = fara_prefix(&p.titlu, pachet_kronos::wikitext::CATEGORII);
                    for par in categorii::din_text(&p.text) {
                        arbore.push((c.clone(), par));
                    }
                }
                _ => {}
            }
            Ok(())
        }).unwrap_or_else(|e| opreste(&e));
        if let Some(s) = sume.get(k) {
            if *s != c.sha256 {
                opreste(&format!("{}: suma e {}, nu {}", f, c.sha256, s));
            }
        }
        eprintln!("{}: pagini {} · articole {} · {} octeți · sha256 {}", f, c.pagini, c.articole, c.octeti, c.sha256);
        in_arhive.push(Json::obiect(vec![
            ("fisier", Json::Text(pyjson::nume_cale(f))),
            ("octeti", Json::Int(c.octeti as i64)),
            ("sha256", Json::Text(c.sha256.clone())),
        ]));
    }

    // categoriile puse de fiecare format, o singură dată pe format
    let mut din_format: HashMap<u32, Vec<u32>> = HashMap::new();
    let mut fol_format: BTreeMap<u32, u64> = BTreeMap::new(); // câte articole primesc ceva de la format
    let mut cat_art: BTreeMap<u32, u64> = BTreeMap::new();
    let (mut cu_scrise, mut fara_nimic, mut doar_din_formate, mut cu_din_formate) = (0u64, 0u64, 0u64, 0u64);
    let mut legaturi_scrise = 0u64;
    let mut legaturi_formate = 0u64;
    let mut o = BufWriter::new(fs::File::create(dir.join("categorii.jsonl")).unwrap_or_else(|e| opreste(&e.to_string())));
    for art in &articole {
        let mut toate: Vec<u32> = art.cat.clone();
        let mut extra: Vec<u32> = Vec::new();
        for &fo in &art.formate {
            if !din_format.contains_key(&fo) {
                let nume = formate.categorii(&tab.nume[fo as usize]);
                let ids: Vec<u32> = nume.into_iter().map(|x| tab.pune(x)).collect();
                din_format.insert(fo, ids);
            }
            let mut a_dat = false;
            for &c in &din_format[&fo] {
                if !toate.contains(&c) {
                    toate.push(c);
                    extra.push(c);
                    a_dat = true;
                }
            }
            if a_dat {
                *fol_format.entry(fo).or_default() += 1;
            }
        }
        legaturi_scrise += art.cat.len() as u64;
        legaturi_formate += extra.len() as u64;
        if !art.cat.is_empty() {
            cu_scrise += 1;
        } else if !extra.is_empty() {
            doar_din_formate += 1;
        }
        if !extra.is_empty() {
            cu_din_formate += 1;
        }
        if toate.is_empty() {
            fara_nimic += 1;
        }
        for &c in &toate {
            *cat_art.entry(c).or_default() += 1;
        }
        let mut s = String::with_capacity(256);
        s.push_str("{\"id\": ");
        pyjson::text(&art.id, &mut s);
        s.push_str(", \"title\": ");
        pyjson::text(&art.titlu, &mut s);
        for (cheie, l) in [("categorii", &art.cat), ("din_formate", &extra)] {
            s.push_str(", \"");
            s.push_str(cheie);
            s.push_str("\": [");
            for (i, &c) in l.iter().enumerate() {
                if i > 0 {
                    s.push_str(", ");
                }
                pyjson::text(&tab.nume[c as usize], &mut s);
            }
            s.push(']');
        }
        s.push_str("}\n");
        o.write_all(s.as_bytes()).unwrap_or_else(|e| opreste(&e.to_string()));
    }
    o.flush().unwrap_or_else(|e| opreste(&e.to_string()));
    drop(o);

    arbore.sort();
    arbore.dedup();
    let mut t = String::new();
    for (c, p) in &arbore {
        t.push_str(c);
        t.push('\t');
        t.push_str(p);
        t.push('\n');
    }
    fs::write(dir.join("arbore.tsv"), t).unwrap_or_else(|e| opreste(&e.to_string()));

    let n = articole.len() as u64;
    let mut top_cat: Vec<(u64, &str)> = cat_art.iter().map(|(&c, &k)| (k, tab.nume[c as usize].as_str())).collect();
    top_cat.sort_by(|x, y| y.0.cmp(&x.0).then(x.1.cmp(y.1)));
    let mut top_fo: Vec<(u64, &str)> = fol_format.iter().map(|(&c, &k)| (k, tab.nume[c as usize].as_str())).collect();
    top_fo.sort_by(|x, y| y.0.cmp(&x.0).then(x.1.cmp(y.1)));
    let lista = |v: &[(u64, &str)]| Json::Lista(v.iter().take(40).map(|(k, s)| Json::Lista(vec![Json::text(s),
        Json::Int(*k as i64)])).collect());
    let man = Json::obiect(vec![
        ("reguli", Json::text(categorii::REGULI)),
        ("arhive", Json::Lista(in_arhive)),
        ("articole", Json::Int(n as i64)),
        ("articole_cu_categorii_scrise", Json::Int(cu_scrise as i64)),
        ("articole_doar_cu_categorii_din_formate", Json::Int(doar_din_formate as i64)),
        ("articole_care_primesc_categorii_din_formate", Json::Int(cu_din_formate as i64)),
        ("articole_fara_nicio_categorie", Json::Int(fara_nimic as i64)),
        ("legaturi_categorie_scrise", Json::Int(legaturi_scrise as i64)),
        ("legaturi_categorie_din_formate", Json::Int(legaturi_formate as i64)),
        ("categorii_distincte_pe_articole", Json::Int(cat_art.len() as i64)),
        ("pagini_de_categorie", Json::Int(pagini_categorie as i64)),
        ("perechi_categorie_parinte", Json::Int(arbore.len() as i64)),
        ("formate", Json::Int(formate.sigure.len() as i64)),
        ("formate_redirectionari", Json::Int(formate.redirect.len() as i64)),
        ("categorii_cele_mai_dese", lista(&top_cat)),
        ("formate_care_pun_cele_mai_multe_categorii", lista(&top_fo)),
    ]);
    fs::write(dir.join("numaratori.json"), pyjson::scrie_cu_indent(&man, 1) + "\n")
        .unwrap_or_else(|e| opreste(&e.to_string()));
    eprintln!("articole {} · cu categorii scrise {} · doar din formate {} · fără nicio categorie {} · arbore {} perechi",
        n, cu_scrise, doar_din_formate, fara_nimic, arbore.len());
}
