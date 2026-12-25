//! `discutii`: arhiva Wikipediei (`…-pages-articles….xml.bz2`) → firele de discuții (`fire.jsonl`), perechile în forma
//! veriga de conversație Kronos (`perechi.jsonl`) și `manifest.json`. Regulile: `../DISCUTII.md`.
//!
//! ```text
//! cargo run --release --bin discutii -- --arhiva rowiki-…-pages-articles-multistream.xml.bz2 --iesire <dosar>
//!     [--prefix Wikipedia:Oracol --prefix Wikipedia:Cafenea] [--tokenizer bpe_16384.json] [--sha256-sursa <suma>]
//! ```
//! Mai multe `--arhiva` se citesc la rând (de exemplu fluxuri luate separat).
//!
//! Runda a șaisprezecea: `--anonim` scoate numele cu `pachet_kronos::anonim` (fraza pusă la loc, fără `[utilizator]`;
//! `../ANONIM.md`); programul `anonimizeaza` e același, cu `--anonim` din oficiu. `--spatiu 1` citește discuțiile
//! articolelor (arhiva `pages-meta-current`) cu regulile din `biblioteca/retete/discutii-articole/RETETA.md` §3 (și
//! `--anonim` din oficiu; `--fara-anonim` îl oprește), fără paginile articolelor despre oameni în viață:
//! `--vii rafturi.tsv` (coloana a patra are `SEMN-in-viata`, scrisă de `raft`) sau `--vii-categorii categorii.jsonl`
//! (categoriile care se termină în „în viață”). Scrie `fire.jsonl` și `numaratori.json` (doar numere).

mod comun;

use std::fs;
use std::io::Write;
use std::path::PathBuf;

use pachet_kronos::discutii::{self, Fir};
use pachet_kronos::json::Json;
use pachet_kronos::pyjson;
use pachet_kronos::sha256::Sha256;
use pachet_kronos::tokenizer::Tokenizer;

fn ia(a: &[String], nume: &str) -> Vec<String> {
    a.iter().enumerate().filter(|(_, x)| *x == nume).filter_map(|(i, _)| a.get(i + 1).cloned()).collect()
}

fn tip(pagina: &str) -> &'static str {
    if pagina.starts_with("Wikipedia:Oracol") {
        "oracol"
    } else if pagina.starts_with("Wikipedia:Cafenea") {
        "cafenea"
    } else {
        "discutie"
    }
}

#[derive(Default)]
struct Sume {
    fire: u64,
    replici: u64,
    replici_intrebator: u64,
    perechi: u64,
    simboluri_fire: u64,
    simboluri_perechi: u64,
}

#[allow(dead_code)]
fn main() {
    principal(false)
}

pub fn principal(anonim_implicit: bool) {
    if let Err(e) = ruleaza(anonim_implicit) {
        eprintln!("{}", e);
        std::process::exit(2);
    }
}

/// Titlurile articolelor despre oameni în viață, din `rafturi.tsv` (semnul `SEMN-in-viata`) sau din `categorii.jsonl`.
fn vii(a: &[String]) -> Result<Option<std::collections::BTreeSet<String>>, String> {
    use std::io::BufRead;
    let mut v = std::collections::BTreeSet::new();
    if let Some(p) = ia(a, "--vii").pop() {
        let f = fs::File::open(&p).map_err(|e| format!("{}: {}", p, e))?;
        for r in std::io::BufReader::new(f).lines() {
            let r = r.map_err(|e| e.to_string())?;
            let c: Vec<&str> = r.split('\t').collect();
            if c.len() >= 4 && c[3].split(',').any(|x| x == "SEMN-in-viata") {
                v.insert(String::from(c[1]));
            }
        }
        return Ok(Some(v));
    }
    if let Some(p) = ia(a, "--vii-categorii").pop() {
        let f = fs::File::open(&p).map_err(|e| format!("{}: {}", p, e))?;
        for r in std::io::BufReader::new(f).lines() {
            let r = r.map_err(|e| e.to_string())?;
            if r.is_empty() {
                continue;
            }
            let j = pachet_kronos::json::citeste(&r).map_err(|e| format!("{}: {}", p, e))?;
            let mut cs = Vec::new();
            for k in ["categorii", "din_formate"] {
                if let Some(Json::Lista(l)) = j.cheie(k) {
                    cs.extend(l.iter().filter_map(|x| x.ca_text().map(String::from)));
                }
            }
            if cs.iter().any(|c| pachet_kronos::raft::e_in_viata(c)) {
                if let Some(t) = j.cheie("title").and_then(|x| x.ca_text()) {
                    v.insert(String::from(t));
                }
            }
        }
        return Ok(Some(v));
    }
    Ok(None)
}

fn ruleaza(anonim_implicit: bool) -> Result<(), String> {
    let a: Vec<String> = std::env::args().collect();
    let spatiu = ia(&a, "--spatiu").pop().unwrap_or_else(|| String::from("4"));
    if spatiu != "4" && spatiu != "1" {
        return Err(String::from("--spatiu e 4 (paginile „Wikipedia:”) sau 1 (discuțiile articolelor)"));
    }
    let articole = spatiu == "1";
    let anonim = !a.iter().any(|x| x == "--fara-anonim") && (anonim_implicit || articole || a.iter().any(|x| x == "--anonim"));
    let mut opt = discutii::Optiuni { anonim, articole, nume_globale: Vec::new() };
    let vii = vii(&a)?;
    if articole && vii.is_none() {
        return Err(String::from("la --spatiu 1 trebuie --vii rafturi.tsv sau --vii-categorii categorii.jsonl (RETETA.md §3.3)"));
    }
    let mut pagini_vii = 0u64;
    let mut nume_lasate = 0usize;
    let arhive = ia(&a, "--arhiva");
    let iesire = PathBuf::from(ia(&a, "--iesire").pop().ok_or("lipsește --iesire")?);
    if arhive.is_empty() {
        return Err(String::from("lipsește --arhiva"));
    }
    let mut prefixe = ia(&a, "--prefix");
    if prefixe.is_empty() {
        prefixe = discutii::PREFIXE.iter().map(|s| String::from(*s)).collect();
    }
    let pref: Vec<&str> = prefixe.iter().map(|s| s.as_str()).collect();
    let tok = match ia(&a, "--tokenizer").pop() {
        Some(p) => {
            let b = fs::read(&p).map_err(|e| format!("{}: {}", p, e))?;
            Some(if p.ends_with(".kgr") {
                Tokenizer::din_kgr1(&b)?
            } else {
                Tokenizer::din_json(std::str::from_utf8(&b).map_err(|_| String::from("tokenizerul nu e UTF-8"))?)?
            })
        }
        None => None,
    };
    let sha_cerut = ia(&a, "--sha256-sursa").pop();
    if iesire.exists() {
        return Err(format!("{} există deja: nu scriu peste el", iesire.display()));
    }
    fs::create_dir_all(&iesire).map_err(|e| e.to_string())?;
    let mut ff = fs::File::create(iesire.join("fire.jsonl")).map_err(|e| e.to_string())?;
    let mut fp = fs::File::create(iesire.join("perechi.jsonl")).map_err(|e| e.to_string())?;
    let (mut hf, mut hp) = (Sha256::new(), Sha256::new());
    let mut s = Sume::default();
    let mut pana2022 = Sume::default();
    let mut fara_an = 0u64;
    let mut num = discutii::Numaratori::default();
    let mut pagini_luate: Vec<Json> = Vec::new();
    let mut in_arhive: Vec<Json> = Vec::new();
    let mut pagini_citite = 0u64;
    // cu `anonim`, pe paginile „Wikipedia:”: o primă trecere culege numele din legăturile TUTUROR paginilor luate (un
    // om pomenit într-o pagină în care n-a semnat e tot un utilizator); ANONIM.md §1
    if anonim && !articole && !a.iter().any(|x| x == "--doar-numele-paginii") {
        let mut texte: Vec<String> = Vec::new();
        for arh in &arhive {
            comun::pagini_din_arhiva(arh, |p| {
                if discutii::se_ia(&p.titlu, &p.ns, p.redirect.is_some(), &pref) {
                    texte.push(p.text.clone());
                }
                Ok(())
            })?;
        }
        let t: Vec<&str> = texte.iter().map(|x| x.as_str()).collect();
        let (v, l) = discutii::nume_globale(&t, 3);
        opt.nume_globale = v;
        nume_lasate = l;
    }
    for arh in &arhive {
        let c = comun::pagini_din_arhiva(arh, |p| {
            if articole {
                if p.ns != "1" || p.redirect.is_some() {
                    return Ok(());
                }
                let articol = p.titlu.split_once(':').map(|x| x.1).unwrap_or(&p.titlu);
                if vii.as_ref().is_some_and(|v| v.contains(articol)) {
                    pagini_vii += 1;
                    return Ok(());
                }
            } else if !discutii::se_ia(&p.titlu, &p.ns, p.redirect.is_some(), &pref) {
                return Ok(());
            }
            let (fire, n) = discutii::fire_cu(&p.text, &opt);
            num.aduna(&n);
            if !articole {
                pagini_luate.push(Json::obiect(vec![
                    ("id", Json::text(&p.id)),
                    ("titlu", Json::text(&p.titlu)),
                    ("fire", Json::Int(fire.len() as i64)),
                ]));
            } else {
                pagini_luate.push(Json::Nul);
            }
            for f in &fire {
                let r = discutii::rand_fir(&p.id, &p.titlu, f);
                ff.write_all(r.as_bytes()).map_err(|e| e.to_string())?;
                hf.actualizeaza(r.as_bytes());
                let simb = |f: &Fir| -> u64 {
                    tok.as_ref().map_or(0, |t| {
                        let mut x = f.intrebare.clone();
                        for r in &f.raspunsuri {
                            x.push('\n');
                            x.push_str(&r.text);
                        }
                        t.codifica(&x).len() as u64
                    })
                };
                let sf = simb(f);
                let adauga = |s: &mut Sume| {
                    s.fire += 1;
                    s.replici += f.raspunsuri.len() as u64;
                    s.replici_intrebator += f.raspunsuri.iter().filter(|r| r.de_la_intrebator).count() as u64;
                    s.simboluri_fire += sf;
                };
                adauga(&mut s);
                match f.an {
                    Some(an) if an <= 2022 => adauga(&mut pana2022),
                    None => fara_an += 1,
                    _ => {}
                }
                if articole {
                    continue;
                }
                if let Some(r) = discutii::primul_raspuns(f) {
                    let id = format!("disc_{}_{}", p.id, f.nr);
                    let rp = discutii::rand_pereche(tip(&p.titlu), f, r, &id);
                    fp.write_all(rp.as_bytes()).map_err(|e| e.to_string())?;
                    hp.actualizeaza(rp.as_bytes());
                    let sp = tok.as_ref().map_or(0, |t| {
                        let text = format!("{} {}\n<|endoftext|>\n", discutii::intrebarea(&f.intrebare), r.text.trim());
                        t.codifica(&text).len() as u64
                    });
                    s.perechi += 1;
                    s.simboluri_perechi += sp;
                    if f.an.is_some_and(|an| an <= 2022) {
                        pana2022.perechi += 1;
                        pana2022.simboluri_perechi += sp;
                    }
                }
            }
            Ok(())
        })?;
        pagini_citite += c.pagini;
        let nume = std::path::Path::new(arh).file_name().map(|x| x.to_string_lossy().into_owned()).unwrap_or_default();
        in_arhive.push(Json::obiect(vec![
            ("fisier", Json::Text(nume)),
            ("octeti", Json::Int(c.octeti as i64)),
            ("sha256", Json::Text(c.sha256.clone())),
        ]));
        if let Some(cerut) = &sha_cerut {
            if arhive.len() == 1 && *cerut != c.sha256 {
                return Err(format!("suma arhivei e {}, nu {}", c.sha256, cerut));
            }
        }
    }
    let sume = |s: &Sume| {
        let mut v = vec![
            ("fire", Json::Int(s.fire as i64)),
            ("replici", Json::Int(s.replici as i64)),
            ("replici_de_la_intrebator", Json::Int(s.replici_intrebator as i64)),
            ("perechi", Json::Int(s.perechi as i64)),
        ];
        if tok.is_some() {
            v.push(("simboluri_fire", Json::Int(s.simboluri_fire as i64)));
            v.push(("simboluri_perechi", Json::Int(s.simboluri_perechi as i64)));
        }
        Json::obiect(v)
    };
    let (sha_f, sha_p) = (pachet_kronos::sha256::hex(&hf.termina()), pachet_kronos::sha256::hex(&hp.termina()));
    let k = &num.anonim;
    let bloc_anonim = Json::obiect(vec![
        ("reguli", Json::text(pachet_kronos::anonim::REGULI)),
        ("adresari_scoase", Json::Int(k.adresari as i64)),
        ("dupa_salut_scoase", Json::Int(k.dupa_salut as i64)),
        ("formule_scoase", Json::Int(k.formule as i64)),
        ("vocative_scoase", Json::Int(k.vocative as i64)),
        ("pomeniri_inlocuite_cu_cuvant_neutru", Json::Int(k.pomeniri as i64)),
        ("apozitii_scoase", Json::Int(k.apozitii as i64)),
        ("resturi_de_semnatura_scoase", Json::Int(k.resturi_semnatura as i64)),
        ("nume_cautate_din_toate_paginile", Json::Int(opt.nume_globale.len() as i64)),
        ("nume_lasate_deoparte_fiind_si_cuvinte_obisnuite", Json::Int(nume_lasate as i64)),
        ("din_ele_grupuri_la_plural", Json::Int(k.grupuri as i64)),
        ("ramase_cu_semnul_NUME", Json::Int(k.ramase as i64)),
        ("fire_cu_semnul_NUME", Json::Int(num.fire_cu_nume as i64)),
        ("bucati_de_nume_ale_vorbitorilor_gasite", Json::Int(num.parti_nume as i64)),
    ]);
    let bloc_articole = Json::obiect(vec![
        ("pagini_aruncate_oameni_in_viata", Json::Int(pagini_vii as i64)),
        ("fire_aruncate_email", Json::Int(num.fire_email as i64)),
        ("fire_aruncate_telefon", Json::Int(num.fire_telefon as i64)),
        ("fire_aruncate_adresa", Json::Int(num.fire_adresa as i64)),
        ("replici_robot", Json::Int(num.replici_robot as i64)),
        ("replici_doar_sablon", Json::Int(num.replici_sablon as i64)),
        ("replici_sub_3_cuvinte", Json::Int(num.replici_scurte as i64)),
        ("fire_un_singur_vorbitor", Json::Int(num.fire_un_vorbitor as i64)),
        ("fire_fara_raspuns_peste_20_de_cuvinte", Json::Int(num.fire_fara_raspuns_lung as i64)),
    ]);
    if articole {
        let numar = Json::obiect(vec![
            ("reguli", Json::text(discutii::REGULI)),
            ("reteta", Json::text("biblioteca/retete/discutii-articole/RETETA.md §3")),
            ("desfacere", Json::text(pachet_kronos::wikitext::DESFACERE)),
            ("arhive", Json::Lista(in_arhive)),
            ("pagini_citite", Json::Int(pagini_citite as i64)),
            ("pagini_luate", Json::Int(pagini_luate.len() as i64)),
            ("total", sume(&s)),
            ("pana_in_2022", sume(&pana2022)),
            ("fire_fara_an", Json::Int(fara_an as i64)),
            ("lasate_deoparte", Json::obiect(vec![
                ("sectiuni", Json::Int(num.sectiuni as i64)),
                ("fara_raspuns", Json::Int(num.fara_raspuns as i64)),
                ("fara_intrebare", Json::Int(num.fara_intrebare as i64)),
                ("replici_goale", Json::Int(num.replici_goale as i64)),
                ("semnaturi_scoase", Json::Int(num.semnaturi as i64)),
                ("nume_gasite", Json::Int(num.nume_inlocuite as i64)),
            ])),
            ("articole", bloc_articole),
            ("anonim", if anonim { bloc_anonim } else { Json::Nul }),
            ("sha256", Json::obiect(vec![("fire.jsonl", Json::Text(sha_f.clone()))])),
        ]);
        let m = pyjson::scrie(&numar);
        let _ = fs::remove_file(iesire.join("perechi.jsonl"));
        fs::write(iesire.join("numaratori.json"), m.as_bytes()).map_err(|e| e.to_string())?;
        println!("{}", m);
        return Ok(());
    }
    let manifest = Json::obiect(vec![
        ("reguli", Json::text(discutii::REGULI)),
        ("desfacere", Json::text(pachet_kronos::wikitext::DESFACERE)),
        ("arhive", Json::Lista(in_arhive)),
        ("prefixe", Json::Lista(prefixe.iter().map(|p| Json::text(p)).collect())),
        ("pagini_citite", Json::Int(pagini_citite as i64)),
        ("pagini_luate", Json::Lista(pagini_luate)),
        ("total", sume(&s)),
        ("pana_in_2022", sume(&pana2022)),
        ("fire_fara_an", Json::Int(fara_an as i64)),
        ("lasate_deoparte", Json::obiect(vec![
            ("sectiuni", Json::Int(num.sectiuni as i64)),
            ("fara_raspuns", Json::Int(num.fara_raspuns as i64)),
            ("fara_intrebare", Json::Int(num.fara_intrebare as i64)),
            ("replici_goale", Json::Int(num.replici_goale as i64)),
            ("semnaturi_scoase", Json::Int(num.semnaturi as i64)),
            ("nume_inlocuite", Json::Int(num.nume_inlocuite as i64)),
        ])),
        ("forma_perechi", Json::text(
            "prompt = „Întrebare: <întrebarea>⏎Răspuns:”, raspuns = primul răspuns care nu e al celui care a întrebat; \
             textul antrenat (veriga Kronos) = prompt + \" \" + raspuns.strip() + \"\\n<|endoftext|>\\n\"")),
        ("sha256", Json::obiect(vec![("fire.jsonl", Json::Text(sha_f)), ("perechi.jsonl", Json::Text(sha_p))])),
    ]);
    let manifest = match manifest {
        Json::Obiect(mut o) if anonim => {
            o.push((String::from("anonim"), bloc_anonim));
            Json::Obiect(o)
        }
        m => m,
    };
    let m = pyjson::scrie(&manifest);
    fs::write(iesire.join("manifest.json"), m.as_bytes()).map_err(|e| e.to_string())?;
    println!("{}", m);
    Ok(())
}
