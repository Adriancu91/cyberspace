//! Runda a treisprezecea: veriga C4 (`unelte/s217_conversatie_pas.py curata`) față de unealta neschimbată, rulată de
//! `proba/valori_c4.py` pe intrarea din `tests/aur/c4/` (sursa = ieșirea C3 „gol” a probei + `sursa_adaos.jsonl`).

use std::path::{Path, PathBuf};

use pachet_kronos::c4::{self, Intrari};
use pachet_kronos::fapte::Fapte;
use pachet_kronos::formulari::{self, FiltruExamene, IntrareAmestec};
use pachet_kronos::json::{self, Json};
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::tokenizer::Tokenizer;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn sursa() -> Vec<u8> {
    let d = aur().join("formulari");
    let s116 = std::fs::read_to_string(d.join("s116.jsonl")).unwrap();
    let r2 = std::fs::read(d.join("r2.jsonl")).unwrap();
    let gol = FiltruExamene::gol();
    let x = IntrareAmestec { s116: &s116, r2: &r2, filtru: &gol, samanta: formulari::SAMANTA_FORMULARI4,
                             ori_r2: formulari::ORI_R2_6, sufix_id: "6" };
    let o = formulari::pas_amestec(&Fapte::nou(), &x).unwrap();
    // aceeași sursă ca la unealta Kronos (rândul „pas gol” din tests/aur/formulari/rezultate.txt)
    assert_eq!(sha256_hex(o.antrenare.as_bytes()), "c1573e2d826a84380e8361b1cc5f0641d15b468daa3863fecfdc4ca81d816bd2");
    let mut b = o.antrenare.into_bytes();
    b.extend(std::fs::read(aur().join("c4/sursa_adaos.jsonl")).unwrap());
    b
}

fn tok() -> Tokenizer {
    Tokenizer::din_kgr1(&std::fs::read(aur().join("../../../../../integrare/kronos/vectori/mic_f32.kgr")).unwrap()).unwrap()
}

fn obiect_lista(v: &[(String, u64)]) -> Json {
    Json::Obiect(v.iter().map(|(k, n)| (k.clone(), Json::Int(*n as i64))).collect())
}

fn ruleaza(tinut: &[u8], s: &[u8]) -> c4::Iesire {
    let d = aur().join("c4");
    let ex: Vec<(String, Vec<u8>)> = ["examen_chat", "examen_calcule", "examen_formulari"]
        .iter().map(|n| (n.to_string(), std::fs::read(d.join(format!("{}.json", n))).unwrap())).collect();
    let r1 = std::fs::read(d.join("r1.jsonl")).unwrap();
    let trad = std::fs::read(d.join("traduceri.jsonl")).unwrap();
    assert_eq!(std::fs::read_to_string(d.join("surse_excluse.txt")).unwrap(), "traduceri.jsonl\n");
    let x = Intrari {
        sursa: s, tinut, examene: ex.iter().map(|(n, b)| (n.clone(), &b[..])).collect(), r1: &r1, excluse: vec![&trad[..]],
    };
    c4::curata(&x, &tok()).unwrap()
}

#[test]
fn ca_unealta_kronos_pana_la_capat() {
    let d = aur().join("c4");
    let s = sursa();
    let o = ruleaza(&std::fs::read(d.join("tinut.jsonl")).unwrap(), &s);
    let r = json::citeste(&std::fs::read_to_string(d.join("curatare.json")).unwrap()).unwrap();
    let g = |k: &str| r.cheie(k).unwrap().clone();
    assert!(o.curat);
    assert_eq!(g("sursa").cheie("inregistrari").unwrap().ca_i64(), Some(o.inregistrari as i64));
    assert_eq!(g("sursa").cheie("sha256").unwrap().ca_text(), Some(sha256_hex(&s).as_str()));
    assert_eq!(obiect_lista(&o.motive), g("scoase_pe_motiv"), "motivele și ordinea lor");
    assert_eq!(g("scoase_total").ca_i64(), Some(o.motive.iter().map(|x| x.1 as i64).sum()));
    assert_eq!(g("pastrate").ca_i64(), Some(o.pastrate as i64));
    assert_eq!(g("pastrate_unice").ca_i64(), Some(o.pastrate_unice as i64));
    assert_eq!(obiect_lista(&o.pastrate_pe_fel), g("pastrate_pe_fel"), "pe fel, în ordinea most_common");
    assert_eq!(g("informativ_bucata_de_6_cu_textele_R1_ramase").ca_i64(), Some(o.informativ_r1_text as i64));
    let c = g("cautare_pe_text_inainte_de_codificare");
    assert_eq!(c.cheie("prompt_si_raspuns_ca_subsir").unwrap().ca_i64(), Some(0));
    assert_eq!(g("simboluri").ca_i64(), Some(o.simboluri.len() as i64));
    assert_eq!(g("endoftext").ca_i64(), Some(o.endoftext as i64));
    assert_eq!(g("id_endoftext").ca_i64(), Some(o.id_endoftext as i64));
    assert_eq!(g("inregistrari_texte_unice").ca_i64(), Some(o.texte_unice as i64));
    assert_eq!(g("sha256_sir_int16_le").ca_text(), Some(sha256_hex(&c4::octeti_int16(&o.simboluri)).as_str()), "șirul de simboluri");
    // fiecare motiv al uneltei a fost atins
    assert_eq!(o.motive.len(), 9, "{:?}", o.motive);
}

#[test]
fn se_opreste_ca_unealta_la_cautarea_pe_text() {
    let d = aur().join("c4");
    let t = std::fs::read_to_string(d.join("tinut.jsonl")).unwrap();
    let mut r: Vec<&str> = t.lines().collect();
    r.pop();
    let ultim = std::fs::read_to_string(d.join("tinut_oprit_ultimul.jsonl")).unwrap();
    let tinut = format!("{}\n{}", r.join("\n"), ultim);
    let o = ruleaza(tinut.as_bytes(), &sursa());
    let txt = std::fs::read_to_string(d.join("oprit.txt")).unwrap();
    assert!(txt.starts_with("cod 1\n"));
    let cautare = txt.lines().find(|l| l.starts_with("cautare ")).unwrap();
    let cj = json::citeste(&cautare["cautare ".len()..]).unwrap();
    assert!(!o.curat);
    assert!(o.simboluri.is_empty());
    assert_eq!(cj.cheie("prompt_si_raspuns_ca_subsir").unwrap().ca_i64(), Some(o.cautare.prompt_si_raspuns_ca_subsir as i64));
    assert_eq!(cj.cheie("rand_json_identic").unwrap().ca_i64(), Some(o.cautare.rand_json_identic as i64));
    assert_eq!(cj.cheie("cheie_identica").unwrap().ca_i64(), Some(o.cautare.cheie_identica as i64));
    assert_eq!(cj.cheie("exemple_subsir").unwrap(), &Json::Lista(o.cautare.exemple_subsir.clone()));
    let sc = txt.lines().find(|l| l.starts_with("scoase ")).unwrap();
    let (m, p) = sc["scoase ".len()..].rsplit_once(" pastrate ").unwrap();
    assert_eq!(json::citeste(m).unwrap(), obiect_lista(&o.motive));
    assert_eq!(p.parse::<usize>().unwrap(), o.pastrate);
}

#[test]
fn randurile_ca_splitlines() {
    assert_eq!(c4::splitlines("a\nb\r\nc\rd\u{2028}e\u{85}f\x0b"), vec!["a", "b", "c", "d", "e", "f"]);
    assert_eq!(c4::splitlines("a\n\nb"), vec!["a", "", "b"]);
    assert_eq!(c4::splitlines(""), Vec::<&str>::new());
}

#[test]
fn cere_exact_1500() {
    let d = aur().join("c4");
    let t = std::fs::read_to_string(d.join("tinut.jsonl")).unwrap();
    let mai_putine: String = t.lines().skip(1).map(|l| format!("{}\n", l)).collect();
    let ex = std::fs::read(d.join("examen_chat.json")).unwrap();
    let x = Intrari { sursa: b"", tinut: mai_putine.as_bytes(), examene: vec![("examen_chat".into(), &ex[..])], r1: b"", excluse: vec![] };
    assert!(c4::curata(&x, &tok()).is_err());
}
