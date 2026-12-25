#![allow(dead_code)]
//! Ce folosesc împreună `tests/noapte.rs` și `tests/aduna.rs`: un pachet mic bun de o noapte, făcut din dosarul `a2/jumatate`
//! al uneltei Kronos (rețeta mutată pe un model mic, ca unealta) și un `start_f32.kgr` de forma aceea.

use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::noapte::{parametri_gpt, tensori_asteptati};
use pachet_kronos::pyjson;
use pachet_kronos::reteta;
use pachet_kronos::sha256::sha256_hex;

pub fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

pub fn kgr_text(o: &mut Vec<u8>, s: &str) {
    o.extend_from_slice(&(s.len() as u64).to_le_bytes());
    o.extend_from_slice(s.as_bytes());
}

/// Un `start_f32.kgr` kronos_gpt F32 de forma dată (numerele: mici, finite; `nan` = unul NaN).
pub fn start(l: u64, h: u64, e: u64, ctx: u64, v: u64, nan: bool) -> Vec<u8> {
    let chei: Vec<(&str, Json)> = vec![
        ("arhitectura", Json::text("kronos_gpt")), ("fel", Json::text("f32")), ("sursa", Json::text("proba e25-pachete (nu un model)")),
        ("n_straturi", Json::Int(l as i64)), ("n_capete", Json::Int(h as i64)), ("n_emb", Json::Int(e as i64)),
        ("context", Json::Int(ctx as i64)), ("vocabular", Json::Int(v as i64)), ("cap_legat", Json::Int(1)),
        ("kronos.setari", Json::text("{}")), ("kronos.vocabular", Json::text("[]")), ("kronos.ordine", Json::text("[]")),
    ];
    let t = tensori_asteptati(l, e, v, ctx);
    let mut o = Vec::new();
    o.extend_from_slice(b"KGR1");
    o.extend_from_slice(&1u32.to_le_bytes());
    o.extend_from_slice(&(chei.len() as u64).to_le_bytes());
    o.extend_from_slice(&(t.len() as u64).to_le_bytes());
    for (k, val) in &chei {
        kgr_text(&mut o, k);
        match val {
            Json::Int(x) => {
                o.extend_from_slice(&1u32.to_le_bytes());
                o.extend_from_slice(&x.to_le_bytes());
            }
            Json::Text(s) => {
                o.extend_from_slice(&3u32.to_le_bytes());
                kgr_text(&mut o, s);
            }
            _ => unreachable!(),
        }
    }
    let mut loc = 0u64;
    for (n, f) in &t {
        kgr_text(&mut o, n);
        o.extend_from_slice(&(f.len() as u32).to_le_bytes());
        for x in f {
            o.extend_from_slice(&x.to_le_bytes());
        }
        o.extend_from_slice(&0u32.to_le_bytes());
        o.extend_from_slice(&loc.to_le_bytes());
        loc += 4 * f.iter().product::<u64>();
    }
    while o.len() % 32 != 0 {
        o.push(0);
    }
    let p = parametri_gpt(l, e, v, ctx);
    assert_eq!(loc, 4 * p);
    for i in 0..p {
        let x: f32 = if nan && i == p / 2 { f32::NAN } else { ((i % 97) as f32 - 48.0) * 1e-3 };
        o.extend_from_slice(&x.to_le_bytes());
    }
    o
}

pub fn reteta_mica(j: &mut Json, l: i64, h: i64, e: i64, lot: Option<i64>) {
    let mut a = j.cheie("argumente").unwrap().clone();
    // intrarea probei din runda a doua avea „en=0.4, wiki=…” (cu spațiu): comanda lipită cu spații ar avea un cuvânt
    // pe care OS-ul nu-l știe; în pachetul bun îl scoatem (stricarea „amestec_cu_spatiu” din tests/noapte.rs îl pune la loc)
    if let Some(t) = a.cheie("amestec").and_then(|x| x.ca_text()).map(|t| t.replace(' ', "")) {
        a.pune("amestec", Json::Text(t));
    }
    a.pune("straturi", Json::Int(l));
    a.pune("capete", Json::Int(h));
    a.pune("n_emb", Json::Int(e));
    if let Some(x) = lot {
        a.pune("lot", Json::Int(x));
    }
    let mut s = reteta::setari_model(&a).unwrap();
    s.pune("cale_tokenizer", Json::text(reteta::TOKENIZER));
    s.pune("dispozitiv", a.cheie("dispozitiv").unwrap().clone());
    j.pune("comanda_windows", Json::Text(format!("python -X utf8 unelte/laborator_date.py {}", reteta::argv_din(&a).join(" "))));
    j.pune("setari_model", s);
    j.pune("argumente", a);
}

pub fn citeste_json(p: &Path) -> Json {
    json::citeste(&std::fs::read_to_string(p).unwrap()).unwrap()
}

/// Refă sumele: `reteta.json` → `sha256` (pentru fișierele pe care le are deja) și `SHA256SUMS` (toate fișierele).
pub fn refa_sume(d: &Path, fara: &[&str]) {
    let mut r = citeste_json(&d.join("reteta.json"));
    if let Some(Json::Obiect(s)) = r.cheie("sha256").cloned() {
        let nou: Vec<(String, Json)> = s.iter().map(|(n, _)| (n.clone(), Json::Text(sha256_hex(&std::fs::read(d.join(n)).unwrap())))).collect();
        r.pune("sha256", Json::Obiect(nou));
    }
    std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
    let mut nume: Vec<String> = std::fs::read_dir(d).unwrap().filter_map(|e| {
        let e = e.unwrap();
        if e.file_type().unwrap().is_file() { Some(e.file_name().into_string().unwrap()) } else { None }
    }).filter(|n| n != "SHA256SUMS" && !fara.contains(&n.as_str())).collect();
    nume.sort();
    let mut s = String::new();
    for n in nume {
        s.push_str(&format!("{}  {}\n", sha256_hex(&std::fs::read(d.join(&n)).unwrap()), n));
    }
    std::fs::write(d.join("SHA256SUMS"), s).unwrap();
}

pub fn pachet_bun(nume: &str) -> PathBuf {
    let d = std::env::temp_dir().join(format!("verifica_noapte_{}_{}", std::process::id(), nume));
    let _ = std::fs::remove_dir_all(&d);
    std::fs::create_dir_all(&d).unwrap();
    let src = aur().join("a2/jumatate");
    for f in ["FORMAT.md", "ferestre.bin", "index.json", "reteta.json"] {
        std::fs::copy(src.join(f), d.join(f)).unwrap();
    }
    let mut r = citeste_json(&d.join("reteta.json"));
    reteta_mica(&mut r, 2, 4, 32, None);
    std::fs::write(d.join("reteta.json"), pyjson::scrie(&r)).unwrap();
    std::fs::write(d.join("start_f32.kgr"), start(2, 4, 32, 16, 64, false)).unwrap();
    refa_sume(&d, &[]);
    d
}

