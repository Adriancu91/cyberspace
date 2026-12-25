//! `fraze_noi` (runda 18, partea a doua, `../../RAMASE.md` §5): pentru fiecare text citit deja care s-a schimbat după
//! desfacerea nouă (`desface --plin`), **doar frazele noi sau schimbate**, cu o frază de context înainte și după, și un
//! rând de rezumat; cititorul citește doar atât și spune dacă verdictul vechi rămâne.
//!
//! ```text
//! fraze_noi --nou articole_plin.jsonl --vechi felie_0001.jsonl [--vechi …] --iesire <dosar gol>
//!           [--camp text] [--context 1] [--ids plin-schimbate.tsv] > sumar.json
//! ```
//! - `--vechi`: textele așa cum le-au citit cititorii (JSONL cu `id`, `title` dacă are, și textul în `--camp`);
//! - `--nou`: desfacerea nouă (JSONL cu `id`, `title`, `text`), citită o dată, rând cu rând;
//! - `--ids`: doar id-urile din prima coloană a fișierului (de ex. lista `plin-schimbate-…tsv`); fără el, toate.
//! Ce scrie în `--iesire` (nu scrie peste nimic): pentru fiecare fișier `--vechi` un `<nume>.de_citit.txt` (textele în
//! ordinea feliei: rândul `### id · titlu · noi … · schimbate … (valori puse …) · scoase … · […] rămași … · cuvinte de
//! citit X din Y`, apoi frazele: ` ` context, `+` nouă, `~` schimbată, `-` scoasă, `…` fraze sărite) și `rezumat.tsv`
//! (un rând pe text). Textele la octet aceleași (sau la fel după curățare) nu intră: verdictul lor rămâne. Pe ieșire doar
//! numere (sumarul). Cod de ieșire 0, sau 1 la o eroare.

use std::collections::{HashMap, HashSet};
use std::io::{BufRead, BufReader, BufWriter, Write};
use std::path::{Path, PathBuf};

use pachet_kronos::fraze::{self, Numaratori};
use pachet_kronos::json::{self, Json};
use pachet_kronos::verdicte::{self, Soarta};

struct Vechi {
    id: String,
    titlu: String,
    text: String,
    fisier: usize,
    soarta: Soarta,
    iesire: Option<(String, Numaratori)>,
}

fn camp_text(v: &Json, k: &str) -> Option<String> {
    match v.cheie(k) {
        Some(Json::Text(s)) => Some(s.clone()),
        Some(Json::Int(n)) => Some(n.to_string()),
        _ => None,
    }
}

fn id_repede(r: &str) -> Option<&str> {
    let x = r.strip_prefix("{\"id\": \"")?;
    let k = x.find('"')?;
    Some(&x[..k])
}

fn ruleaza() -> Result<(), String> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mut nou, mut vechi, mut camp, mut ies, mut context, mut ids) =
        (None, Vec::new(), String::from("text"), None, 1usize, None);
    let mut i = 0;
    while i < a.len() {
        let v = a.get(i + 1).cloned().ok_or_else(|| format!("{} cere o valoare", a[i]))?;
        match a[i].as_str() {
            "--nou" => nou = Some(v),
            "--vechi" => vechi.push(v),
            "--camp" => camp = v,
            "--iesire" => ies = Some(v),
            "--context" => context = v.parse().map_err(|_| String::from("--context cere un număr"))?,
            "--ids" => ids = Some(v),
            x => return Err(format!("argument necunoscut: {}", x)),
        }
        i += 2;
    }
    let nou = nou.ok_or("lipsește --nou")?;
    let ies = PathBuf::from(ies.ok_or("lipsește --iesire")?);
    if vechi.is_empty() {
        return Err(String::from("lipsește --vechi"));
    }
    let nume_ies: Vec<String> = vechi
        .iter()
        .map(|f| {
            let s = Path::new(f).file_stem().map(|x| x.to_string_lossy().into_owned()).unwrap_or_else(|| String::from("felie"));
            format!("{}.de_citit.txt", s)
        })
        .collect();
    let mut vazut = HashSet::new();
    for n in nume_ies.iter().chain(std::iter::once(&String::from("rezumat.tsv"))) {
        if !vazut.insert(n.clone()) {
            return Err(format!("două fișiere --vechi cu același nume: {}", n));
        }
        if ies.join(n).exists() {
            return Err(format!("{} există deja: nu scriu peste el", ies.join(n).display()));
        }
    }
    let doar: Option<HashSet<String>> = match &ids {
        Some(f) => {
            let s = std::fs::read_to_string(f).map_err(|e| format!("{}: {}", f, e))?;
            Some(s.lines().filter_map(|r| r.split(['\t', ' ']).next()).filter(|x| !x.is_empty() && !x.starts_with('#'))
                .map(String::from).collect())
        }
        None => None,
    };
    // 1. textele vechi, întregi (sunt feliile citite, nu toată arhiva)
    let mut texte: Vec<Vechi> = Vec::new();
    let mut dupa_id: HashMap<String, Vec<usize>> = HashMap::new();
    for (fi, f) in vechi.iter().enumerate() {
        let r = BufReader::new(std::fs::File::open(f).map_err(|e| format!("{}: {}", f, e))?);
        for (k, rand) in r.lines().enumerate() {
            let rand = rand.map_err(|e| format!("{}: {}", f, e))?;
            if rand.trim().is_empty() {
                continue;
            }
            let v = json::citeste(&rand).map_err(|e| format!("{}, rândul {}: {}", f, k + 1, e))?;
            let id = camp_text(&v, "id").ok_or_else(|| format!("{}, rândul {}: fără „id”", f, k + 1))?;
            if let Some(d) = &doar {
                if !d.contains(&id) {
                    continue;
                }
            }
            let text = camp_text(&v, &camp).ok_or_else(|| format!("{}, rândul {}: fără „{}”", f, k + 1, camp))?;
            let titlu = camp_text(&v, "title").unwrap_or_default();
            dupa_id.entry(id.clone()).or_default().push(texte.len());
            texte.push(Vechi { id, titlu, text, fisier: fi, soarta: Soarta::Lipsa, iesire: None });
        }
    }
    // 2. desfacerea nouă, rând cu rând
    let r = BufReader::new(std::fs::File::open(&nou).map_err(|e| format!("{}: {}", nou, e))?);
    for (k, rand) in r.lines().enumerate() {
        let rand = rand.map_err(|e| format!("{}: {}", nou, e))?;
        if let Some(id) = id_repede(&rand) {
            if !dupa_id.contains_key(id) {
                continue;
            }
        }
        if rand.trim().is_empty() {
            continue;
        }
        let v = json::citeste(&rand).map_err(|e| format!("{}, rândul {}: {}", nou, k + 1, e))?;
        let Some(id) = camp_text(&v, "id") else { continue };
        let Some(unde) = dupa_id.get(&id) else { continue };
        let text = camp_text(&v, "text").ok_or_else(|| format!("{}, rândul {}: fără „text”", nou, k + 1))?;
        let titlu = camp_text(&v, "title").unwrap_or_default();
        let an = verdicte::amprente(&text);
        for &u in unde {
            let t = &mut texte[u];
            t.soarta = verdicte::compara(&verdicte::amprente(&t.text), &an);
            if t.titlu.is_empty() {
                t.titlu = titlu.clone();
            }
            if t.soarta == Soarta::Schimbat {
                let d = fraze::diferente(&t.text, &text, context);
                t.iesire = Some((fraze::de_citit(&t.id, &t.titlu, &d), d.n));
            }
        }
    }
    // 3. ieșirile
    std::fs::create_dir_all(&ies).map_err(|e| format!("{}: {}", ies.display(), e))?;
    let mut fis: Vec<BufWriter<std::fs::File>> = Vec::new();
    for n in &nume_ies {
        fis.push(BufWriter::new(std::fs::File::create(ies.join(n)).map_err(|e| e.to_string())?));
    }
    let mut rz = BufWriter::new(std::fs::File::create(ies.join("rezumat.tsv")).map_err(|e| e.to_string())?);
    writeln!(rz, "id\tsoarta\tnoi\tnoi_din_tabel\tschimbate\tvalori_puse\tscoase\tgoluri_aratate\tgoluri_text\tcuvinte_de_citit\tcuvinte_text")
        .map_err(|e| e.to_string())?;
    let mut tot = Numaratori::default();
    let (mut acelasi, mut acelasi_curat, mut schimbate, mut lipsa, mut fara_fraze, mut lacom) = (0u64, 0u64, 0u64, 0u64, 0u64, 0u64);
    let mut cuv_vechi_toate = 0u64;
    let mut pe_text: Vec<usize> = Vec::new();
    for t in &texte {
        cuv_vechi_toate += fraze::cuvinte(&t.text) as u64;
        match t.soarta {
            Soarta::Acelasi => acelasi += 1,
            Soarta::AcelasiCurat => acelasi_curat += 1,
            Soarta::Lipsa => lipsa += 1,
            Soarta::Schimbat => schimbate += 1,
        }
        let n = match &t.iesire {
            Some((s, n)) => {
                if n.cuvinte_de_citit == 0 {
                    fara_fraze += 1;
                } else {
                    fis[t.fisier].write_all(s.as_bytes()).map_err(|e| e.to_string())?;
                }
                if n.lacom {
                    lacom += 1;
                }
                tot.noi += n.noi;
                tot.noi_din_tabel += n.noi_din_tabel;
                tot.schimbate += n.schimbate;
                tot.valori_puse += n.valori_puse;
                tot.scoase += n.scoase;
                tot.goluri_aratate += n.goluri_aratate;
                tot.goluri_text += n.goluri_text;
                tot.cuvinte_de_citit += n.cuvinte_de_citit;
                tot.cuvinte_text += n.cuvinte_text;
                pe_text.push(n.noi + n.schimbate);
                *n
            }
            None => Numaratori::default(),
        };
        writeln!(rz, "{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}\t{}", t.id, t.soarta.nume(), n.noi, n.noi_din_tabel, n.schimbate,
            n.valori_puse, n.scoase, n.goluri_aratate, n.goluri_text, n.cuvinte_de_citit, n.cuvinte_text).map_err(|e| e.to_string())?;
    }
    for mut f in fis {
        f.flush().map_err(|e| e.to_string())?;
    }
    rz.flush().map_err(|e| e.to_string())?;
    pe_text.sort_unstable();
    let mediana = if pe_text.is_empty() { 0 } else { pe_text[pe_text.len() / 2] };
    let p90 = if pe_text.is_empty() { 0 } else { pe_text[pe_text.len() * 9 / 10] };
    let proc = if tot.cuvinte_text == 0 { 0.0 } else { 100.0 * tot.cuvinte_de_citit as f64 / tot.cuvinte_text as f64 };
    let mut o = String::from("{\n");
    o += &format!("  \"reguli\": \"{}\",\n  \"context\": {},\n", fraze::REGULI, context);
    o += &format!("  \"texte_vechi\": {},\n  \"ACELASI\": {},\n  \"ACELASI-CURAT\": {},\n  \"SCHIMBAT\": {},\n  \"LIPSA\": {},\n",
        texte.len(), acelasi, acelasi_curat, schimbate, lipsa);
    o += &format!("  \"schimbate_fara_fraze_schimbate\": {},\n  \"potrivire_lacoma\": {},\n", fara_fraze, lacom);
    o += &format!("  \"fraze_noi\": {},\n  \"fraze_noi_din_tabel\": {},\n  \"fraze_schimbate\": {},\n  \"valori_puse\": {},\n",
        tot.noi, tot.noi_din_tabel, tot.schimbate, tot.valori_puse);
    o += &format!("  \"fraze_scoase\": {},\n  \"goluri_in_ce_se_citeste\": {},\n  \"goluri_in_textele_schimbate\": {},\n",
        tot.scoase, tot.goluri_aratate, tot.goluri_text);
    o += &format!("  \"fraze_noi_sau_schimbate_pe_text\": {{\"mediana\": {}, \"p90\": {}}},\n", mediana, p90);
    o += &format!("  \"cuvinte_de_citit\": {},\n  \"cuvinte_textele_schimbate_intregi\": {},\n  \"cuvinte_toate_textele_vechi\": {},\n",
        tot.cuvinte_de_citit, tot.cuvinte_text, cuv_vechi_toate);
    o += &format!("  \"procent_de_citit_din_schimbate\": {:.2}\n}}\n", proc);
    std::io::stdout().write_all(o.as_bytes()).map_err(|e| e.to_string())?;
    eprintln!(
        "fraze_noi: {} texte · rămân {} · schimbate {} (fără fraze schimbate {}) · lipsă {} · de citit {} cuvinte din {} ({:.1} %)",
        texte.len(), acelasi + acelasi_curat, schimbate, fara_fraze, lipsa, tot.cuvinte_de_citit, tot.cuvinte_text, proc
    );
    Ok(())
}

fn main() {
    if let Err(e) = ruleaza() {
        eprintln!("fraze_noi: {}", e);
        std::process::exit(1);
    }
}
