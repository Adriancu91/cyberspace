//! `verifica_noapte`: e bun dosarul acesta de pus pe stick pentru o noapte? (FORMAT.md §34, `pachet_kronos::noapte`).
//!
//! ```text
//! verifica_noapte <dosar> [--minute 304] [--forma 12x768 | 16x768] [--start <sha>] [--ferestre <sha>] [--pasi N]
//!                 [--vocabular 16384]
//! ```
//! Citește tot dosarul (doar citire): socotește SHA-256 al fiecărui fișier, citește `ferestre.bin`, `reteta.json`,
//! `index.json` și antetul lui `start_f32.kgr` (numărând din mers numerele nefinite ale startului). Pe ecran: un rând pe
//! verificare bună, apoi fiecare refuz, apoi verdictul. Codul de ieșire: **0 = BUN**, **1 = REFUZAT** (sau dosar de necitit).

mod noapte_comun;

use std::path::Path;

use noapte_comun::{asteptari, judeca, listeaza, pozitionale, tipareste};

fn ruleaza(a: &[String]) -> Result<bool, String> {
    let poz = pozitionale(a);
    let dosar = poz.first().ok_or("folosire: verifica_noapte <dosar> [--minute M] [--forma 12x768] [--start SHA] [--ferestre SHA] [--pasi N] [--vocabular V]")?;
    let d = Path::new(dosar);
    let ast = asteptari(a)?;
    let (fisiere, subdosare) = listeaza(d)?;
    let r = judeca(&fisiere, subdosare, ast.clone());
    println!("verifica_noapte: {}", d.display());
    tipareste(&r);
    if r.bun() {
        if r.atentie.is_empty() {
            println!("BUN: dosarul se poate pune pe stick pentru noapte.");
        } else {
            println!("BUN: dosarul se poate pune pe stick pentru noapte, dar citește cele {} ATENȚIE de mai sus.", r.atentie.len());
        }
    } else {
        println!("REFUZAT: {} motive (mai sus). Nu-l pune pe stick așa.", r.refuzuri.len());
    }
    Ok(r.bun())
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    match ruleaza(&a) {
        Ok(true) => {}
        Ok(false) => std::process::exit(1),
        Err(e) => {
            println!("REFUZAT: {}", e);
            std::process::exit(1);
        }
    }
}
