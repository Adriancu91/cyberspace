//! `w2_plin` (nota centrului 25 dec 09:47, `../../PENTRU-KRONOS-PLIN.md` §2): bucata `wikipedia_ro` a unui pachet nou,
//! **cu aceleași articole ca W2**, dar cu textul desfăcut din nou de noi (`desface --plin`), fără Python.
//!
//! ```text
//! w2_plin --parquet train-00000-of-00002.parquet --parquet train-00001-of-00002.parquet --articole articole_plin.jsonl \
//!         --iesire <dosar nou> [--octeti-invatati N [--octeti-doriti D]] [--buget texte|octeti] [--impartire veche|noua]
//!         [--lipsa veche|scoate] [--tokenizer mic_f32.kgr|bpe_16384.json]
//! ```
//! 1. Rândurile W2 se citesc în ordinea fișierelor, ca la `proba_w2`, și trec prin curățarea `wikipedia_ro`
//!    (`pachet_kronos::curatare`, dovedită la octet): așa se știe, pentru fiecare articol, ce a fost în W2 — antrenare,
//!    validare sau aruncat — și, cu `--octeti-invatati N`, care texte de antrenare le-a văzut Kronos (începutul, ca la
//!    amestec; N trebuie să cadă exact pe sfârșitul unui text, altfel refuz, cod 1, nimic scris).
//! 2. Pentru fiecare articol, textul nou vine din `--articole` (`{"id", "title", "text", "goluri", "semne"}`, ieșirea lui
//!    `desface --plin`), după **id**. Un articol W2 care nu mai e în arhivă: `--lipsa veche` (implicit) păstrează textul W2,
//!    `--lipsa scoate` îl scoate; id-urile lor merg în `lipsa.tsv` (doar id-uri, fără text).
//! 3. `--impartire veche` (implicit): articolul rămâne de partea lui din W2 (antrenare / validare); cele aruncate în W2
//!    rămân afară, chiar dacă textul nou ar trece acum. Textul nou trece doar prin normalizare, „prea scurt”, „stricat” și
//!    dubluri (aceleași reguli). Așa un articol pe care A nu l-a văzut (validare) nu ajunge în antrenarea lui B.
//!    `--impartire noua`: textul nou trece prin toată curățarea, cu validarea după amprenta lui (ca un pachet făcut de la zero).
//! 4. `--buget texte` (implicit): în antrenare intră doar articolele văzute de Kronos (cele din N; fără N, toată antrenarea W2).
//!    `--buget octeti`: toată antrenarea nouă, în ordinea W2, tăiată ca amestecul (`amestec::inceputul`, cu D; cere D).
//! `--tokenizer`: numără și simbolurile (tokenizerul W2, `pachet_kronos::tokenizer`) — ale bucății văzute de Kronos (A) și
//! ale bucății noi (B), ca să se vadă ce se schimbă la locurile valide ale ferestrelor.
//! Scrie (nu scrie peste nimic): `antrenare.txt`, `validare.txt` (forma lui `antrenare.txt` din amestec: text, `\n`,
//! `<|endoftext|>`, `\n`), `lipsa.tsv`, `manifest.json` (numărătorile, sumele, golurile). Pe ecran doar numere.

use std::collections::{BTreeSet, HashMap, HashSet};
use std::io::Write;
use std::path::PathBuf;

use pachet_kronos::curatare::{self, Curatare, Rezultat, SEPARATOR};
use pachet_kronos::json::{self, Json};
use pachet_kronos::proba_felii::Taietura;
use pachet_kronos::sha256::{hex, sha256_hex, Sha256};
use pachet_kronos::tokenizer::Tokenizer;
use pachet_kronos::{amestec, parquet, pyjson};

#[derive(Clone, Copy, PartialEq, Eq)]
enum Buget {
    Texte,
    Octeti,
}

struct Nou {
    text: String,
    goluri: u64,
    schelet: bool,
}

/// Partea unui articol în W2 (curățarea veche).
#[derive(Clone, Copy, PartialEq, Eq)]
enum Parte {
    Vazut,
    Nevazut,
    Validare,
    Afara,
}

#[derive(Default)]
struct Cifre {
    randuri: u64,
    w2_vazute: u64,
    w2_nevazute: u64,
    w2_validare: u64,
    w2_afara: u64,
    lipsa: u64,
    lipsa_pastrate: u64,
    la_fel: u64,
    schimbate: u64,
    noi_prea_scurte: u64,
    noi_stricate: u64,
    noi_duplicate: u64,
    afara_ar_trece: u64,
    antrenare_texte: u64,
    antrenare_vazute: u64,
    validare_texte: u64,
    cu_goluri: u64,
    goluri: u64,
    schelet: u64,
}

fn utf8(b: Vec<u8>, ce: &str) -> Result<String, String> {
    String::from_utf8(b).map_err(|_| format!("{}: nu e UTF-8", ce))
}

fn forma(text: &str) -> Vec<u8> {
    let mut o = Vec::with_capacity(text.len() + SEPARATOR.len() + 2);
    o.extend_from_slice(text.as_bytes());
    o.push(b'\n');
    o.extend_from_slice(SEPARATOR.as_bytes());
    o.push(b'\n');
    o
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mut pq, mut articole, mut ies, mut n_inv, mut doriti) = (Vec::new(), None::<String>, None::<PathBuf>, None, None);
    let (mut buget, mut veche, mut lipsa_veche) = (Buget::Texte, true, true);
    let mut tok_f = None::<String>;
    let mut i = 0;
    while i < a.len() {
        let v = a.get(i + 1).cloned().ok_or_else(|| format!("{} cere o valoare", a[i]))?;
        let nr = |x: &str| x.parse::<u64>().map_err(|_| format!("{} cere un număr", a[i]));
        match a[i].as_str() {
            "--parquet" => pq.push(v),
            "--tokenizer" => tok_f = Some(v),
            "--articole" => articole = Some(v),
            "--iesire" => ies = Some(PathBuf::from(v)),
            "--octeti-invatati" => n_inv = Some(nr(&v)?),
            "--octeti-doriti" => doriti = Some(nr(&v)?),
            "--buget" => buget = match v.as_str() { "texte" => Buget::Texte, "octeti" => Buget::Octeti,
                _ => return Err(String::from("--buget cere `texte` sau `octeti`")) },
            "--impartire" => veche = match v.as_str() { "veche" => true, "noua" => false,
                _ => return Err(String::from("--impartire cere `veche` sau `noua`")) },
            "--lipsa" => lipsa_veche = match v.as_str() { "veche" => true, "scoate" => false,
                _ => return Err(String::from("--lipsa cere `veche` sau `scoate`")) },
            x => return Err(format!("argument necunoscut: {}", x)),
        }
        i += 2;
    }
    if pq.is_empty() {
        return Err(String::from("lipsește --parquet"));
    }
    let articole = articole.ok_or("lipsește --articole (ieșirea lui `desface --plin`)")?;
    let ies = ies.ok_or("lipsește --iesire")?;
    if doriti.is_some() && n_inv.is_none() {
        return Err(String::from("--octeti-doriti merge doar cu --octeti-invatati N"));
    }
    if buget == Buget::Octeti && doriti.is_none() {
        return Err(String::from("--buget octeti cere --octeti-doriti D (bugetul amestecului)"));
    }
    for f in ["manifest.json", "antrenare.txt", "validare.txt", "lipsa.tsv"] {
        if ies.join(f).exists() {
            return Err(format!("{} are deja {}: nu scriu peste el", ies.display(), f));
        }
    }
    let tok = match &tok_f {
        Some(p) => {
            let b = std::fs::read(p).map_err(|e| format!("{}: {}", p, e))?;
            Some(if p.ends_with(".kgr") { Tokenizer::din_kgr1(&b)? } else {
                Tokenizer::din_json(std::str::from_utf8(&b).map_err(|_| String::from("tokenizerul nu e UTF-8"))?)?
            })
        }
        None => None,
    };
    let simb = |o: &[u8]| -> u64 { tok.as_ref().map_or(0, |t| t.codifica(std::str::from_utf8(o).unwrap_or("")).len() as u64) };
    let mut simb_vazut = 0u64;
    // 1. id-urile W2 (ca să ținem din arhivă doar articolele lor)
    let mut surse = Vec::new();
    let mut ids_w2: HashSet<String> = HashSet::new();
    for f in &pq {
        let d = std::fs::read(f).map_err(|e| format!("{}: {}", f, e))?;
        surse.push(Json::obiect(vec![("fisier", Json::Text(pyjson::nume_cale(f))), ("octeti", Json::Int(d.len() as i64)),
            ("sha256", Json::Text(sha256_hex(&d)))]));
        for id in parquet::coloana_text(&d, "id")? {
            ids_w2.insert(utf8(id, f)?);
        }
    }
    // 2. textele noi, doar pentru id-urile W2
    let sa = std::fs::read(&articole).map_err(|e| format!("{}: {}", articole, e))?;
    let sha_art = sha256_hex(&sa);
    let sa = utf8(sa, &articole)?;
    let mut noi: HashMap<String, Nou> = HashMap::new();
    let mut randuri_art = 0u64;
    for r in sa.lines().filter(|r| !r.trim().is_empty()) {
        randuri_art += 1;
        let v = json::citeste(r)?;
        let id = match v.cheie("id") { Some(Json::Text(x)) => x.clone(), _ => return Err(String::from("articole: rând fără id")) };
        if !ids_w2.contains(&id) {
            continue;
        }
        let text = match v.cheie("text") { Some(Json::Text(x)) => x.clone(), _ => return Err(format!("articole: {} fără text", id)) };
        let goluri = match v.cheie("goluri") { Some(Json::Int(x)) => *x as u64, _ => 0 };
        let schelet = matches!(v.cheie("semne"), Some(Json::Lista(l)) if l.iter().any(|x| *x == Json::text("SCHELET")));
        if noi.insert(id.clone(), Nou { text, goluri, schelet }).is_some() {
            return Err(format!("articole: id-ul {} apare de două ori", id));
        }
    }
    drop(sa);
    // 3. trecerea prin W2, în ordine
    let sursa = curatare::sursa("wikipedia_ro").ok_or("lipsește sursa wikipedia_ro")?;
    let mut cur_v = Curatare::noua(sursa);
    let mut cur_n = Curatare::noua(sursa);
    let mut vazute_noi: BTreeSet<[u8; 8]> = BTreeSet::new();
    let mut tai = Taietura::default();
    let mut suma_vazut = Sha256::new();
    let mut c = Cifre::default();
    let mut antr: Vec<u8> = Vec::new();
    let mut antr_vazut: Vec<bool> = Vec::new(); // pentru `--buget octeti`: care texte din `antr` au fost văzute
    let mut antr_goluri: Vec<(u64, bool, bool, u64)> = Vec::new(); // goluri, SCHELET, text la fel cu W2, simboluri
    let mut valid: Vec<u8> = Vec::new();
    let mut lipsa_tsv = String::from("id\tpartea_w2\n");
    for f in &pq {
        let d = std::fs::read(f).map_err(|e| format!("{}: {}", f, e))?;
        let ids = parquet::coloana_text(&d, "id")?;
        let txt = parquet::coloana_text(&d, "text")?;
        drop(d);
        if ids.len() != txt.len() {
            return Err(format!("{}: coloanele au lungimi diferite", f));
        }
        for (id, tx) in ids.into_iter().zip(txt) {
            c.randuri += 1;
            let id = utf8(id, f)?;
            let tx = utf8(tx, f)?;
            let parte = match cur_v.adauga(&curatare::din_coloane(&[&tx])) {
                Some(Rezultat::Antrenare(o)) => {
                    let vazut = match n_inv {
                        Some(n) => {
                            let nl = o.iter().filter(|&&b| b == b'\n').count() as u64;
                            tai.adauga(n, o.len() as u64, nl, false)
                        }
                        None => true,
                    };
                    if vazut {
                        suma_vazut.actualizeaza(&o);
                        simb_vazut += simb(&o);
                        c.w2_vazute += 1;
                        Parte::Vazut
                    } else {
                        c.w2_nevazute += 1;
                        Parte::Nevazut
                    }
                }
                Some(Rezultat::Validare(_)) => {
                    c.w2_validare += 1;
                    Parte::Validare
                }
                _ => {
                    c.w2_afara += 1;
                    Parte::Afara
                }
            };
            // textul nou
            let (brut_nou, goluri, schelet) = match noi.remove(&id) {
                Some(x) => (x.text, x.goluri, x.schelet),
                None => {
                    if parte != Parte::Afara {
                        c.lipsa += 1;
                        lipsa_tsv += &format!("{}\t{}\n", id, match parte { Parte::Vazut => "vazut", Parte::Nevazut => "nevazut",
                            _ => "validare" });
                    }
                    if !lipsa_veche {
                        continue;
                    }
                    if parte != Parte::Afara {
                        c.lipsa_pastrate += 1;
                    }
                    (tx.clone(), 0, false)
                }
            };
            let brut_nou = curatare::din_coloane(&[&brut_nou]);
            if veche {
                if parte == Parte::Afara {
                    // ar trece acum? (doar numărat; nu intră)
                    let (t, _) = curatare::normalizeaza(&brut_nou);
                    if t.chars().count() >= sursa.minim && !curatare::e_stricat(&t, sursa.fel) {
                        c.afara_ar_trece += 1;
                    }
                    continue;
                }
                if parte == Parte::Nevazut && buget == Buget::Texte {
                    continue;
                }
                let (t, _) = curatare::normalizeaza(&brut_nou);
                if t.chars().count() < sursa.minim {
                    c.noi_prea_scurte += 1;
                    continue;
                }
                if curatare::e_stricat(&t, sursa.fel) {
                    c.noi_stricate += 1;
                    continue;
                }
                if !vazute_noi.insert(curatare::amprenta(&t)) {
                    c.noi_duplicate += 1;
                    continue;
                }
                let (t_vechi, _) = curatare::normalizeaza(&curatare::din_coloane(&[&tx]));
                let o = forma(&t);
                if parte == Parte::Validare {
                    c.validare_texte += 1;
                    valid.extend_from_slice(&o);
                } else {
                    antr.extend_from_slice(&o);
                    antr_vazut.push(parte == Parte::Vazut);
                    antr_goluri.push((goluri, schelet, t_vechi == t, simb(&o)));
                }
            } else {
                let o = match cur_n.adauga(&brut_nou) {
                    Some(Rezultat::Antrenare(o)) => o,
                    Some(Rezultat::Validare(o)) => {
                        c.validare_texte += 1;
                        valid.extend_from_slice(&o);
                        continue;
                    }
                    _ => continue,
                };
                if buget == Buget::Texte && parte != Parte::Vazut {
                    continue;
                }
                let (t_vechi, _) = curatare::normalizeaza(&curatare::din_coloane(&[&tx]));
                let la_fel = forma(&t_vechi) == o;
                antr.extend_from_slice(&o);
                antr_vazut.push(parte == Parte::Vazut);
                antr_goluri.push((goluri, schelet, la_fel, simb(&o)));
            }
        }
    }
    if !veche {
        c.noi_prea_scurte = cur_n.n.prea_scurte;
        c.noi_stricate = cur_n.n.stricate;
        c.noi_duplicate = cur_n.n.duplicate;
    }
    // tăietura lui N (aceeași regulă ca `proba_w2`)
    let mut invatat = Json::text("toată antrenarea W2");
    if let Some(n) = n_inv {
        if !tai.exacta(n, false) {
            return Err(format!("N = {} nu cade pe sfârșitul niciunui text W2 (cel mai aproape: {} o.): nu e tăietura amestecului, \
                nu scriu nimic", n, tai.octeti));
        }
        if let Some(d) = doriti {
            if !tai.la_fel_cu_doriti(n, d) {
                return Err(format!("amestecul cu D = {} n-ar tăia W2 la N = {}: nu scriu nimic", d, n));
            }
        }
        invatat = Json::obiect(vec![("octeti", Json::Int(n as i64)), ("texte", Json::Int(tai.texte as i64)),
            ("sha256", Json::Text(hex(&std::mem::take(&mut suma_vazut).termina()))),
            ("simboluri", if tok.is_some() { Json::Int(simb_vazut as i64) } else { Json::Nul }),
            ("octeti_doriti", doriti.map_or(Json::Nul, |d| Json::Int(d as i64)))]);
    }
    // bugetul în octeți: tăiat ca amestecul
    if buget == Buget::Octeti {
        let d = doriti.unwrap_or(0) as usize;
        let t = amestec::inceputul(&antr, d).len();
        // câte texte întregi rămân
        let sep = b"\n<|endoftext|>\n";
        let k = (sep.len()..=t).filter(|&p| &antr[p - sep.len()..p] == sep).count();
        antr.truncate(t);
        antr_vazut.truncate(k);
        antr_goluri.truncate(k);
    }
    c.antrenare_texte = antr_vazut.len() as u64;
    c.antrenare_vazute = antr_vazut.iter().filter(|&&x| x).count() as u64;
    let mut simb_nou = 0u64;
    for &(g, s, la_fel, sb) in &antr_goluri {
        simb_nou += sb;
        if la_fel { c.la_fel += 1 } else { c.schimbate += 1 }
        if g > 0 {
            c.cu_goluri += 1;
        }
        c.goluri += g;
        if s {
            c.schelet += 1;
        }
    }
    std::fs::create_dir_all(&ies).map_err(|e| format!("{}: {}", ies.display(), e))?;
    std::fs::write(ies.join("antrenare.txt"), &antr).map_err(|e| e.to_string())?;
    std::fs::write(ies.join("validare.txt"), &valid).map_err(|e| e.to_string())?;
    std::fs::write(ies.join("lipsa.tsv"), lipsa_tsv.as_bytes()).map_err(|e| e.to_string())?;
    let i = |x: u64| Json::Int(x as i64);
    let man = Json::obiect(vec![
        ("ce", Json::text("bucata wikipedia_ro cu aceleasi articole ca W2, textul desfacut din nou (w2_plin, PENTRU-KRONOS-PLIN.md)")),
        ("surse_w2", Json::Lista(surse)),
        ("articole", Json::obiect(vec![("fisier", Json::Text(pyjson::nume_cale(&articole))), ("sha256", Json::Text(sha_art)),
            ("randuri", i(randuri_art))])),
        ("buget", Json::text(if buget == Buget::Texte { "texte" } else { "octeti" })),
        ("impartire", Json::text(if veche { "veche" } else { "noua" })),
        ("lipsa", Json::text(if lipsa_veche { "veche (textul W2 pastrat)" } else { "scoate" })),
        ("invatat", invatat),
        ("w2", Json::obiect(vec![("randuri", i(c.randuri)), ("antrenare_vazute", i(c.w2_vazute)),
            ("antrenare_nevazute", i(c.w2_nevazute)), ("validare", i(c.w2_validare)), ("afara", i(c.w2_afara))])),
        ("lipsa_din_arhiva", i(c.lipsa)),
        ("lipsa_pastrate_cu_textul_w2", i(c.lipsa_pastrate)),
        ("antrenare_text_la_fel_cu_w2", i(c.la_fel)),
        ("antrenare_text_schimbat", i(c.schimbate)),
        ("noi_prea_scurte", i(c.noi_prea_scurte)),
        ("noi_stricate", i(c.noi_stricate)),
        ("noi_duplicate", i(c.noi_duplicate)),
        ("afara_in_w2_dar_ar_trece_acum", i(c.afara_ar_trece)),
        ("antrenare", Json::obiect(vec![("texte", i(c.antrenare_texte)), ("din_cele_vazute", i(c.antrenare_vazute)),
            ("octeti", i(antr.len() as u64)), ("sha256", Json::Text(sha256_hex(&antr))),
            ("simboluri", if tok.is_some() { i(simb_nou) } else { Json::Nul }),
            ("texte_cu_goluri", i(c.cu_goluri)), ("goluri", i(c.goluri)), ("schelet", i(c.schelet))])),
        ("validare", Json::obiect(vec![("texte", i(c.validare_texte)), ("octeti", i(valid.len() as u64)),
            ("sha256", Json::Text(sha256_hex(&valid)))])),
    ]);
    std::fs::write(ies.join("manifest.json"), pyjson::scrie_cu_indent(&man, 1) + "\n").map_err(|e| e.to_string())?;
    let mut e = std::io::stderr();
    let _ = writeln!(e, "w2_plin: {} rânduri W2 · văzute {} · lipsă din arhivă {} · antrenare {} texte ({} o., {} cu goluri) · \
        validare {} · schimbate {} / la fel {}", c.randuri, c.w2_vazute, c.lipsa, c.antrenare_texte, antr.len(), c.cu_goluri,
        c.validare_texte, c.schimbate, c.la_fel);
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("w2_plin: {}", e);
        std::process::exit(1);
    }
}
