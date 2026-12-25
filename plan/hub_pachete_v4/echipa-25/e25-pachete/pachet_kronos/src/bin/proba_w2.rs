//! `proba_w2` (runda 18, partea a doua, `../../RAMASE.md` §7): proba de 40 de felii din textul W2 pe care l-a învățat deja
//! Kronos, pentru cititorii Laboratorului — direct din cele două parquet publice (`wikimedia/wikipedia` `20231101.ro`),
//! cu cititorul nostru de Parquet, fără Python.
//!
//! ```text
//! proba_w2 --parquet train-00000-of-00002.parquet --parquet train-00001-of-00002.parquet --samanta <S> --iesire <dosar gol>
//!          [--felii 40] [--cuvinte 40000] [--fara afara.tsv] [--octeti-invatati N [--crlf] [--octeti-doriti D] [--scrie-invatat F]] [--brut]
//! ```
//! 1. Rândurile, în ordinea fișierelor date (unealta lui Kronos le ia în ordinea `sorted`), trec prin aceeași curățare ca
//!    `wikipedia_ro` (`pachet_kronos::curatare`: normalizare, prea scurte, stricate, dubluri, validarea 1 %). Rămân doar
//!    textele din `antrenare` — ce a văzut Kronos. `--brut`: textul din parquet așa cum e, fără curățare.
//! 2. `--octeti-invatati N`: doar începutul lui `antrenare.txt` până la N octeți (amestecul W2 ia **începutul** fiecărei
//!    surse; N îl dă `info.json` al amestecului), un text numărându-se cu tot cu `\n<|endoftext|>\n` (`--crlf`: fiecare
//!    `\n` = 2 octeți, ca fișierele scrise pe Windows). Fără N: toată antrenarea. **N trebuie să cadă exact pe sfârșitul
//!    unui text** (altfel nu e tăietura amestecului: programul refuză, cod 1, fără să scrie nimic, și spune dacă N ar cădea
//!    exact în celălalt fel de rânduri). Manifestul primește `invatat`: textele, octeții, SHA-256 al bucății (aceeași sumă ca
//!    a octeților `wikipedia_ro` din `antrenare.txt` al amestecului, dacă copia publică + curățarea noastră dau aceiași
//!    octeți), primul și ultimul id. `--octeti-doriti D` (`info.json` → `octeti_doriti`): se verifică și cu funcția
//!    amestecului (`amestec::inceputul(antrenarea, D)`), care trebuie să dea exact N octeți. `--scrie-invatat F`: bucata
//!    însăși (cei N octeți, ca în `antrenare.txt`), într-un fișier nou (nu scrie peste unul care există), ca alte numărători
//!    să se facă pe exact textul văzut.
//! 3. `--fara`: id-urile din prima coloană (de ex. articolele cu `AFARA-automat`) nu intră în felii.
//! 4. Feliile: texte întregi, fiecare de cel puțin `--cuvinte` cuvinte (`len(text.split())`); se trag `--felii` cu
//!    `random.Random(S).sample(range(n), k)`.
//! Ce scrie (nu scrie peste nimic): `felia-NNNN.jsonl` pentru fiecare felie trasă (`{"id", "title", "text"}`, numărul feliei
//! de la 1), `felii.tsv` (toate feliile: număr, texte, cuvinte, primul și ultimul id) și `manifest.json` (sursele cu SHA-256,
//! regulile, sămânța, ordinea tragerii, sumele feliilor). Pe ecran doar numere.

use std::collections::HashSet;
use std::io::Write;
use std::path::PathBuf;

use pachet_kronos::curatare::{self, Curatare, Rezultat, SEPARATOR};
use pachet_kronos::json::Json;
use pachet_kronos::proba_felii::Taietura;
use pachet_kronos::sha256::{hex, sha256_hex, Sha256};
use pachet_kronos::{amestec, parquet, proba_felii, pyjson};

struct Text {
    id: String,
    titlu: String,
    text: String,
    cuvinte: usize,
}

fn utf8(b: Vec<u8>, ce: &str) -> Result<String, String> {
    String::from_utf8(b).map_err(|_| format!("{}: nu e UTF-8", ce))
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mut pq, mut samanta, mut ies, mut k, mut tinta, mut fara, mut octeti_inv) =
        (Vec::new(), None, None, 40u64, 40_000usize, None, None);
    let (mut crlf, mut brut, mut doriti, mut scrie_inv) = (false, false, None, None::<PathBuf>);
    let mut i = 0;
    while i < a.len() {
        match a[i].as_str() {
            "--crlf" => {
                crlf = true;
                i += 1;
                continue;
            }
            "--brut" => {
                brut = true;
                i += 1;
                continue;
            }
            _ => {}
        }
        let v = a.get(i + 1).cloned().ok_or_else(|| format!("{} cere o valoare", a[i]))?;
        let nr = |x: &str| x.parse::<u64>().map_err(|_| format!("{} cere un număr", a[i]));
        match a[i].as_str() {
            "--parquet" => pq.push(v),
            "--samanta" => samanta = Some(v.parse::<i128>().map_err(|_| String::from("--samanta cere un număr întreg"))?),
            "--iesire" => ies = Some(PathBuf::from(v)),
            "--felii" => k = nr(&v)?,
            "--cuvinte" => tinta = nr(&v)? as usize,
            "--fara" => fara = Some(v),
            "--octeti-invatati" => octeti_inv = Some(nr(&v)?),
            "--octeti-doriti" => doriti = Some(nr(&v)?),
            "--scrie-invatat" => scrie_inv = Some(PathBuf::from(v)),
            x => return Err(format!("argument necunoscut: {}", x)),
        }
        i += 2;
    }
    if pq.is_empty() {
        return Err(String::from("lipsește --parquet"));
    }
    if (crlf || doriti.is_some() || scrie_inv.is_some()) && octeti_inv.is_none() {
        return Err(String::from("--crlf, --octeti-doriti și --scrie-invatat merg doar cu --octeti-invatati N"));
    }
    if let Some(f) = &scrie_inv {
        if f.exists() {
            return Err(format!("{} există deja: nu scriu peste el", f.display()));
        }
    }
    // bucata scrisă întâi sub alt nume și redenumită doar dacă tăietura e bună (altfel se șterge)
    let scrie_tmp = scrie_inv.as_ref().map(|f| { let mut t = f.clone().into_os_string(); t.push(".partial"); PathBuf::from(t) });
    let mut f_inv = match &scrie_tmp {
        Some(t) => Some(std::io::BufWriter::new(std::fs::File::create(t).map_err(|e| format!("{}: {}", t.display(), e))?)),
        None => None,
    };
    if brut && octeti_inv.is_some() {
        return Err(String::from("--octeti-invatati nu merge cu --brut (N numără textul curățat)"));
    }
    let samanta = samanta.ok_or("lipsește --samanta (se scrie și în citire.md)")?;
    let ies = ies.ok_or("lipsește --iesire")?;
    if ies.join("manifest.json").exists() || ies.join("felii.tsv").exists() {
        return Err(format!("{} are deja o probă: nu scriu peste ea", ies.display()));
    }
    let fara: HashSet<String> = match &fara {
        Some(f) => std::fs::read_to_string(f).map_err(|e| format!("{}: {}", f, e))?
            .lines().filter_map(|r| r.split(['\t', ' ']).next()).filter(|x| !x.is_empty() && !x.starts_with('#'))
            .map(String::from).collect(),
        None => HashSet::new(),
    };
    // 1. citirea și curățarea, în ordine
    let sursa = curatare::sursa("wikipedia_ro").ok_or("lipsește sursa wikipedia_ro")?;
    let mut cur = Curatare::noua(sursa);
    let mut surse = Vec::new();
    let mut texte: Vec<Text> = Vec::new();
    let (mut octeti_antr, mut scoase_fara, mut randuri) = (0u64, 0u64, 0u64);
    let mut tai = Taietura::default();
    let mut suma = Sha256::new();
    let (mut primul_id, mut ultimul_id, mut primul_neinvatat) = (None::<String>, None::<String>, None::<String>);
    // pentru `--octeti-doriti`: antrenarea (în felul ales) până la primul text care trece de D, ca s-o taie `inceputul`
    let mut inceput: Vec<u8> = Vec::new();
    let mut inceput_gata = false;
    for f in &pq {
        let d = std::fs::read(f).map_err(|e| format!("{}: {}", f, e))?;
        surse.push(Json::obiect(vec![("fisier", Json::Text(pyjson::nume_cale(f))), ("octeti", Json::Int(d.len() as i64)),
            ("sha256", Json::Text(sha256_hex(&d)))]));
        let ids = parquet::coloana_text(&d, "id")?;
        let titluri = parquet::coloana_text(&d, "title")?;
        let txt = parquet::coloana_text(&d, "text")?;
        drop(d);
        if ids.len() != txt.len() || titluri.len() != txt.len() {
            return Err(format!("{}: coloanele au lungimi diferite", f));
        }
        for ((id, ti), tx) in ids.into_iter().zip(titluri).zip(txt) {
            randuri += 1;
            let id = utf8(id, f)?;
            let ti = utf8(ti, f)?;
            let tx = utf8(tx, f)?;
            let text = if brut {
                tx
            } else {
                match cur.adauga(&curatare::din_coloane(&[&tx])) {
                    Some(Rezultat::Antrenare(o)) => {
                        let nl = o.iter().filter(|&&c| c == b'\n').count() as u64;
                        octeti_antr += o.len() as u64 + if crlf { nl } else { 0 };
                        if let Some(n) = octeti_inv {
                            let forma = || -> Vec<u8> {
                                if !crlf {
                                    return o.clone();
                                }
                                let mut v = Vec::with_capacity(o.len() + nl as usize);
                                for &c in &o {
                                    if c == b'\n' {
                                        v.push(b'\r');
                                    }
                                    v.push(c);
                                }
                                v
                            };
                            let intra = tai.adauga(n, o.len() as u64, nl, crlf);
                            if let Some(d) = doriti {
                                if !inceput_gata {
                                    inceput.extend_from_slice(&forma());
                                    inceput_gata = inceput.len() as u64 > d;
                                }
                            }
                            if !intra {
                                if primul_neinvatat.is_none() {
                                    primul_neinvatat = Some(id.clone());
                                }
                                continue;
                            }
                            let b = forma();
                            suma.actualizeaza(&b);
                            if let Some(w) = f_inv.as_mut() {
                                w.write_all(&b).map_err(|e| e.to_string())?;
                            }
                            if primul_id.is_none() {
                                primul_id = Some(id.clone());
                            }
                            ultimul_id = Some(id.clone());
                        }
                        let s = utf8(o, f)?;
                        let fin = s.len() - SEPARATOR.len() - 2;
                        String::from(&s[..fin])
                    }
                    _ => continue,
                }
            };
            if fara.contains(&id) {
                scoase_fara += 1;
                continue;
            }
            let cuvinte = text.split_whitespace().count();
            texte.push(Text { id, titlu: ti, text, cuvinte });
        }
    }
    // tăietura: N trebuie să cadă exact pe sfârșitul unui text
    let mut invatat = None;
    if let Some(w) = f_inv.take() {
        w.into_inner().map_err(|e| e.to_string())?.sync_all().map_err(|e| e.to_string())?;
    }
    let r = taietura(octeti_inv, crlf, doriti, &tai, &mut suma, primul_id, ultimul_id, primul_neinvatat, &inceput);
    drop(inceput);
    match (&r, &scrie_tmp, &scrie_inv) {
        (Ok(_), Some(t), Some(f)) => std::fs::rename(t, f).map_err(|e| format!("{}: {}", f.display(), e))?,
        (Err(_), Some(t), _) => { let _ = std::fs::remove_file(t); }
        _ => {}
    }
    if let Some(j) = r? {
        invatat = Some(j);
    }
    // 2. feliile și tragerea
    let cuv: Vec<usize> = texte.iter().map(|t| t.cuvinte).collect();
    let felii = proba_felii::taie(&cuv, tinta);
    let n = felii.len() as u64;
    let trase = proba_felii::trage(n, k.min(n), samanta)?;
    std::fs::create_dir_all(&ies).map_err(|e| format!("{}: {}", ies.display(), e))?;
    let mut tsv = String::from("felia\ttexte\tcuvinte\tprimul_id\tultimul_id\n");
    for (nr, &(a0, a1)) in felii.iter().enumerate() {
        let c: usize = cuv[a0..a1].iter().sum();
        tsv += &format!("{}\t{}\t{}\t{}\t{}\n", nr + 1, a1 - a0, c, texte[a0].id, texte[a1 - 1].id);
    }
    let mut sortate = trase.clone();
    sortate.sort_unstable();
    let mut alese = Vec::new();
    let (mut tot_texte, mut tot_cuv) = (0u64, 0u64);
    for &x in &sortate {
        let (a0, a1) = felii[x as usize];
        let mut s = String::new();
        for t in &texte[a0..a1] {
            s.push_str("{\"id\": ");
            pyjson::text(&t.id, &mut s);
            s.push_str(", \"title\": ");
            pyjson::text(&t.titlu, &mut s);
            s.push_str(", \"text\": ");
            pyjson::text(&t.text, &mut s);
            s.push_str("}\n");
        }
        let nume = format!("felia-{:04}.jsonl", x + 1);
        let p = ies.join(&nume);
        if p.exists() {
            return Err(format!("{} există deja", p.display()));
        }
        std::fs::write(&p, s.as_bytes()).map_err(|e| format!("{}: {}", p.display(), e))?;
        let c: usize = cuv[a0..a1].iter().sum();
        tot_texte += (a1 - a0) as u64;
        tot_cuv += c as u64;
        alese.push(Json::obiect(vec![("felia", Json::Int(x as i64 + 1)), ("fisier", Json::text(&nume)),
            ("texte", Json::Int((a1 - a0) as i64)), ("cuvinte", Json::Int(c as i64)), ("sha256", Json::Text(sha256_hex(s.as_bytes())))]));
    }
    std::fs::write(ies.join("felii.tsv"), tsv.as_bytes()).map_err(|e| e.to_string())?;
    let n_cur = &cur.n;
    let mut man = vec![
        ("reguli", Json::text(proba_felii::REGULI)),
        ("curatare", Json::text(if brut { "fara (--brut)" } else { "wikipedia_ro (pachet_kronos::curatare, doar antrenare)" })),
        ("surse", Json::Lista(surse)),
        ("randuri_parquet", Json::Int(randuri as i64)),
    ];
    if !brut {
        man.push(("curatare_numaratori", Json::obiect(vec![("citite", Json::Int(n_cur.citite as i64)),
            ("prea_scurte", Json::Int(n_cur.prea_scurte as i64)), ("stricate", Json::Int(n_cur.stricate as i64)),
            ("duplicate", Json::Int(n_cur.duplicate as i64)), ("validare", Json::Int(n_cur.texte_validare as i64)),
            ("antrenare", Json::Int(n_cur.texte_antrenare as i64)),
            ("octeti_antrenare", Json::Int(octeti_antr as i64))])));
        man.push(("octeti_invatati", match octeti_inv { Some(x) => Json::Int(x as i64), None => Json::text("toată antrenarea") }));
        man.push(("crlf", Json::Bool(crlf)));
        if let Some(j) = invatat {
            man.push(("invatat", j));
        }
    }
    man.extend(vec![
        ("scoase_fara", Json::Int(scoase_fara as i64)),
        ("texte_in_felii", Json::Int(texte.len() as i64)),
        ("cuvinte_in_felii", Json::Int(cuv.iter().sum::<usize>() as i64)),
        ("cuvinte_pe_felie", Json::Int(tinta as i64)),
        ("felii", Json::Int(n as i64)),
        ("samanta", Json::Text(samanta.to_string())),
        ("tragere", Json::text("random.Random(samanta).sample(range(felii), k); numerele de felie = rezultatul + 1")),
        ("ordinea_tragerii", Json::Lista(trase.iter().map(|&x| Json::Int(x as i64 + 1)).collect())),
        ("alese_texte", Json::Int(tot_texte as i64)),
        ("alese_cuvinte", Json::Int(tot_cuv as i64)),
        ("alese", Json::Lista(alese)),
    ]);
    std::fs::write(ies.join("manifest.json"), pyjson::scrie_cu_indent(&Json::obiect(man), 1) + "\n").map_err(|e| e.to_string())?;
    let mut e = std::io::stderr();
    let _ = writeln!(e, "proba_w2: {} rânduri · {} texte în {} felii · trase {} felii: {} texte, {} cuvinte",
        randuri, texte.len(), n, sortate.len(), tot_texte, tot_cuv);
    Ok(())
}

#[allow(clippy::too_many_arguments)]
fn taietura(octeti_inv: Option<u64>, crlf: bool, doriti: Option<u64>, tai: &Taietura, suma: &mut Sha256,
            primul_id: Option<String>, ultimul_id: Option<String>, primul_neinvatat: Option<String>, inceput: &[u8])
            -> Result<Option<Json>, String> {
    let mut invatat = None;
    if let Some(n) = octeti_inv {
        if !tai.exacta(n, crlf) {
            let celalalt = if crlf { tai.exact_lf } else { tai.exact_crlf };
            return Err(format!("N = {} nu cade pe sfârșitul niciunui text {} (cel mai aproape: {} o., următorul text se termină la {}){}: \
                nu e tăietura amestecului, nu scriu nimic", n, if crlf { "cu --crlf" } else { "fără --crlf" }, tai.octeti,
                tai.granita_urmatoare.map_or(String::from("— (nu mai vine niciunul)"), |g| g.to_string()),
                if celalalt { if crlf { "; FĂRĂ --crlf cade exact" } else { "; CU --crlf cade exact" } } else { "" }));
        }
        let suma_hex = hex(&std::mem::take(suma).termina());
        let mut c = vec![("texte", Json::Int(tai.texte as i64)), ("octeti", Json::Int(tai.octeti as i64)),
            ("granita_exacta", Json::Bool(true)),
            ("n_cade_exact", Json::obiect(vec![("lf", Json::Bool(tai.exact_lf)), ("crlf", Json::Bool(tai.exact_crlf))])),
            ("sha256", Json::Text(suma_hex.clone())),
            ("primul_id", primul_id.map_or(Json::Nul, Json::Text)), ("ultimul_id", ultimul_id.map_or(Json::Nul, Json::Text)),
            ("primul_id_neinvatat", primul_neinvatat.map_or(Json::Nul, Json::Text)),
            ("granita_urmatoare", tai.granita_urmatoare.map_or(Json::Nul, |g| Json::Int(g as i64)))];
        if let Some(d) = doriti {
            let t = amestec::inceputul(inceput, d as usize);
            let bun = t.len() as u64 == n && tai.la_fel_cu_doriti(n, d) && sha256_hex(&t) == suma_hex;
            if !bun {
                return Err(format!("amestec::inceputul(antrenarea, {}) dă {} o., nu N = {}: nu scriu nimic", d, t.len(), n));
            }
            c.push(("octeti_doriti", Json::Int(d as i64)));
            c.push(("inceputul_doriti", Json::text("amestec::inceputul(antrenarea, octeti_doriti) = N octeți, aceeași sumă")));
        }
        invatat = Some(Json::obiect(c));
    }
    Ok(invatat)
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("proba_w2: {}", e);
        std::process::exit(1);
    }
}
