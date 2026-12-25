//! `masura_fire`: „câtă conversație adevărată e” în `fire.jsonl` (ieșirea programului `discutii`), ca Kronos să aibă
//! cifre când hotărăște amestecul `conversatie-2` (runda a douăsprezecea, nota centrului 11:16 punctul 3; DISCUTII.md §7).
//!
//! ```text
//! cargo run --release --bin masura_fire -- fire.jsonl [--tokenizer mic_f32.kgr | bpe_16384.json] [--prag-cuvinte 20]
//! ```
//! Scrie pe ecran un JSON (doar numere: nici texte, nici titluri). Un răspuns „adevărat” = unul care nu e al celui care a
//! întrebat și are **peste** `--prag-cuvinte` cuvinte (cuvânt = bucată despărțită de spații albe). Pe trei mulțimi:
//! toate firele, cele cu anul ≤ 2022 și cele fără an, apoi pe Oracol / Cafenea (după numele paginii).

use std::fs;

use pachet_kronos::json::{self, Json};
use pachet_kronos::tokenizer::Tokenizer;

#[derive(Default)]
struct Grup {
    fire: u64,
    fire_cu_raspuns_lung: u64,
    raspunsuri: u64,
    raspunsuri_lungi: u64,
    raspunsuri_de_la_intrebator: u64,
    cuvinte_intrebari: Vec<u64>,
    cuvinte_raspunsuri: Vec<u64>,
    cuvinte_fire_bune: u64,
    simboluri_fire_bune: u64,
}

fn cuvinte(t: &str) -> u64 {
    t.split_whitespace().count() as u64
}

fn quantila(v: &[u64], q: f64) -> u64 {
    if v.is_empty() {
        return 0;
    }
    let mut s = v.to_vec();
    s.sort_unstable();
    s[(((s.len() - 1) as f64) * q).round() as usize]
}

fn json_grup(g: &Grup) -> String {
    let medie = |v: &[u64]| if v.is_empty() { 0.0 } else { v.iter().sum::<u64>() as f64 / v.len() as f64 };
    format!(
        "{{\"fire\": {}, \"fire_cu_raspuns_lung\": {}, \"raspunsuri\": {}, \"raspunsuri_lungi\": {}, \"raspunsuri_de_la_intrebator\": {}, \"cuvinte_intrebare\": {{\"mediana\": {}, \"p90\": {}, \"medie\": {:.1}}}, \"cuvinte_raspuns\": {{\"mediana\": {}, \"p90\": {}, \"medie\": {:.1}}}, \"cuvinte_in_firele_cu_raspuns_lung\": {}, \"simboluri_in_firele_cu_raspuns_lung\": {}}}",
        g.fire, g.fire_cu_raspuns_lung, g.raspunsuri, g.raspunsuri_lungi, g.raspunsuri_de_la_intrebator,
        quantila(&g.cuvinte_intrebari, 0.5), quantila(&g.cuvinte_intrebari, 0.9), medie(&g.cuvinte_intrebari),
        quantila(&g.cuvinte_raspunsuri, 0.5), quantila(&g.cuvinte_raspunsuri, 0.9), medie(&g.cuvinte_raspunsuri),
        g.cuvinte_fire_bune, g.simboluri_fire_bune)
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let fisier = a.first().filter(|x| !x.starts_with("--")).ok_or("masura_fire <fire.jsonl> [--tokenizer f] [--prag-cuvinte 20]")?;
    let arg = |n: &str| a.iter().position(|x| x == n).and_then(|i| a.get(i + 1)).cloned();
    let prag: u64 = arg("--prag-cuvinte").map(|x| x.parse().map_err(|_| String::from("--prag-cuvinte"))).transpose()?.unwrap_or(20);
    let tok = match arg("--tokenizer") {
        Some(p) => {
            let b = fs::read(&p).map_err(|e| format!("{}: {}", p, e))?;
            Some(if p.ends_with(".kgr") { Tokenizer::din_kgr1(&b)? } else {
                Tokenizer::din_json(std::str::from_utf8(&b).map_err(|_| String::from("tokenizerul nu e UTF-8"))?)?
            })
        }
        None => None,
    };
    let text = fs::read_to_string(fisier).map_err(|e| format!("{}: {}", fisier, e))?;
    // 0 toate, 1 până în 2022, 2 fără an, 3 oracol, 4 cafenea
    let mut g: Vec<Grup> = (0..5).map(|_| Grup::default()).collect();
    for (nr, r) in text.lines().enumerate().filter(|(_, r)| !r.trim().is_empty()) {
        let v = json::citeste(r).map_err(|e| format!("rândul {}: {}", nr + 1, e))?;
        let t = |k: &str| v.cheie(k).and_then(|x| x.ca_text()).map(String::from).ok_or_else(|| format!("rândul {}: lipsește {}", nr + 1, k));
        let pagina = t("pagina")?;
        let intrebare = t("intrebare")?;
        let an = v.cheie("an").and_then(|x| x.ca_i64());
        let rasp = match v.cheie("raspunsuri") {
            Some(Json::Lista(l)) => l.clone(),
            _ => return Err(format!("rândul {}: lipsește raspunsuri", nr + 1)),
        };
        let mut ce = vec![0usize];
        match an {
            Some(x) if x <= 2022 => ce.push(1),
            None => ce.push(2),
            _ => {}
        }
        if pagina.starts_with("Wikipedia:Oracol") {
            ce.push(3);
        } else if pagina.starts_with("Wikipedia:Cafenea") {
            ce.push(4);
        }
        let mut lungi = 0u64;
        let mut cuv_rasp = Vec::new();
        let mut de_la_intrebator = 0u64;
        let mut tot_cuv = cuvinte(&intrebare);
        let mut tot_text = intrebare.clone();
        for x in &rasp {
            let rt = x.cheie("text").and_then(|y| y.ca_text()).ok_or_else(|| format!("rândul {}: răspuns fără text", nr + 1))?;
            let al_lui = matches!(x.cheie("de_la_intrebator"), Some(Json::Bool(true)));
            let c = cuvinte(rt);
            tot_cuv += c;
            tot_text.push('\n');
            tot_text.push_str(rt);
            if al_lui {
                de_la_intrebator += 1;
            } else {
                cuv_rasp.push(c);
                if c > prag {
                    lungi += 1;
                }
            }
        }
        let simb = if lungi > 0 { tok.as_ref().map_or(0, |t| t.codifica(&tot_text).len() as u64) } else { 0 };
        for &i in &ce {
            let x = &mut g[i];
            x.fire += 1;
            x.raspunsuri += cuv_rasp.len() as u64;
            x.raspunsuri_lungi += lungi;
            x.raspunsuri_de_la_intrebator += de_la_intrebator;
            x.cuvinte_intrebari.push(cuvinte(&intrebare));
            x.cuvinte_raspunsuri.extend(&cuv_rasp);
            if lungi > 0 {
                x.fire_cu_raspuns_lung += 1;
                x.cuvinte_fire_bune += tot_cuv;
                x.simboluri_fire_bune += simb;
            }
        }
    }
    println!(
        "{{\n \"ce_este\": \"masura_fire: câtă conversație adevărată (răspuns de peste {} cuvinte, al altcuiva decât cel care a întrebat)\",\n \"prag_cuvinte\": {},\n \"tokenizer\": {},\n \"toate\": {},\n \"pana_in_2022\": {},\n \"fara_an\": {},\n \"oracol\": {},\n \"cafenea\": {}\n}}",
        prag, prag, tok.is_some(), json_grup(&g[0]), json_grup(&g[1]), json_grup(&g[2]), json_grup(&g[3]), json_grup(&g[4]));
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("eroare: {}", e);
        std::process::exit(1);
    }
}
