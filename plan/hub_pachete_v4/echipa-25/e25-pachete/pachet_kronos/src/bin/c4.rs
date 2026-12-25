//! `c4`: veriga C4 a conversației fără Python (`unelte/s217_conversatie_pas.py curata`; `pachet_kronos::c4`,
//! FORMAT.md §35). Citește aceleași fișiere ca unealta, din rădăcina depozitului Kronos, și scrie în `--iesire`:
//! `simboluri_conv_ec1.i16` (șirul, int16 little-endian, fără antet) și `curatare.json` (numărătorile, sumele).
//!
//! ```text
//! c4 --radacina <depozitul Kronos> --iesire <dosar nou> [--tokenizer date/ws/bpe_16384.json | <fișier .kgr>]
//! ```
//! Codul de ieșire: 0 = gata; 1 = căutarea pe text a găsit rânduri din cele 1.500 (ca unealta: nimic scris) sau eroare.

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::c4::{self, Intrari};
use pachet_kronos::json::Json;
use pachet_kronos::pyjson;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::tokenizer::Tokenizer;

const SURSA: &str = "lucru/conversatie_chat6/antrenare.jsonl";
const TINUT: &str = "docs/conversatie/ec1/conv_tinut_deoparte.jsonl";
const EXAMENE: [&str; 3] = ["docs/conversatie/examen_chat.json", "docs/conversatie/examen_calcule.json",
                            "docs/conversatie/examen_formulari.json"];
const R1: &str = "lucru/romana_raspunsuri/ascuns.jsonl";
const EXCLUSE: &str = "date/conversatie/surse_excluse.txt";

fn citeste(r: &Path, c: &str) -> Result<Vec<u8>, String> {
    fs::read(r.join(c)).map_err(|e| format!("{}: {}", c, e))
}

fn ruleaza(a: &[String]) -> Result<bool, String> {
    let arg = |n: &str| a.iter().position(|x| x == n).and_then(|i| a.get(i + 1)).cloned();
    let rad = PathBuf::from(arg("--radacina").ok_or("lipsește --radacina")?);
    let ies = PathBuf::from(arg("--iesire").ok_or("lipsește --iesire")?);
    if ies.exists() {
        return Err(format!("{} există deja (nu scriu peste)", ies.display()));
    }
    let tcale = arg("--tokenizer").unwrap_or_else(|| String::from("date/ws/bpe_16384.json"));
    let tb = fs::read(rad.join(&tcale)).or_else(|_| fs::read(&tcale)).map_err(|e| format!("{}: {}", tcale, e))?;
    let tok = if tb.starts_with(b"KGR1") { Tokenizer::din_kgr1(&tb)? } else {
        Tokenizer::din_json(std::str::from_utf8(&tb).map_err(|_| "tokenizerul nu e UTF-8")?)?
    };
    let (sursa, tinut, r1) = (citeste(&rad, SURSA)?, citeste(&rad, TINUT)?, citeste(&rad, R1)?);
    let ex: Vec<(String, Vec<u8>)> = EXAMENE.iter().map(|e| {
        let stem = Path::new(e).file_stem().unwrap().to_string_lossy().into_owned();
        citeste(&rad, e).map(|b| (stem, b))
    }).collect::<Result<_, _>>()?;
    let lista = String::from_utf8(citeste(&rad, EXCLUSE)?).map_err(|_| "surse_excluse.txt nu e UTF-8")?;
    let mut excluse = Vec::new();
    for n in lista.lines().map(str::trim).filter(|x| !x.is_empty()) {
        excluse.push(citeste(&rad, &format!("date/conversatie/{}", n))?);
    }
    let x = Intrari { sursa: &sursa, tinut: &tinut, examene: ex.iter().map(|(n, b)| (n.clone(), &b[..])).collect(), r1: &r1,
                      excluse: excluse.iter().map(|b| &b[..]).collect() };
    let o = c4::curata(&x, &tok)?;
    let ob = |v: &[(String, u64)]| Json::Obiect(v.iter().map(|(k, n)| (k.clone(), Json::Int(*n as i64))).collect());
    let cautare = Json::obiect(vec![
        ("rand_json_identic", Json::Int(o.cautare.rand_json_identic as i64)), ("cheie_identica", Json::Int(o.cautare.cheie_identica as i64)),
        ("prompt_si_raspuns_ca_subsir", Json::Int(o.cautare.prompt_si_raspuns_ca_subsir as i64)),
        ("exemple_subsir", Json::Lista(o.cautare.exemple_subsir.clone())),
    ]);
    eprintln!("cautare {}", pyjson::scrie_pe_rand(&cautare));
    eprintln!("scoase {} pastrate {}", pyjson::scrie_pe_rand(&ob(&o.motive)), o.pastrate);
    if !o.curat {
        eprintln!("CAUTAREA PE TEXT A GASIT RANDURI DIN CELE 1500");
        return Ok(false);
    }
    let sir = c4::octeti_int16(&o.simboluri);
    let mut ex_sume: Vec<(String, Json)> = EXAMENE.iter().zip(&ex).map(|(e, (_, b))| (e.to_string(), Json::Text(sha256_hex(b)))).collect();
    ex_sume.push((R1.to_string(), Json::Text(sha256_hex(&r1))));
    let rez = Json::obiect(vec![
        ("sursa", Json::obiect(vec![("fisier", Json::text(SURSA)), ("sha256", Json::Text(sha256_hex(&sursa))), ("inregistrari", Json::Int(o.inregistrari as i64))])),
        ("tinut_deoparte", Json::obiect(vec![("fisier", Json::text(TINUT)), ("sha256", Json::Text(sha256_hex(&tinut)))])),
        ("scoase_pe_motiv", ob(&o.motive)), ("scoase_total", Json::Int(o.motive.iter().map(|x| x.1 as i64).sum())),
        ("pastrate", Json::Int(o.pastrate as i64)), ("pastrate_unice", Json::Int(o.pastrate_unice as i64)),
        ("pastrate_pe_fel", ob(&o.pastrate_pe_fel)),
        ("informativ_bucata_de_6_cu_textele_R1_ramase", Json::Int(o.informativ_r1_text as i64)),
        ("cautare_pe_text_inainte_de_codificare", cautare),
        ("simboluri", Json::Int(o.simboluri.len() as i64)), ("endoftext", Json::Int(o.endoftext as i64)),
        ("id_endoftext", Json::Int(o.id_endoftext as i64)), ("inregistrari_texte_unice", Json::Int(o.texte_unice as i64)),
        ("sha256_sir_int16_le", Json::Text(sha256_hex(&sir))),
        ("tokenizer", Json::obiect(vec![("fisier", Json::Text(tcale.clone())), ("sha256", Json::Text(sha256_hex(&tb)))])),
        ("examene_sha256", Json::Obiect(ex_sume)),
        ("facut", Json::text("pachet_kronos c4 (veriga C4 fără Python; aceleași câmpuri ca curatare.json al uneltei, fără cache și secunde)")),
    ]);
    fs::create_dir_all(&ies).map_err(|e| e.to_string())?;
    fs::write(ies.join("simboluri_conv_ec1.i16"), &sir).map_err(|e| e.to_string())?;
    fs::write(ies.join("curatare.json"), pyjson::scrie(&rez)).map_err(|e| e.to_string())?;
    eprintln!("gata: {} simboluri, {} păstrate, sha256 {}", o.simboluri.len(), o.pastrate, sha256_hex(&sir));
    Ok(true)
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    match ruleaza(&a) {
        Ok(true) => {}
        Ok(false) => std::process::exit(1),
        Err(e) => {
            eprintln!("eroare: {}", e);
            std::process::exit(1);
        }
    }
}
