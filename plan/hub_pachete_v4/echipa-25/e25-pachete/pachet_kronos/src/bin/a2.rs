//! `a2`: a doua noapte pe ferestre nevăzute, fără Python (ca `unelte/pachet_os_a2.py`, Kronos `df6b791`).
//!
//! ```text
//! cargo run --release --bin a2 -- reordoneaza --din-pachet <dosar> --prag 2812896 --samanta 2230
//!     [--start model.kgr] --iesire <dosar nou> [--radacina <clona Kronos>] [--randuri windows|linux]
//! cargo run --release --bin a2 -- verifica --pachet <dosar nou> --din-pachet <dosar> --prag 2812896 --samanta 2230
//!     [--vazute 2807136]
//! ```
//! `--radacina`: căile scrise în rețetă (`ordine`, `start.forma_ca_la`) sunt relative la ea, ca la unealtă (care le scrie
//! relativ la depozitul ei); fără ea, sau în afara ei, calea așa cum a fost dată. `--randuri`: `windows` (implicit:
//! `\r\n`, ca pachetele de azi) sau `linux`. `verifica` iese cu 0 dacă pachetul e bun, cu 1 dacă nu.

use std::fs;
use std::path::{Path, PathBuf};
use std::time::Instant;

use pachet_kronos::a2;
use pachet_kronos::json::Json;
use pachet_kronos::pyjson::{self, cale_posix};
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::Randuri;

fn arg(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1)).cloned()
}

fn cere(a: &[String], nume: &str) -> Result<String, String> {
    arg(a, nume).ok_or_else(|| format!("lipsește {}", nume))
}

fn citeste(p: &Path) -> Result<Vec<u8>, String> {
    fs::read(p).map_err(|e| format!("{}: {}", p.display(), e))
}

/// `Path.resolve()` fără `strict`: partea care există, canonică, plus restul.
fn rezolva(p: &Path) -> PathBuf {
    if let Ok(c) = fs::canonicalize(p) {
        return c;
    }
    match (p.parent(), p.file_name()) {
        (Some(d), Some(n)) if !d.as_os_str().is_empty() => rezolva(d).join(n),
        _ => std::env::current_dir().map(|d| d.join(p)).unwrap_or_else(|_| p.to_path_buf()),
    }
}

/// `pa._rel(p)`: relativ la rădăcină, dacă e în ea; altfel `Path(p).as_posix()`.
fn rel(p: &Path, radacina: Option<&Path>) -> String {
    if let Some(r) = radacina {
        if let Ok(s) = rezolva(p).strip_prefix(rezolva(r)) {
            return cale_posix(&s.to_string_lossy());
        }
    }
    cale_posix(&p.to_string_lossy())
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let cod = match a.get(1).map(|s| s.as_str()) {
        Some("reordoneaza") => reordoneaza(&a[2..]),
        Some("verifica") => verifica(&a[2..]),
        _ => Err(String::from("comenzi: reordoneaza | verifica (vezi începutul lui src/bin/a2.rs)")),
    };
    match cod {
        Ok(c) => std::process::exit(c),
        Err(e) => {
            eprintln!("{}", e);
            std::process::exit(2);
        }
    }
}

fn reordoneaza(a: &[String]) -> Result<i32, String> {
    let din = PathBuf::from(cere(a, "--din-pachet")?);
    let prag: u64 = cere(a, "--prag")?.parse().map_err(|_| "--prag nu e un număr")?;
    let samanta: i128 = cere(a, "--samanta")?.parse().map_err(|_| "--samanta nu e un număr")?;
    let iesire = PathBuf::from(cere(a, "--iesire")?);
    let radacina = arg(a, "--radacina").map(PathBuf::from);
    let r = match arg(a, "--randuri").as_deref() {
        None | Some("windows") => Randuri::Windows,
        Some("linux") => Randuri::Linux,
        Some(x) => return Err(format!("--randuri {}: știu windows sau linux", x)),
    };
    if iesire.exists() {
        return Err(format!("{} există deja: nu scriu peste el", iesire.display()));
    }
    let start_cale = arg(a, "--start").map(PathBuf::from);
    let start_oct = match &start_cale {
        Some(p) => Some(citeste(p)?),
        None => None,
    };
    let sv = din.join("start_f32.kgr");
    let start_vechi = if sv.is_file() { Some(citeste(&sv)?) } else { None };
    let (fer, ix, fm, rt) = (
        citeste(&din.join("ferestre.bin"))?,
        citeste(&din.join("index.json"))?,
        citeste(&din.join("FORMAT.md"))?,
        citeste(&din.join("reteta.json"))?,
    );
    let din_rel = rel(&din, radacina.as_deref());
    let forma_ca_la = rel(&sv, radacina.as_deref());
    let start_din = start_cale.as_ref().map(|p| cale_posix(&p.to_string_lossy()));
    let t0 = Instant::now();
    let intrare = a2::Intrare {
        ferestre: &fer,
        index: &ix,
        format_md: &fm,
        reteta: &rt,
        start_vechi: start_vechi.as_deref(),
        prag,
        samanta,
        din_rel: &din_rel,
        start: start_oct.as_deref().map(|o| a2::StartNou {
            octeti: o,
            din: start_din.as_deref().unwrap_or(""),
            forma_ca_la: &forma_ca_la,
        }),
    };
    let fisiere = a2::reordoneaza(&intrare, r)?;
    fs::create_dir_all(&iesire).map_err(|e| format!("{}: {}", iesire.display(), e))?;
    for (n, b) in &fisiere {
        fs::write(iesire.join(n), b).map_err(|e| format!("{}: {}", n, e))?;
    }
    let n = pachet_kronos::Ferestre::citeste(&fer)?.inceputuri.len() as i64;
    let reteta = fisiere.iter().find(|(x, _)| x == "reteta.json").map(|(_, b)| b.clone()).unwrap_or_default();
    let start_info = if start_oct.is_some() {
        pachet_kronos::json::citeste(&String::from_utf8_lossy(&reteta))?.cheie("start").cloned().unwrap_or(Json::Nul)
    } else {
        Json::Nul
    };
    let sume: Vec<(String, Json)> = fisiere
        .iter()
        .filter(|(x, _)| x != "SHA256SUMS")
        .map(|(x, b)| (x.clone(), Json::Text(sha256_hex(b))))
        .collect();
    let raport = Json::obiect(vec![
        ("iesire", Json::Text(rel(&iesire, radacina.as_deref()))),
        ("ferestre", Json::Int(n)),
        ("prag", Json::Int(prag as i64)),
        ("nevazute_intai", Json::Int(n - prag as i64)),
        ("samanta", Json::Int(samanta as i64)),
        ("secunde", Json::Real((t0.elapsed().as_secs_f64() * 10.0).round() / 10.0)),
        ("start", start_info),
        ("sha256", Json::Obiect(sume)),
    ]);
    println!("{}", pyjson::scrie(&raport));
    Ok(0)
}

fn verifica(a: &[String]) -> Result<i32, String> {
    let pach = PathBuf::from(cere(a, "--pachet")?);
    let din = PathBuf::from(cere(a, "--din-pachet")?);
    let prag: u64 = cere(a, "--prag")?.parse().map_err(|_| "--prag nu e un număr")?;
    let samanta: i128 = cere(a, "--samanta")?.parse().map_err(|_| "--samanta nu e un număr")?;
    let vazute: Option<u64> = match arg(a, "--vazute") {
        Some(v) => Some(v.parse().map_err(|_| "--vazute nu e un număr")?),
        None => None,
    };
    let mut fis: Vec<(String, Vec<u8>)> = Vec::new();
    for e in fs::read_dir(&pach).map_err(|e| format!("{}: {}", pach.display(), e))? {
        let e = e.map_err(|e| e.to_string())?;
        if e.path().is_file() {
            fis.push((e.file_name().to_string_lossy().into_owned(), citeste(&e.path())?));
        }
    }
    let refs: Vec<(&str, &[u8])> = fis.iter().map(|(n, b)| (n.as_str(), b.as_slice())).collect();
    let (fer, ix, fm, rt) = (
        citeste(&din.join("ferestre.bin"))?,
        citeste(&din.join("index.json"))?,
        citeste(&din.join("FORMAT.md"))?,
        citeste(&din.join("reteta.json"))?,
    );
    let rap = a2::verifica(&a2::IntrareVerifica {
        pachet: &refs,
        ferestre_vechi: &fer,
        index_vechi: &ix,
        format_vechi: &fm,
        reteta_veche: &rt,
        prag,
        samanta,
        vazute,
    })?;
    println!("{}", pyjson::scrie(&rap));
    Ok(if rap.cheie("ok") == Some(&Json::Bool(true)) { 0 } else { 1 })
}
