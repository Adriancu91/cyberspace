//! `goluri_tipare` (runda 18, `../../RAMASE.md`): „câte texte mai au goluri” — numără, într-unul sau mai multe fișiere
//! JSONL de articole (`desface`, `desface --plin`, feliile cititorilor), textele în care apare fiecare tipar de gaură.
//!
//! ```text
//! goluri_tipare [--tipare tipare.txt] [--doar <subșir>] [--doar-inceput N] [--scrie potrivite.jsonl] f.jsonl … > n.json
//! ```
//! - `--tipare`: un tipar pe rând, căutat **întocmai** (subșir); rândurile goale și cele cu `#` la început nu contează;
//!   un rând `@nume` cheamă unul din tiparele scrise în program (lista de mai jos). Fără `--tipare`: lista implicită.
//!   Spațiile de la capete contează doar dacă tiparul e pus între ghilimele drepte („"de  ,"”).
//! - `--ids`: doar textele cu id-urile din fișier (primul câmp al fiecărui rând, ca în lista lui `verdicte_ramase`).
//! - `--doar`: doar textele care conțin subșirul (de mai multe ori: oricare dintre ele) în primele `--doar-inceput`
//!   caractere (implicit tot textul) — de ex. cioturile Natura 2000.
//! - `--scrie`: rândurile JSONL ale textelor alese de `--doar` care au cel puțin un tipar (pentru `verdicte_ramase`).
//! Pe ieșire doar numere: pe fiecare fișier, câte texte, câte alese, câte cu cel puțin un tipar (fără și cu `[…]`), și
//! pe fiecare tipar câte texte / câte locuri.

use std::io::{BufRead, BufReader, BufWriter, Write};

use pachet_kronos::json::{self, Json};
use pachet_kronos::plin::GOL;

/// Tiparele scrise în program, după ce a descris Laboratorul în poștă (`posta/centru.md`, 24–25 dec), fără text de
/// articol: urmele lăsate de o valoare scoasă la desfacere.
const IMPLICITE: &[(&str, &str)] = &[
    ("suprafata-gol", "suprafață de ,"),
    ("suprafata-gol-2", "suprafață de ."),
    ("coordonate-gol", "coordonatele ."),
    ("coordonate-gol-2", "coordonatele ,"),
    ("procent-gol", "( %)"),
    ("paranteze-goale", "()"),
    ("paranteze-spatiu", "( )"),
    ("paranteza-virgula", "(, "),
    ("paranteza-punct-virgula", "(; "),
    ("este-o-gol", "este o  "),
    ("este-un-gol", "este un  "),
    ("locuitori-gol", "de  locuitori"),
    ("de-gol-virgula", "de ,"),
    ("din-gol", "din  "),
];

/// Tiparele largi: prind și greșelile de tastare ale autorilor (două spații, spațiu înainte de virgulă), deci nu intră
/// în lista implicită; se cer cu `@spatiu-dublu` / `@spatiu-virgula` în fișierul de tipare.
const LARGI: &[(&str, &str)] = &[("@spatiu-dublu", ""), ("@spatiu-virgula", "")];

#[derive(Clone)]
struct Tipar {
    nume: String,
    sir: String,
}

/// Două spații între două caractere care nu sunt spații, pe același rând (cuvânt lipsă).
fn spatiu_dublu(t: &str) -> usize {
    let b = t.as_bytes();
    let mut n = 0;
    let mut i = 1;
    while i + 2 < b.len() {
        if b[i] == b' ' && b[i + 1] == b' ' && !matches!(b[i - 1], b' ' | b'\n' | b'\t') && !matches!(b[i + 2], b' ' | b'\n' | b'\t') {
            n += 1;
            i += 2;
        } else {
            i += 1;
        }
    }
    n
}

/// O literă, apoi ` ,` (virgulă după un spațiu: valoarea dintre ele a lipsit).
fn spatiu_virgula(t: &str) -> usize {
    let mut n = 0;
    let mut prev: Option<char> = None;
    for (k, c) in t.char_indices() {
        if c == ' ' && t[k + 1..].starts_with(',') && prev.is_some_and(|p| p.is_alphanumeric()) {
            n += 1;
        }
        prev = Some(c);
    }
    n
}

fn potriviri(t: &Tipar, text: &str) -> usize {
    match t.nume.as_str() {
        "@spatiu-dublu" => spatiu_dublu(text),
        "@spatiu-virgula" => spatiu_virgula(text),
        _ if t.sir.is_empty() => 0,
        _ => text.matches(t.sir.as_str()).count(),
    }
}

fn tipare_din(s: &str) -> Result<Vec<Tipar>, String> {
    let mut v = Vec::new();
    for r in s.lines() {
        let r = r.trim_end_matches('\r');
        if r.trim().is_empty() || r.trim_start().starts_with('#') {
            continue;
        }
        if let Some(n) = r.trim().strip_prefix('@') {
            let n = format!("@{}", n);
            if let Some(x) = IMPLICITE.iter().chain(LARGI).find(|x| x.0 == n || format!("@{}", x.0) == n) {
                v.push(Tipar { nume: x.0.to_string(), sir: x.1.to_string() });
                continue;
            }
            return Err(format!("tipar necunoscut: {}", n));
        }
        let t = r.trim();
        let sir = if t.len() >= 2 && t.starts_with('"') && t.ends_with('"') { &t[1..t.len() - 1] } else { t };
        v.push(Tipar { nume: sir.to_string(), sir: sir.to_string() });
    }
    Ok(v)
}

fn json_sir(s: &str) -> String {
    let mut o = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => o += "\\\"",
            '\\' => o += "\\\\",
            c if (c as u32) < 0x20 => o += &format!("\\u{:04x}", c as u32),
            c => o.push(c),
        }
    }
    o.push('"');
    o
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mut tipare, mut doar, mut doar_inc, mut scrie, mut fisiere) = (None, Vec::new(), usize::MAX, None, Vec::new());
    let mut ids: Option<std::collections::HashSet<String>> = None;
    let mut i = 0;
    while i < a.len() {
        let v = || a.get(i + 1).cloned().ok_or_else(|| format!("{} cere o valoare", a[i]));
        match a[i].as_str() {
            "--tipare" => { tipare = Some(v()?); i += 1; }
            "--doar" => { doar.push(v()?); i += 1; }
            "--doar-inceput" => { doar_inc = v()?.parse().map_err(|_| "--doar-inceput: un număr")?; i += 1; }
            "--scrie" => { scrie = Some(v()?); i += 1; }
            "--ids" => {
                let f = v()?;
                let s = std::fs::read_to_string(&f).map_err(|e| format!("{}: {}", f, e))?;
                ids = Some(s.lines().filter_map(|r| r.split(['\t', ' ']).next()).filter(|x| !x.is_empty()).map(String::from).collect());
                i += 1;
            }
            x if x.starts_with("--") => return Err(format!("argument necunoscut: {}", x)),
            x => fisiere.push(x.to_string()),
        }
        i += 1;
    }
    if fisiere.is_empty() {
        return Err(String::from("goluri_tipare [--tipare f] [--doar s] [--scrie f] f.jsonl …"));
    }
    let tip = match &tipare {
        Some(f) => tipare_din(&std::fs::read_to_string(f).map_err(|e| format!("{}: {}", f, e))?)?,
        None => IMPLICITE.iter().map(|x| Tipar { nume: x.0.to_string(), sir: x.1.to_string() }).collect(),
    };
    let mut sw = match &scrie {
        Some(f) => Some(BufWriter::new(std::fs::File::create(f).map_err(|e| format!("{}: {}", f, e))?)),
        None => None,
    };
    let mut o = String::from("{\n  \"tipare\": [");
    o += &tip.iter().map(|t| json_sir(&t.nume)).collect::<Vec<_>>().join(", ");
    o += "],\n  \"fisiere\": [";
    for (fi, f) in fisiere.iter().enumerate() {
        let r = BufReader::new(std::fs::File::open(f).map_err(|e| format!("{}: {}", f, e))?);
        let (mut texte, mut alese, mut cu_tipar, mut cu_tipar_sau_gol, mut cu_gol, mut goluri) = (0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
        let mut pe: Vec<(u64, u64)> = vec![(0, 0); tip.len()];
        for (k, rand) in r.lines().enumerate() {
            let rand = rand.map_err(|e| format!("{}: {}", f, e))?;
            if rand.trim().is_empty() {
                continue;
            }
            let v = json::citeste(&rand).map_err(|e| format!("{}, rândul {}: {}", f, k + 1, e))?;
            let Some(Json::Text(text)) = v.cheie("text") else {
                return Err(format!("{}, rândul {}: fără „text”", f, k + 1));
            };
            texte += 1;
            if let Some(ids) = &ids {
                let id = match v.cheie("id") { Some(Json::Text(s)) => s.clone(), Some(Json::Int(n)) => n.to_string(), _ => String::new() };
                if !ids.contains(&id) {
                    continue;
                }
            }
            if !doar.is_empty() {
                let cap: &str = match text.char_indices().nth(doar_inc) {
                    Some((z, _)) => &text[..z],
                    None => text,
                };
                if !doar.iter().any(|d| cap.contains(d.as_str())) {
                    continue;
                }
            }
            alese += 1;
            let mut are = false;
            for (j, t) in tip.iter().enumerate() {
                let n = potriviri(t, text);
                if n > 0 {
                    pe[j].0 += 1;
                    pe[j].1 += n as u64;
                    are = true;
                }
            }
            let g = text.matches(GOL).count() as u64;
            goluri += g;
            cu_gol += (g > 0) as u64;
            cu_tipar += are as u64;
            cu_tipar_sau_gol += (are || g > 0) as u64;
            if are {
                if let Some(w) = sw.as_mut() {
                    w.write_all(rand.as_bytes()).and_then(|_| w.write_all(b"\n")).map_err(|e| e.to_string())?;
                }
            }
        }
        o += if fi == 0 { "\n" } else { ",\n" };
        o += &format!(
            "    {{\"fisier\": {}, \"texte\": {}, \"alese\": {}, \"cu_tipar\": {}, \"cu_gol_marcat\": {}, \"goluri_marcate\": {}, \"cu_tipar_sau_gol_marcat\": {}, \"pe_tipar\": {{",
            json_sir(std::path::Path::new(f).file_name().and_then(|x| x.to_str()).unwrap_or(f)),
            texte, alese, cu_tipar, cu_gol, goluri, cu_tipar_sau_gol
        );
        o += &tip.iter().zip(&pe).map(|(t, p)| format!("{}: [{}, {}]", json_sir(&t.nume), p.0, p.1)).collect::<Vec<_>>().join(", ");
        o += "}}";
    }
    o += "\n  ]\n}\n";
    if let Some(mut w) = sw {
        w.flush().map_err(|e| e.to_string())?;
    }
    std::io::stdout().write_all(o.as_bytes()).map_err(|e| e.to_string())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("goluri_tipare: {}", e);
        std::process::exit(1);
    }
}
