//! `wiki_nou`: bucata nouă de Wikipedia (`../WIKI-NOU.md`), din articolele deja desfăcute, doar cu crate-ul.
//!
//! ```text
//! wiki_nou --articole articole.jsonl --w2-id-titlu id_titlu.tsv [--w2-curat antrenare.txt] [--w2-curat validare.txt]
//!          [--deoparte titluri.txt] [--ferit validare_curata.txt | examen.json ...] [--tokenizer bpe_16384.json]
//!          --sursa <nume arhivă> --sha256-sursa <sumă> --desfacere <cum> --iesire <dosar nou>
//! ```
//! `articole.jsonl`: câte un obiect pe rând, `{"id": "...", "title": "...", "text": "..."}`, în ordinea arhivei.
//! Scrie `antrenare.txt`, `validare.txt`, `manifest.json` într-un dosar care nu există încă.
//!
//! **Capătul întreg (runda a zecea):** în loc de `--articole`, `--arhiva <x.xml.bz2>` (de mai multe ori, în ordine):
//! arhiva se citește pagină cu pagină (`bz2`, `xml_wiki`), articolele se desfac cu `wikitext::desface` și intră direct
//! în bucată. `--sursa` (implicit: numele arhivelor, despărțite de spațiu) și `--sha256-sursa` (dacă e dat, trebuie să fie suma arhivei:
//! altfel programul se oprește) ; `--desfacere` are o valoare implicită. `--scrie-articole <f.jsonl>` scrie și
//! articolele desfăcute; manifestul descrie la `articole` exact acest `articole.jsonl` (numele, suma, numărul), scris
//! sau nu, deci e același cu cel făcut în doi pași (`desface` → `articole.jsonl` → `wiki_nou --articole`).

mod comun;

use std::collections::BTreeSet;
use std::fs;
use std::io::{BufRead, BufReader, Write};
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::sha256::{self, Sha256};
use pachet_kronos::tokenizer::Tokenizer;
use pachet_kronos::wiki_nou::{self, BucataNoua, CopieW2, DateManifest, Ferit, Intrare, Soarta};
use pachet_kronos::wikitext;
use pachet_kronos::xml_wiki::rand_jsonl;

fn sha_fisier(p: &Path) -> Result<String, String> {
    let b = fs::read(p).map_err(|e| format!("{}: {}", p.display(), e))?;
    Ok(pachet_kronos::sha256::sha256_hex(&b))
}

fn nume(p: &Path) -> String {
    p.file_name().map(|x| x.to_string_lossy().into_owned()).unwrap_or_default()
}

fn ruleaza() -> Result<(), String> {
    let mut a: Vec<String> = std::env::args().skip(1).collect();
    // `--plin` (runda a șaptesprezecea): desfacerea plină, `pachet_kronos::plin` (tabelele în rânduri, valorile din șabloane)
    let plin = a.iter().any(|x| x == "--plin");
    a.retain(|x| x != "--plin");
    let mut ia = |k: &str| -> Vec<String> {
        let mut v = Vec::new();
        let mut i = 0;
        while i + 1 < a.len() {
            if a[i] == k {
                v.push(a.remove(i + 1));
                a.remove(i);
            } else {
                i += 1;
            }
        }
        v
    };
    let unul = |v: Vec<String>, k: &str| v.into_iter().next().ok_or_else(|| format!("lipsește {}", k));
    let articole_f = ia("--articole").into_iter().next().map(PathBuf::from);
    let arhive = ia("--arhiva");
    let scrie_art = ia("--scrie-articole").into_iter().next().map(PathBuf::from);
    if articole_f.is_some() == !arhive.is_empty() {
        return Err(String::from("dă fie --articole, fie --arhiva"));
    }
    let id_titlu: Vec<PathBuf> = ia("--w2-id-titlu").into_iter().map(PathBuf::from).collect();
    let curat: Vec<PathBuf> = ia("--w2-curat").into_iter().map(PathBuf::from).collect();
    let deoparte_f: Vec<PathBuf> = ia("--deoparte").into_iter().map(PathBuf::from).collect();
    let ferit_f: Vec<PathBuf> = ia("--ferit").into_iter().map(PathBuf::from).collect();
    let tok_f = ia("--tokenizer").into_iter().next();
    let sursa = match ia("--sursa").into_iter().next() {
        Some(x) => x,
        None if !arhive.is_empty() => arhive.iter().map(|a| nume(Path::new(a))).collect::<Vec<_>>().join(" "),
        None => return Err(String::from("lipsește --sursa")),
    };
    let sha_dat = ia("--sha256-sursa").into_iter().next();
    // `--formule gol|latex` (nota centrului 25 dec 03:41, `../FORMULE.md`): doar cu `--plin`; implicit `gol`
    let formule = match ia("--formule").into_iter().next() {
        None => pachet_kronos::plin::Formule::Gol,
        Some(x) => pachet_kronos::plin::Formule::din(&x).ok_or_else(|| String::from("--formule cere `gol` sau `latex`"))?,
    };
    let desfacere = match ia("--desfacere").into_iter().next() {
        Some(x) => x,
        None if !arhive.is_empty() && plin => String::from(pachet_kronos::plin::desfacere_plin(formule)),
        None if !arhive.is_empty() => String::from(wikitext::DESFACERE),
        None => return Err(String::from("lipsește --desfacere")),
    };
    let iesire = PathBuf::from(unul(ia("--iesire"), "--iesire")?);
    let lungime: usize = ia("--fereastra").into_iter().next().map(|x| x.parse().unwrap_or(0)).unwrap_or(wiki_nou::FEREASTRA);
    if !a.is_empty() {
        return Err(format!("argumente necunoscute: {:?}", a));
    }
    // `--w2-curat` poate lipsi (pe TUF nu sunt textele curățate ale W2): atunci pasul „la fel ca în W2” nu scoate nimic,
    // iar manifestul arată `w2_curat` gol (RULARE-TUF.md); `--w2-id-titlu` rămâne obligatoriu
    if id_titlu.is_empty() {
        return Err(String::from("trebuie cel puțin un --w2-id-titlu"));
    }
    if iesire.exists() {
        return Err(format!("{} există deja", iesire.display()));
    }
    let citeste = |p: &Path| fs::read_to_string(p).map_err(|e| format!("{}: {}", p.display(), e));
    let mut w2 = CopieW2::default();
    let mut in_id = Vec::new();
    for p in &id_titlu {
        let inainte = w2.randuri;
        w2.adauga_id_titlu(&citeste(p)?)?;
        in_id.push(Intrare { nume: nume(p), sha256: sha_fisier(p)?, cate: w2.randuri - inainte });
    }
    let mut in_curat = Vec::new();
    for p in &curat {
        let n = w2.adauga_curat(&citeste(p)?);
        in_curat.push(Intrare { nume: nume(p), sha256: sha_fisier(p)?, cate: n });
    }
    let mut deoparte = BTreeSet::new();
    let mut in_deop = Vec::new();
    for p in &deoparte_f {
        let t = wiki_nou::titluri_pe_randuri(&citeste(p)?);
        in_deop.push(Intrare { nume: nume(p), sha256: sha_fisier(p)?, cate: t.len() as u64 });
        deoparte.extend(t);
    }
    let mut ferit = Ferit::nou(lungime);
    let mut in_ferit = Vec::new();
    for p in &ferit_f {
        let s = citeste(p)?;
        let inainte = ferit.texte;
        let n = nume(p);
        if n.ends_with(".jsonl") {
            for r in s.lines().filter(|r| !r.trim().is_empty()) {
                let v = json::citeste(r)?;
                let mut out = Vec::new();
                wiki_nou::siruri_din_json(&v, &mut out);
                out.into_iter().for_each(|x| ferit.adauga(x));
            }
        } else if n.ends_with(".json") {
            let v = json::citeste(&s)?;
            let mut out = Vec::new();
            wiki_nou::siruri_din_json(&v, &mut out);
            out.into_iter().for_each(|x| ferit.adauga(x));
        } else {
            wiki_nou::texte_din_fisier(&s).into_iter().for_each(|x| ferit.adauga(x));
        }
        in_ferit.push(Intrare { nume: n, sha256: sha_fisier(p)?, cate: ferit.texte - inainte });
    }
    let ferestre = ferit.ferestre() as u64;
    let tok = match tok_f {
        Some(p) => {
            let b = fs::read(&p).map_err(|e| format!("{}: {}", p, e))?;
            Some(if p.ends_with(".kgr") { Tokenizer::din_kgr1(&b)? } else {
                Tokenizer::din_json(std::str::from_utf8(&b).map_err(|_| String::from("tokenizerul nu e UTF-8"))?)?
            })
        }
        None => None,
    };
    fs::create_dir_all(&iesire).map_err(|e| e.to_string())?;
    let mut fa = fs::File::create(iesire.join("antrenare.txt")).map_err(|e| e.to_string())?;
    let mut fv = fs::File::create(iesire.join("validare.txt")).map_err(|e| e.to_string())?;
    let (mut ha, mut hv, mut hart) = (Sha256::new(), Sha256::new(), Sha256::new());
    let mut b = BucataNoua::noua(&w2, &deoparte, &mut ferit, tok.as_ref());
    let mut scrie_text = |b: &mut BucataNoua, id: &str, titlu: &str, text: &str| -> Result<(), String> {
        match b.adauga(id, titlu, text) {
            Soarta::Antrenare(o) => {
                fa.write_all(&o).map_err(|e| e.to_string())?;
                ha.actualizeaza(&o);
            }
            Soarta::Validare(o) => {
                fv.write_all(&o).map_err(|e| e.to_string())?;
                hv.actualizeaza(&o);
            }
            _ => {}
        }
        Ok(())
    };
    let sha_sursa;
    let nume_art;
    if let Some(articole) = &articole_f {
        nume_art = nume(articole);
        sha_sursa = sha_dat.ok_or_else(|| String::from("lipsește --sha256-sursa"))?;
        let f = fs::File::open(articole).map_err(|e| format!("{}: {}", articole.display(), e))?;
        let mut r = BufReader::new(f);
        let mut rand = Vec::new();
        loop {
            rand.clear();
            let n = r.read_until(b'\n', &mut rand).map_err(|e| e.to_string())?;
            if n == 0 {
                break;
            }
            hart.actualizeaza(&rand);
            let s = std::str::from_utf8(&rand).map_err(|_| String::from("articole.jsonl nu e UTF-8"))?;
            if s.trim().is_empty() {
                continue;
            }
            let v = json::citeste(s.trim_end_matches(['\n', '\r']))?;
            let camp = |k: &str| v.cheie(k).and_then(Json::ca_text).ok_or_else(|| format!("articol fără „{}”", k));
            scrie_text(&mut b, camp("id")?, camp("title")?, camp("text")?)?;
        }
    } else {
        nume_art = scrie_art.as_ref().map(|p| nume(p)).unwrap_or_else(|| String::from("articole.jsonl"));
        let mut fart = match &scrie_art {
            Some(p) => Some(std::io::BufWriter::new(fs::File::create(p).map_err(|e| format!("{}: {}", p.display(), e))?)),
            None => None,
        };
        let mut sume = Vec::new();
        for a in &arhive {
            let c = comun::articole_din_arhiva(a, |p| {
                let t = if plin { pachet_kronos::plin::desface_plin_cu(&p.text, formule).text } else { wikitext::desface(&p.text) };
                let rand = rand_jsonl(&p.id, &p.titlu, &t);
                hart.actualizeaza(rand.as_bytes());
                if let Some(f) = fart.as_mut() {
                    f.write_all(rand.as_bytes()).map_err(|e| e.to_string())?;
                }
                scrie_text(&mut b, &p.id, &p.titlu, &t)
            })?;
            eprintln!("{}: pagini {} · articole {} · {} octeți", a, c.pagini, c.articole, c.octeti);
            sume.push(c.sha256);
        }
        if let Some(mut f) = fart {
            f.flush().map_err(|e| e.to_string())?;
        }
        let s = sume.join(" ");
        if let Some(d) = sha_dat {
            if d != s {
                let _ = fs::remove_dir_all(&iesire);
                return Err(format!("suma arhivei nu se potrivește: dată {}, citită {}", d, s));
            }
        }
        sha_sursa = s;
    }
    let (sa, sv) = (sha256::hex(&ha.termina()), sha256::hex(&hv.termina()));
    let sha_art = sha256::hex(&hart.termina());
    let d = DateManifest {
        sursa: &sursa, sha256_sursa: &sha_sursa, desfacere: &desfacere,
        articole: Intrare { nume: nume_art, sha256: sha_art, cate: b.n.citite },
        w2_id_titlu: in_id, w2_curat: in_curat, deoparte: in_deop, ferit: in_ferit,
        ferestre_de_ferit: ferestre, sha256_antrenare: &sa, sha256_validare: &sv,
    };
    let m = wiki_nou::manifest(&b, &d);
    fs::write(iesire.join("manifest.json"), m.as_bytes()).map_err(|e| e.to_string())?;
    println!("citite {} · antrenare {} · validare {} · simboluri {} + {}", b.n.citite, b.n.texte_antrenare,
             b.n.texte_validare, b.n.simboluri_antrenare, b.n.simboluri_validare);
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("wiki_nou: {}", e);
        std::process::exit(1);
    }
}
