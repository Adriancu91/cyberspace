//! `desface`: verigile 1–4 din `../WIKI-NOU.md` într-o comandă — arhiva `.xml.bz2` a Wikipediei (unul sau mai multe
//! fluxuri) → articolele (spațiul principal, fără redirecționări) cu textul desfăcut din wikitext
//! (`pachet_kronos::wikitext`, regulile din `../WIKITEXT.md`), ca `articole.jsonl` pentru programul `wiki_nou`.
//!
//! ```text
//! desface <arhiva.xml.bz2> [<arhiva2.xml.bz2> ...] > articole.jsonl     (--wikitext: textul nedesfăcut, pentru probe)
//! desface --plin <arhiva.xml.bz2> ... > articole.jsonl   (desfacerea plină, `pachet_kronos::plin`: tabelele în rânduri,
//!                                                         șabloanele de valori desfăcute, `goluri` și `semne` pe rând)
//! desface --plin --formule gol|latex ...   (formulele `<math>` / `<chem>`: `gol` = `[…]`, implicit; `latex` = sursa
//!                                           între `\(` … `\)` / `\[` … `\]`; `../FORMULE.md`)
//! desface --plin --cod pastrat ...  (codul `<syntaxhighlight>` / `<source>` / `<pre>` / `code=` rămâne literă cu literă,
//!                                    între ``` sau `; `<code>` între `; `../COD.md`; fără opțiune: ca azi)
//! ```
//! Fiecare rând: `{"id": "...", "title": "...", "text": "..."}` (ca `json.dumps(…, ensure_ascii=False)`), în ordinea
//! arhivei. Pe ecranul de erori: câte pagini, câte articole, suma fiecărei arhive.

mod comun;

use std::io::{BufWriter, Write};

use pachet_kronos::wikitext;
use pachet_kronos::xml_wiki::rand_jsonl;

fn main() {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    let brut = a.iter().any(|x| x == "--wikitext");
    let plin = a.iter().any(|x| x == "--plin");
    a.retain(|x| x != "--wikitext" && x != "--plin");
    let mut formule = pachet_kronos::plin::Formule::Gol;
    if let Some(k) = a.iter().position(|x| x == "--formule") {
        let v = if k + 1 < a.len() { a.remove(k + 1) } else { String::new() };
        a.remove(k);
        formule = match pachet_kronos::plin::Formule::din(&v) {
            Some(f) => f,
            None => {
                eprintln!("desface: --formule cere `gol` sau `latex`");
                std::process::exit(2)
            }
        };
    }
    let mut cod = false;
    if let Some(k) = a.iter().position(|x| x == "--cod") {
        let v = if k + 1 < a.len() { a.remove(k + 1) } else { String::new() };
        a.remove(k);
        cod = match v.as_str() {
            "pastrat" => true,
            "scos" => false,
            _ => {
                eprintln!("desface: --cod cere `pastrat` sau `scos`");
                std::process::exit(2)
            }
        };
    }
    if a.is_empty() {
        eprintln!("desface <arhiva.xml.bz2> ... > articole.jsonl");
        std::process::exit(2);
    }
    let out = std::io::stdout();
    let mut o = BufWriter::new(out.lock());
    for f in &a {
        let r = comun::articole_din_arhiva(f, |p| {
            if plin {
                let d = pachet_kronos::plin::desface_plin_opt(&p.text, pachet_kronos::plin::Optiuni { formule, cod });
                return o.write_all(pachet_kronos::plin::rand_jsonl_plin(&p.id, &p.titlu, &d).as_bytes()).map_err(|e| e.to_string());
            }
            let t = if brut { p.text.clone() } else { wikitext::desface(&p.text) };
            o.write_all(rand_jsonl(&p.id, &p.titlu, &t).as_bytes()).map_err(|e| e.to_string())
        });
        match r {
            Ok(c) => eprintln!("{}: pagini {} · articole {} · {} octeți · sha256 {}", f, c.pagini, c.articole, c.octeti, c.sha256),
            Err(e) => {
                eprintln!("desface: {}", e);
                std::process::exit(1)
            }
        }
    }
    o.flush().unwrap();
}
