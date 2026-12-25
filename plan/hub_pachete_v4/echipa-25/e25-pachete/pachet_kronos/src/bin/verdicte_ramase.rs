//! `verdicte_ramase` (runda 18, `../../RAMASE.md`): care texte deja citite (cu verdict) au rămas la octet aceleași după
//! desfacerea nouă (`desface --plin`) și care s-au schimbat, ca Laboratorul să nu recitească ce nu s-a schimbat.
//!
//! ```text
//! verdicte_ramase --nou articole_plin.jsonl --vechi felie_0001.jsonl [--vechi …] [--verdicte verdicte_0001.txt …]
//!                 [--camp text] [--lista ramase.tsv] > sumar.json
//! ```
//! - `--vechi`: textele așa cum le-au citit cititorii (JSONL, câte un obiect pe rând, cu `id` și textul în câmpul
//!   `--camp`, implicit `text`); se pot da oricâte, în ordinea feliilor. Un id poate apărea de mai multe ori.
//! - `--nou`: desfacerea nouă (`desface --plin`, JSONL cu `id`, `text`, `goluri`), citită o dată, rând cu rând.
//! - `--verdicte`: fișierele `verdicte` ale cititorilor (`id · cuvinte · VERDICT · cod · îndreptări`), ca sumarul să
//!   spună și câte PĂSTREZ / SCOT / SEMN (și câte `GAURA`) rămân sau se schimbă.
//! - `--lista`: un rând pe text vechi, în ordine: `id<TAB>soarta<TAB>[…] în textul nou<TAB>verdict<TAB>cod`, cu soarta
//!   `ACELASI` (la octet), `ACELASI-CURAT` (la fel după curățarea lui `wiki_nou`), `SCHIMBAT` sau `LIPSA`.
//! Pe ieșire (sumarul) doar numere. Cod de ieșire 0, sau 1 la o eroare de citire.

use std::collections::{BTreeMap, HashMap};
use std::io::{BufRead, BufReader, BufWriter, Write};

use pachet_kronos::json::{self, Json};
use pachet_kronos::verdicte::{self, Amprente, Soarta};

struct Vechi {
    id: String,
    a: Amprente,
    soarta: Soarta,
    goluri: usize,
}

fn id_si_text(r: &str, camp: &str) -> Result<Option<(String, String, Option<i64>)>, String> {
    if r.trim().is_empty() {
        return Ok(None);
    }
    let v = json::citeste(r)?;
    let id = match v.cheie("id") {
        Some(Json::Text(s)) => s.clone(),
        Some(Json::Int(n)) => n.to_string(),
        _ => return Err(String::from("rând fără „id”")),
    };
    let text = match v.cheie(camp) {
        Some(Json::Text(s)) => s.clone(),
        _ => return Err(format!("rândul cu id {} nu are câmpul „{}”", id, camp)),
    };
    let g = match v.cheie("goluri") {
        Some(Json::Int(n)) => Some(*n),
        _ => None,
    };
    Ok(Some((id, text, g)))
}

/// Id-ul de la începutul unui rând scris de `desface` (`{"id": "123", …`), fără citirea întregului rând.
fn id_repede(r: &str) -> Option<&str> {
    let x = r.strip_prefix("{\"id\": \"")?;
    let k = x.find('"')?;
    let id = &x[..k];
    if id.bytes().all(|c| c.is_ascii_digit()) { Some(id) } else { None }
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mut nou, mut vechi, mut verd, mut camp, mut lista) = (None, Vec::new(), Vec::new(), String::from("text"), None);
    let mut i = 0;
    while i < a.len() {
        let v = a.get(i + 1).cloned().ok_or_else(|| format!("{} cere o valoare", a[i]))?;
        match a[i].as_str() {
            "--nou" => nou = Some(v),
            "--vechi" => vechi.push(v),
            "--verdicte" => verd.push(v),
            "--camp" => camp = v,
            "--lista" => lista = Some(v),
            x => return Err(format!("argument necunoscut: {}", x)),
        }
        i += 2;
    }
    let nou = nou.ok_or("lipsește --nou")?;
    if vechi.is_empty() {
        return Err(String::from("lipsește --vechi"));
    }
    // 1. textele vechi: doar amprentele
    let mut texte: Vec<Vechi> = Vec::new();
    let mut dupa_id: HashMap<String, Vec<usize>> = HashMap::new();
    for f in &vechi {
        let r = BufReader::new(std::fs::File::open(f).map_err(|e| format!("{}: {}", f, e))?);
        for (k, rand) in r.lines().enumerate() {
            let rand = rand.map_err(|e| format!("{}: {}", f, e))?;
            if let Some((id, text, _)) = id_si_text(&rand, &camp).map_err(|e| format!("{}, rândul {}: {}", f, k + 1, e))? {
                dupa_id.entry(id.clone()).or_default().push(texte.len());
                texte.push(Vechi { id, a: verdicte::amprente(&text), soarta: Soarta::Lipsa, goluri: 0 });
            }
        }
    }
    // 2. desfacerea nouă, rând cu rând
    let r = BufReader::new(std::fs::File::open(&nou).map_err(|e| format!("{}: {}", nou, e))?);
    let mut citite_nou = 0u64;
    for (k, rand) in r.lines().enumerate() {
        let rand = rand.map_err(|e| format!("{}: {}", nou, e))?;
        citite_nou += 1;
        if let Some(id) = id_repede(&rand) {
            if !dupa_id.contains_key(id) {
                continue;
            }
        }
        let Some((id, text, g)) = id_si_text(&rand, "text").map_err(|e| format!("{}, rândul {}: {}", nou, k + 1, e))? else {
            continue;
        };
        let Some(unde) = dupa_id.get(&id) else { continue };
        let an = verdicte::amprente(&text);
        let gol = g.map(|x| x as usize).unwrap_or_else(|| verdicte::goluri(&text));
        for &u in unde {
            texte[u].soarta = verdicte::compara(&texte[u].a, &an);
            texte[u].goluri = gol;
        }
    }
    // 3. verdictele
    let mut verdict_de: HashMap<String, (String, String)> = HashMap::new();
    let mut randuri_verdict = 0u64;
    for f in &verd {
        let s = std::fs::read_to_string(f).map_err(|e| format!("{}: {}", f, e))?;
        for r in s.lines() {
            if let Some(v) = verdicte::rand_verdict(r) {
                randuri_verdict += 1;
                verdict_de.insert(v.id, (v.verdict, v.cod));
            }
        }
    }
    // 4. lista și sumarul
    let mut pe_soarta: BTreeMap<&str, u64> = BTreeMap::new();
    let mut pe_verdict: BTreeMap<String, BTreeMap<&str, u64>> = BTreeMap::new();
    let (mut schimbate_cu_gol, mut schimbate_fara_gol, mut goluri_schimbate) = (0u64, 0u64, 0u64);
    let mut fara_verdict = 0u64;
    let mut lw = match &lista {
        Some(f) => Some(BufWriter::new(std::fs::File::create(f).map_err(|e| format!("{}: {}", f, e))?)),
        None => None,
    };
    for t in &texte {
        *pe_soarta.entry(t.soarta.nume()).or_default() += 1;
        if t.soarta == Soarta::Schimbat {
            goluri_schimbate += t.goluri as u64;
            if t.goluri > 0 { schimbate_cu_gol += 1 } else { schimbate_fara_gol += 1 }
        }
        let (v, c) = verdict_de.get(&t.id).cloned().unwrap_or_default();
        if !verd.is_empty() {
            if v.is_empty() {
                fara_verdict += 1;
            } else {
                *pe_verdict.entry(format!("{}{}", v, if c == "GAURA" { " · GAURA" } else { "" })).or_default().entry(t.soarta.nume()).or_default() += 1;
            }
        }
        if let Some(w) = lw.as_mut() {
            writeln!(w, "{}\t{}\t{}\t{}\t{}", t.id, t.soarta.nume(), t.goluri, v, c).map_err(|e| e.to_string())?;
        }
    }
    if let Some(mut w) = lw {
        w.flush().map_err(|e| e.to_string())?;
    }
    let ramane = texte.iter().filter(|t| t.soarta.ramane()).count();
    let mut o = String::from("{\n");
    o += &format!("  \"texte_vechi\": {},\n  \"ids_diferite\": {},\n  \"randuri_nou\": {},\n", texte.len(), dupa_id.len(), citite_nou);
    for s in ["ACELASI", "ACELASI-CURAT", "SCHIMBAT", "LIPSA"] {
        o += &format!("  \"{}\": {},\n", s, pe_soarta.get(s).copied().unwrap_or(0));
    }
    o += &format!("  \"verdict_ramane\": {},\n  \"de_recitit\": {},\n", ramane, texte.len() - ramane);
    o += &format!("  \"schimbate_cu_goluri\": {},\n  \"schimbate_fara_goluri\": {},\n  \"goluri_in_schimbate\": {}", schimbate_cu_gol, schimbate_fara_gol, goluri_schimbate);
    if !verd.is_empty() {
        o += &format!(",\n  \"randuri_verdict\": {},\n  \"texte_fara_verdict\": {},\n  \"pe_verdict\": {{", randuri_verdict, fara_verdict);
        let mut prim = true;
        for (v, m) in &pe_verdict {
            o += if prim { "\n" } else { ",\n" };
            prim = false;
            let p: Vec<String> = m.iter().map(|(s, n)| format!("\"{}\": {}", s, n)).collect();
            o += &format!("    \"{}\": {{{}}}", v, p.join(", "));
        }
        o += "\n  }";
    }
    o += "\n}\n";
    std::io::stdout().write_all(o.as_bytes()).map_err(|e| e.to_string())?;
    eprintln!(
        "verdicte_ramase: {} texte citite · {} rămân (la octet {}, după curățare {}) · {} de recitit (schimbate {}, lipsă {})",
        texte.len(),
        ramane,
        pe_soarta.get("ACELASI").copied().unwrap_or(0),
        pe_soarta.get("ACELASI-CURAT").copied().unwrap_or(0),
        texte.len() - ramane,
        pe_soarta.get("SCHIMBAT").copied().unwrap_or(0),
        pe_soarta.get("LIPSA").copied().unwrap_or(0)
    );
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("verdicte_ramase: {}", e);
        std::process::exit(1);
    }
}
