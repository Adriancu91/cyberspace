//! `w2_id_titlu`: lista „id⇥titlu” a copiei W2 (`wikimedia/wikipedia` `20231101.ro`, cele două fișiere parquet publice),
//! fără Python, cu cititorul nostru (`pachet_kronos::parquet`). E intrarea `--w2-id-titlu` a programului `wiki_nou`.
//!
//! ```text
//! cargo run --release --bin w2_id_titlu -- train-00000-of-00002.parquet train-00001-of-00002.parquet > w2_id_titlu.tsv
//! ```
//! Fișierele în ordinea dată; un rând `id\ttitlu\n` pe articol, în ordinea din fișier (ca
//! `f"{id}\t{title}\n"` peste `pyarrow.parquet.read_table(…, columns=["id", "title"])`). Pe ecranul de erori: rândurile,
//! octeții și SHA-256 al ieșirii. Se oprește (cod 1) la o valoare lipsă sau la un tab / rând nou într-un titlu.

use std::io::{BufWriter, Write};

use pachet_kronos::parquet;
use pachet_kronos::sha256::{hex, sha256_hex, Sha256};

fn ruleaza() -> Result<(), String> {
    let f: Vec<String> = std::env::args().skip(1).collect();
    if f.is_empty() {
        return Err(String::from("w2_id_titlu <fișier.parquet> ... > w2_id_titlu.tsv"));
    }
    let out = std::io::stdout();
    let mut o = BufWriter::new(out.lock());
    let mut h = Sha256::new();
    let (mut randuri, mut octeti) = (0u64, 0u64);
    for c in &f {
        let d = std::fs::read(c).map_err(|e| format!("{}: {}", c, e))?;
        let (n, _) = parquet::coloane(&d)?;
        let id = parquet::coloana_text(&d, "id")?;
        let ti = parquet::coloana_text(&d, "title")?;
        if id.len() as u64 != n || ti.len() as u64 != n {
            return Err(format!("{}: {} rânduri, coloanele au {} / {}", c, n, id.len(), ti.len()));
        }
        for (a, b) in id.iter().zip(&ti) {
            for x in [a, b] {
                core::str::from_utf8(x).map_err(|_| format!("{}: text care nu e UTF-8", c))?;
                if x.iter().any(|&y| y == b'\t' || y == b'\n' || y == b'\r') {
                    return Err(format!("{}: tab sau rând nou într-un câmp", c));
                }
            }
            let mut r = Vec::with_capacity(a.len() + b.len() + 2);
            r.extend_from_slice(a);
            r.push(b'\t');
            r.extend_from_slice(b);
            r.push(b'\n');
            h.actualizeaza(&r);
            o.write_all(&r).map_err(|e| e.to_string())?;
            randuri += 1;
            octeti += r.len() as u64;
        }
        eprintln!("{}: {} rânduri, SHA-256 {}", c, n, sha256_hex(&d));
    }
    o.flush().map_err(|e| e.to_string())?;
    eprintln!("ieșirea: {} rânduri, {} octeți, SHA-256 {}", randuri, octeti, hex(&h.termina()));
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("eroare: {}", e);
        std::process::exit(1);
    }
}
