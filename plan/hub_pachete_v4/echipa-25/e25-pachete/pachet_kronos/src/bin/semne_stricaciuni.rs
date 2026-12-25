//! `semne_stricaciuni` (nota centrului 25 dec 10:06, `../../SEMNE.md`): numără semnele mecanice ale stricăciunilor aduse
//! de desfacerea plină (`pachet_kronos::semne`: dublări „X X”, „în în”, rânduri de tabel care încep cu o celulă goală,
//! celule goale în mijloc, `[…]`) în unul sau mai multe fișiere, ca să se compare două versiuni ale desfacerii pe același
//! text (de ex. `desface --plin` v2 și v3, sau bucata `antrenare.txt` scrisă de `w2_plin` cu fiecare).
//!
//! ```text
//! semne_stricaciuni <fisier> [<fisier> ...] > semne.json
//! ```
//! Un fișier `.jsonl` (rânduri `{"id", "title", "text", …}`, ieșirea lui `desface`) sau un fișier text în forma
//! `antrenare.txt` (texte despărțite de `\n<|endoftext|>\n`). Pentru fiecare: textele, câte texte au cel puțin un semn,
//! totalurile, SHA-256 al fișierului. Doar numere; niciun text.

use std::io::{BufRead, BufReader, Read};

use pachet_kronos::json::{self, Json};
use pachet_kronos::semne::{semne, Semne};
use pachet_kronos::sha256::{hex, Sha256};

struct Total {
    texte: u64,
    cu_semne: u64,
    cu_dublari: u64,
    s: Semne,
}

fn pune(t: &mut Total, text: &str) {
    let s = semne(text);
    t.texte += 1;
    t.cu_semne += s.are_vreunul() as u64;
    t.cu_dublari += (s.dublari > 0) as u64;
    t.s.aduna(&s);
}

fn citeste(cale: &str) -> Result<(Total, String), String> {
    let f = std::fs::File::open(cale).map_err(|e| format!("{}: {}", cale, e))?;
    let mut t = Total { texte: 0, cu_semne: 0, cu_dublari: 0, s: Semne::default() };
    let mut h = Sha256::new();
    if cale.ends_with(".jsonl") {
        let mut r = BufReader::new(f);
        let mut linie = String::new();
        loop {
            linie.clear();
            if r.read_line(&mut linie).map_err(|e| e.to_string())? == 0 {
                break;
            }
            h.actualizeaza(linie.as_bytes());
            if linie.trim().is_empty() {
                continue;
            }
            let v = json::citeste(&linie)?;
            match v.cheie("text") {
                Some(Json::Text(s)) => pune(&mut t, s),
                _ => return Err(format!("{}: rând fără „text”", cale)),
            }
        }
    } else {
        let mut b = String::new();
        BufReader::new(f).read_to_string(&mut b).map_err(|e| format!("{}: {}", cale, e))?;
        h.actualizeaza(b.as_bytes());
        let b = b.replace("\r\n", "\n");
        for x in b.split("\n<|endoftext|>\n") {
            if !x.is_empty() {
                pune(&mut t, x);
            }
        }
    }
    Ok((t, hex(&h.termina())))
}

fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    if a.is_empty() {
        eprintln!("semne_stricaciuni <fisier.jsonl|antrenare.txt> ... > semne.json");
        std::process::exit(2);
    }
    let mut o = String::from("{\n \"unealta\": \"pachet_kronos semne_stricaciuni (SEMNE.md)\",\n \"fisiere\": [\n");
    for (k, c) in a.iter().enumerate() {
        let (t, sha) = match citeste(c) {
            Ok(x) => x,
            Err(e) => {
                eprintln!("semne_stricaciuni: {}", e);
                std::process::exit(1)
            }
        };
        let nume = std::path::Path::new(c).file_name().map(|x| x.to_string_lossy().into_owned()).unwrap_or_default();
        o.push_str(&format!(
            "  {{\"fisier\": {:?}, \"sha256\": \"{}\", \"texte\": {}, \"texte_cu_semne\": {}, \"texte_cu_dublari\": {}, \"dublari\": {}, \"in_in\": {}, \"rand_incepe_gol\": {}, \"celula_goala\": {}, \"goluri\": {}}}{}\n",
            nume, sha, t.texte, t.cu_semne, t.cu_dublari, t.s.dublari, t.s.in_in, t.s.rand_incepe_gol, t.s.celula_goala, t.s.goluri,
            if k + 1 < a.len() { "," } else { "" }
        ));
    }
    o.push_str(" ]\n}\n");
    print!("{}", o);
}
