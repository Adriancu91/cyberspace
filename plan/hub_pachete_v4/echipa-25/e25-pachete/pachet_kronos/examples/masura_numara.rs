//! Runda a douăsprezecea (1c): pregătește o „bucată adevărată” pentru măsurarea lui `numara_pachet`.
//! Din `articole.jsonl` (ieșirea programului `desface`): textele lipite cu "\n\n", simbolizate cu tokenizerul W2
//! (`integrare/kronos/vectori/mic_f32.kgr`), scrise pe bucăți (`index.json` + `bucata_NNNNN.bin`, int16), plus un
//! `ferestre.bin` uniform (context 512, K 4, adunare 1, lot 1) cu atâtea ferestre cât să dea `--vederi-pe-simbol`
//! (implicit 1,0745 = 1,45 / 1,35 miliarde, ca pachetul S225), trase cu `tragere::trage` (sămânța 1).
//!
//! cargo run --release --example masura_numara -- <articole.jsonl> <kgr> <dosar nou> [--vederi-pe-simbol 1.0745]

use std::fs;
use std::path::PathBuf;

use pachet_kronos::bucati::{self, Metadate, Tip};
use pachet_kronos::json::{self, Json};
use pachet_kronos::kfe1::Ferestre;
use pachet_kronos::tokenizer::Tokenizer;
use pachet_kronos::tragere::{self, Tragere};
use pachet_kronos::Randuri;

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let tok = Tokenizer::din_kgr1(&fs::read(&a[2]).unwrap()).unwrap();
    let out = PathBuf::from(&a[3]);
    assert!(!out.exists(), "dosarul există");
    let vps: f64 = a.iter().position(|x| x == "--vederi-pe-simbol").map(|i| a[i + 1].parse().unwrap()).unwrap_or(1.0745);
    let t0 = std::time::Instant::now();
    let mut texte = Vec::new();
    for r in fs::read_to_string(&a[1]).unwrap().lines() {
        if let Ok(Json::Obiect(_)) = json::citeste(r) {
            let j = json::citeste(r).unwrap();
            let t = j.cheie("text").unwrap().ca_text().unwrap().to_string();
            if !t.is_empty() {
                texte.push(t);
            }
        }
    }
    let text = texte.join("\n\n");
    let sim = tok.codifica(&text);
    eprintln!("{} articole, {} litere, {} simboluri ({:.1} s)", texte.len(), text.chars().count(), sim.len(),
              t0.elapsed().as_secs_f64());
    let m = Metadate { sursa_fisier: String::from("articole.jsonl"), sursa_octeti: text.len() as u64, tokenizer: None,
                       scris_la: String::from("2026-12-24T00:00:00"), secunde: 0.0, ram_varf_mb: None, doar_primele: None };
    let (fis, index) = bucati::scrie_sir(&sim, Tip::Int16, 1 << 22, &m, Randuri::Linux).unwrap();
    let sir = out.join("sir");
    fs::create_dir_all(&sir).unwrap();
    for (n, b) in fis {
        fs::write(sir.join(n), b).unwrap();
    }
    fs::write(sir.join("index.json"), index).unwrap();
    let (context, k) = (512u32, 4u32);
    let l = (context + k) as u64;
    let ferestre = ((sim.len() as f64) * vps / l as f64).round() as u64;
    let (inc, grupe) = tragere::trage(&Tragere::Uniform { simboluri_total: sim.len() as u64 }, 1, ferestre, 1, 1, l).unwrap();
    // numele celor 7 grupe W2, luate din pachetul uniform de probă făcut de unealta Kronos
    let model = Ferestre::citeste(&fs::read(concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/pachet_intreg/pachete/uniform/ferestre.bin")).unwrap()).unwrap();
    let fe = Ferestre { pasi: ferestre, adunare: 1, lot: 1, context, k, nume_grupe: model.nume_grupe,
                        inceputuri: inc, grupe };
    let p = out.join("pachet");
    fs::create_dir_all(&p).unwrap();
    fs::write(p.join("ferestre.bin"), fe.scrie().unwrap()).unwrap();
    eprintln!("{} ferestre de {} ({:.1} s)", ferestre, l, t0.elapsed().as_secs_f64());
}
