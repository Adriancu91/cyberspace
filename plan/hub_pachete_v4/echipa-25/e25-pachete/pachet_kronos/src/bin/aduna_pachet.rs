//! `aduna_pachet`: pachetul unei nopți din dosarul vechi + fișierele noi ale lui Kronos (FORMAT.md §37, `pachet_kronos::aduna`).
//!
//! ```text
//! aduna_pachet <dosar_vechi> <dosar_nou> <iesire> [--minute 304] [--forma 16x768] [--start <sha>] [--ferestre <sha>]
//!              [--pasi N] [--vocabular 16384]
//! ```
//! 1. Citește cele două dosare (doar citire) și hotărăște ce fișier se ia de unde (`SHA256SUMS` cel nou decide).
//! 2. Judecă pachetul **înainte de a scrie ceva**, cu toate verificările lui `verifica_noapte` (forma cerută: implicit
//!    16 × 768, a brațului B). La orice refuz: nu scrie nimic, cod 1.
//! 3. Face dosarul `<iesire>` (nou sau gol; nu e unul dintre cele două), copiază fiecare fișier ca `<nume>.incomplet`
//!    (fără să scrie peste ceva), îl recitește, îi compară suma, apoi îi dă numele adevărat.
//! 4. Judecă încă o dată dosarul scris, de pe disc. Codul de ieșire: **0 = BUN**, **1 = REFUZAT**.
//! Nu șterge nimic și nu scrie peste nimic: dacă o copie se oprește la jumătate, rămâne `<nume>.incomplet`, iar dosarul
//! nu trece verificarea.

mod noapte_comun;

use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};

use noapte_comun::{asteptari, hex, judeca, listeaza, pozitionale, suma, tipareste, FisierDisc};
use pachet_kronos::aduna::{planifica, Sursa};
use pachet_kronos::sha256::Sha256;

const FOLOSIRE: &str = "folosire: aduna_pachet <dosar_vechi> <dosar_nou> <iesire> [--minute M] [--forma 16x768]";

fn absolut(p: &Path) -> PathBuf {
    if p.is_absolute() {
        p.to_path_buf()
    } else {
        std::env::current_dir().map(|d| d.join(p)).unwrap_or_else(|_| p.to_path_buf())
    }
}

/// Ieșirea nu poate fi (sau sta în) unul dintre dosarele de intrare, și nici invers.
fn amestecate(iesire: &Path, d: &Path) -> bool {
    let c = |p: &Path| fs::canonicalize(p).unwrap_or_else(|_| absolut(p));
    // ieșirea poate să nu existe încă: urcăm până la primul strămoș care există
    let mut e = absolut(iesire);
    let mut coada: Vec<std::ffi::OsString> = Vec::new();
    while !e.exists() {
        match (e.file_name().map(|x| x.to_os_string()), e.parent().map(|x| x.to_path_buf())) {
            (Some(n), Some(p)) => {
                coada.push(n);
                e = p;
            }
            _ => break,
        }
    }
    let mut e = c(&e);
    for n in coada.into_iter().rev() {
        e.push(n);
    }
    let d = c(d);
    e.starts_with(&d) || d.starts_with(&e)
}

/// Copiază `din` în `spre` (care nu trebuie să existe), cu suma octeților scriși.
fn copiaza(din: &Path, spre: &Path) -> Result<String, String> {
    let mut r = fs::File::open(din).map_err(|e| format!("{}: {}", din.display(), e))?;
    let mut w = fs::OpenOptions::new().write(true).create_new(true).open(spre).map_err(|e| format!("{}: {}", spre.display(), e))?;
    let mut h = Sha256::new();
    let mut buf = vec![0u8; 1 << 20];
    loop {
        let k = r.read(&mut buf).map_err(|e| format!("{}: {}", din.display(), e))?;
        if k == 0 {
            break;
        }
        h.actualizeaza(&buf[..k]);
        w.write_all(&buf[..k]).map_err(|e| format!("{}: {}", spre.display(), e))?;
    }
    w.sync_all().map_err(|e| format!("{}: {}", spre.display(), e))?;
    Ok(hex(&h.termina()))
}

fn ruleaza(a: &[String]) -> Result<bool, String> {
    let poz = pozitionale(a);
    if poz.len() != 3 {
        return Err(String::from(FOLOSIRE));
    }
    let (dv, dn, di) = (Path::new(&poz[0]), Path::new(&poz[1]), Path::new(&poz[2]));
    let mut ast = asteptari(a)?;
    if ast.forma.is_none() {
        ast.forma = Some((16, 768));
    }
    println!("aduna_pachet: vechi {} + nou {} → {}", dv.display(), dn.display(), di.display());
    let mut refuz_iesire: Vec<String> = Vec::new();
    for d in [dv, dn] {
        if amestecate(di, d) {
            refuz_iesire.push(format!("ieșirea {} e (sau stă în) {}, ori invers: alege un dosar separat", di.display(), d.display()));
        }
    }
    if fs::canonicalize(dv).ok().is_some_and(|x| Some(x) == fs::canonicalize(dn).ok()) {
        refuz_iesire.push(String::from("dosarul vechi și cel nou sunt același dosar"));
    }
    if di.exists() {
        match fs::read_dir(di) {
            Ok(mut it) => {
                if it.next().is_some() {
                    refuz_iesire.push(format!("ieșirea {} există și nu e goală: nu scriu peste nimic", di.display()));
                }
            }
            Err(_) => refuz_iesire.push(format!("ieșirea {} există și nu e un dosar", di.display())),
        }
    }
    let (vechi, _subdosare_vechi) = listeaza(dv)?;
    let (nou, subdosare_nou) = listeaza(dn)?;
    let citeste_sume = |l: &[FisierDisc]| l.iter().find(|f| f.f.nume == "SHA256SUMS").and_then(|f| fs::read(&f.cale).ok());
    let (sv, sn) = (citeste_sume(&vechi), citeste_sume(&nou));
    let fv: Vec<_> = vechi.iter().map(|f| f.f.clone()).collect();
    let fnou: Vec<_> = nou.iter().map(|f| f.f.clone()).collect();
    let plan = planifica(&fv, sv.as_deref(), &fnou, sn.as_deref(), &subdosare_nou);
    // pachetul „închipuit”: fiecare fișier citit de unde vine
    let alese: Vec<FisierDisc> = plan.fisiere.iter().filter_map(|(n, s)| {
        let l = if *s == Sursa::Nou { &nou } else { &vechi };
        l.iter().find(|f| f.f.nume == *n).cloned()
    }).collect();
    println!("Planul:");
    for (n, s) in &plan.fisiere {
        println!("  {:<6} {}", if *s == Sursa::Nou { "nou" } else { "vechi" }, n);
    }
    if !plan.lasate.is_empty() {
        println!("  (din dosarul vechi rămân neatinse și nu intră: {})", plan.lasate.join(", "));
    }
    for b in &plan.bune {
        println!("  bun    {}", b);
    }
    for b in plan.refuzuri.iter().chain(&refuz_iesire) {
        println!("  REFUZ  {}", b);
    }
    if !plan.bun() || !refuz_iesire.is_empty() {
        println!("REFUZAT: {} motive (mai sus). N-am scris nimic.", plan.refuzuri.len() + refuz_iesire.len());
        return Ok(false);
    }
    let (f, l) = ast.forma.unwrap_or((0, 0));
    println!("Verificarea pachetului, înainte de copiere (forma cerută {} × {}):", f, l);
    let r = judeca(&alese, Vec::new(), ast.clone());
    tipareste(&r);
    if !r.bun() {
        println!("REFUZAT: {} motive (mai sus). N-am scris nimic.", r.refuzuri.len());
        return Ok(false);
    }
    // copierea
    fs::create_dir_all(di).map_err(|e| format!("{}: {}", di.display(), e))?;
    for fd in &alese {
        let tinta = di.join(&fd.f.nume);
        let tmp = di.join(format!("{}.incomplet", fd.f.nume));
        let s = copiaza(&fd.cale, &tmp)?;
        let (s2, _) = suma(&tmp, None)?;
        if s != fd.f.sha256 || s2 != fd.f.sha256 {
            println!("  REFUZ  {}: copia are altă sumă ({}… / {}…, sursa {}…); rămâne ca {}", fd.f.nume, &s[..12], &s2[..12],
                     &fd.f.sha256[..12], tmp.display());
            println!("REFUZAT: copia nu e la octet. Dosarul {} nu e bun.", di.display());
            return Ok(false);
        }
        if tinta.exists() {
            println!("  REFUZ  {} a apărut între timp în ieșire: nu scriu peste el; copia rămâne ca {}", tinta.display(), tmp.display());
            println!("REFUZAT: dosarul {} nu e bun.", di.display());
            return Ok(false);
        }
        fs::rename(&tmp, &tinta).map_err(|e| format!("{}: {}", tinta.display(), e))?;
        println!("  copiat {} ({} octeți, {}…)", fd.f.nume, fd.f.marime, &fd.f.sha256[..16]);
    }
    // a doua judecată, de pe disc
    println!("Verificarea dosarului scris ({}):", di.display());
    let (scrise, sub) = listeaza(di)?;
    let r2 = judeca(&scrise, sub, ast.clone());
    tipareste(&r2);
    let la_fel = scrise.len() == alese.len()
        && scrise.iter().zip(&alese).all(|(x, y)| x.f.nume == y.f.nume && x.f.sha256 == y.f.sha256 && x.f.marime == y.f.marime);
    if !la_fel {
        println!("  REFUZ  dosarul scris nu are exact fișierele alese, la octet");
    }
    if r2.bun() && la_fel {
        println!("BUN: {} fișiere puse laolaltă, la octet; dosarul se poate pune pe stick pentru noapte.", scrise.len());
        Ok(true)
    } else {
        println!("REFUZAT: dosarul scris nu trece. Nu-l pune pe stick.");
        Ok(false)
    }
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
