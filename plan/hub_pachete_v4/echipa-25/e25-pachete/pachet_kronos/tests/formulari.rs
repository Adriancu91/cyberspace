//! Proba de aur a rundei a opta: C3 fără examene — șabloanele S124 / S127 / sociale, generatoarele cu `Random(1131)`,
//! filtrele de scurgeri și amestecul pașilor `formulari4` (S131) și `formulari3` (S129) dau exact ce dă unealta Kronos
//! neschimbată (`proba/valori_formulari.py`, Python 3.12; în locul examenelor: fișiere de formă și un filtru de probă
//! făcut din ieșirile generatorului, `tests/aur/formulari/filtru_proba.json`).

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::fapte::Fapte;
use pachet_kronos::formulari::{self, FiltruExamene, IntrareAmestec, Sabloane, Triplet};
use pachet_kronos::json::{self, Json};
use pachet_kronos::pyjson;
use pachet_kronos::sha256::sha256_hex;

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/formulari")
}

fn h(o: &Json) -> String {
    sha256_hex(pyjson::scrie_pe_rand(o).as_bytes())[..16].into()
}

fn lista(v: &[String]) -> Json {
    Json::Lista(v.iter().map(|s| Json::text(s)).collect())
}

fn asteptat() -> Vec<String> {
    fs::read_to_string(dosar().join("rezultate.txt")).unwrap().lines().map(String::from).collect()
}

fn linii_sabloane(nume: &str, s: &Sabloane) -> Vec<String> {
    s.iter().map(|(k, v)| format!("{} {} {} {}", nume, k, v.len(), h(&lista(v)))).collect()
}

#[test]
fn sabloanele_si_formele() {
    let f = Fapte::nou();
    let mut l = linii_sabloane("c124", &formulari::formulari_calcule_s124(&f));
    l.extend(linii_sabloane("c127", &formulari::formulari_calcule_s127(&f)));
    l.extend(linii_sabloane("soc", &formulari::sociale_s124(&f)));
    let probe = ["Cât face 3 + 7?", "Cât face 12,5 + 1.000?", "3x7", "Ana are 1 000 de mere și 2_3", "", "  ",
                 "Știi cât e 0007?", "Ce rezultat are 3 × 7?", "Împarte 21 în 7.", "x1y22z333", "N n N",
                 "Ce o să fac mâine?"];
    let z: Vec<String> = probe.iter().map(|s| formulari::formulare_fara_numere(&f, s)).collect();
    l.push(format!("z {}", h(&lista(&z))));
    let a = asteptat();
    let a: Vec<&String> = a.iter().filter(|x| !x.starts_with("pas ")).collect();
    assert_eq!(a.len(), l.len());
    for (x, y) in a.iter().zip(l.iter()) {
        assert_eq!(*x, y);
    }
}

fn texte_lista(v: &Json) -> Vec<Json> {
    match v {
        Json::Lista(xs) => xs.clone(),
        _ => panic!("nu e listă"),
    }
}

fn filtru_proba(f: &Fapte) -> FiltruExamene {
    let p = json::citeste(&fs::read_to_string(dosar().join("filtru_proba.json")).unwrap()).unwrap();
    let interzise: BTreeSet<Triplet> = texte_lista(p.cheie("interzise").unwrap())
        .iter()
        .map(|t| {
            let v = texte_lista(t);
            (v[0].ca_i64().unwrap(), v[1].ca_i64().unwrap(), String::from(v[2].ca_text().unwrap()))
        })
        .collect();
    FiltruExamene::din_examene(
        f,
        p.cheie("ex_form_tot").unwrap(),
        &texte_lista(p.cheie("ex_calc").unwrap()),
        &texte_lista(p.cheie("ex_chat").unwrap()),
        p.cheie("formulari_noi").unwrap(),
        p.cheie("examen_social").unwrap(),
        interzise,
    )
    .unwrap()
}

#[test]
fn pasii_formulari4_si_formulari3() {
    let f = Fapte::nou();
    let s116 = fs::read_to_string(dosar().join("s116.jsonl")).unwrap();
    let r2 = fs::read(dosar().join("r2.jsonl")).unwrap();
    let proba = filtru_proba(&f);
    let gol = FiltruExamene::gol();
    let variante: [(&str, &FiltruExamene, i128, usize, &str); 3] = [
        ("gol", &gol, formulari::SAMANTA_FORMULARI4, formulari::ORI_R2_6, "6"),
        ("proba", &proba, formulari::SAMANTA_FORMULARI4, formulari::ORI_R2_6, "6"),
        ("proba_s129", &proba, 1129, 2, "5"),
    ];
    let a: Vec<String> = asteptat().into_iter().filter(|x| x.starts_with("pas ")).collect();
    assert_eq!(a.len(), 3);
    for ((nume, filtru, samanta, ori_r2, sufix), asteptat) in variante.iter().zip(a.iter()) {
        let x = IntrareAmestec { s116: &s116, r2: &r2, filtru, samanta: *samanta, ori_r2: *ori_r2, sufix_id: sufix };
        let o = formulari::pas_amestec(&f, &x).unwrap();
        let linie = format!(
            "pas {} {} {} {} {} {} {} {} {}",
            nume,
            sha256_hex(o.perechi_calcule.as_bytes()),
            sha256_hex(o.perechi_sociale.as_bytes()),
            sha256_hex(o.antrenare.as_bytes()),
            o.perechi_total,
            o.scoase[0],
            o.scoase[1],
            o.scoase[2],
            h(&lista(&o.sabloane_scoase))
        );
        assert_eq!(&linie, asteptat, "varianta {}", nume);
    }
}

#[test]
fn splitlines_ca_python() {
    assert_eq!(formulari::splitlines("a\r\nb\rc\n\nd\u{2028}e\u{85}f"), vec!["a", "b", "c", "", "d", "e", "f"]);
    assert_eq!(formulari::splitlines("a\n"), vec!["a"]);
    assert_eq!(formulari::splitlines(""), Vec::<&str>::new());
    assert_eq!(formulari::splitlines("\n"), vec![""]);
}

#[test]
fn interzise_intoarse() {
    let mut s = BTreeSet::new();
    s.insert((3, 7, String::from("adunare")));
    s.insert((12, 4, String::from("scadere")));
    let r = formulari::interzise_s127(&s);
    assert!(r.contains(&(7, 3, String::from("adunare"))));
    assert!(!r.contains(&(4, 12, String::from("scadere"))));
    assert_eq!(r.len(), 3);
}

// --- runda a noua: `antrenare_info.json` (`proba/valori_formulari_info.py`) ----------------------------------------

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");

const NOTA4: &str = "S131: ca S129 (formulari3: aceleași șabloane, sociale, interdicții, înmulțirea 800), cu DOAR \
perechile „din text” ale lui #651 (r2, fără scurgeri) puse de 3 ori: chat × 5 + calcule × 4 + r2 × 3; \
random.Random(1131) pentru tot (generare și amestec).";
const NOTA3: &str = "S129: ca S127 (formulari2: aceleași șabloane, sociale, interdicții), cu înmulțirea 500 → 800 și \
perechile „din text” ale lui #651 (r2, fără scurgeri) puse de 2 ori: chat × 5 + calcule × 4 + r2 × 2; \
random.Random(1129) pentru tot (generare și amestec).";

/// Octeții examenelor de probă, cum îi scrie proba (`json.dumps(..., ensure_ascii=False)`).
fn examene_proba(p: Option<&Json>) -> [String; 3] {
    let gol = Json::Lista(vec![]);
    let (chat, calc, form) = match p {
        Some(p) => (p.cheie("ex_chat").unwrap().clone(), p.cheie("ex_calc").unwrap().clone(),
                    p.cheie("ex_form_tot").unwrap().clone()),
        None => (gol.clone(), gol, json::citeste(r#"{"sabloane_calcule": {}, "perechi": []}"#).unwrap()),
    };
    let ob = |v: Json| pyjson::scrie_pe_rand(&Json::obiect(vec![("perechi", v)]));
    [sha256_hex(ob(chat).as_bytes()), sha256_hex(ob(calc).as_bytes()), sha256_hex(pyjson::scrie_pe_rand(&form).as_bytes())]
}

fn secunde(info: &str) -> i64 {
    json::citeste(info).unwrap().cheie("secunde").unwrap().ca_i64().unwrap()
}

#[test]
fn antrenare_info_ca_unealta() {
    let f = Fapte::nou();
    let tok = pachet_kronos::tokenizer::Tokenizer::din_kgr1(KGR).unwrap();
    let s116 = fs::read_to_string(dosar().join("s116.jsonl")).unwrap();
    let r2 = fs::read(dosar().join("r2.jsonl")).unwrap();
    let p = json::citeste(&fs::read_to_string(dosar().join("filtru_proba.json")).unwrap()).unwrap();
    let proba = filtru_proba(&f);
    let gol = FiltruExamene::gol();
    let variante: [(&str, &FiltruExamene, Option<&Json>, i128, usize, &str, i128, &str); 3] = [
        ("gol", &gol, None, formulari::SAMANTA_FORMULARI4, formulari::ORI_R2_6, "6", 1311, NOTA4),
        ("proba", &proba, Some(&p), formulari::SAMANTA_FORMULARI4, formulari::ORI_R2_6, "6", 1311, NOTA4),
        ("proba_s129", &proba, Some(&p), 1129, 2, "5", 1291, NOTA3),
    ];
    for (nume, filtru, ex, samanta, ori_r2, sufix, s_ex, nota) in variante {
        let asteptat = fs::read_to_string(dosar().join(format!("info_{}.json", nume))).unwrap();
        let x = IntrareAmestec { s116: &s116, r2: &r2, filtru, samanta, ori_r2, sufix_id: sufix };
        let o = formulari::pas_amestec(&f, &x).unwrap();
        let [sc, sk, sf] = examene_proba(ex);
        let (sha_s116, sha_r2) = (sha256_hex(s116.as_bytes()), sha256_hex(&r2));
        let xi = formulari::IntrareInfo {
            nota, samanta_exemple: s_ex, ori_r2,
            sha_s116: &sha_s116, sha_r2: &sha_r2,
            sha_examen_chat: &sc, sha_examen_calcule: &sk, sha_examen_formulari: &sf,
            secunde: secunde(&asteptat),
        };
        let (info, curat) = formulari::antrenare_info(&f, &tok, filtru, &o, &xi).unwrap();
        assert!(curat, "varianta {}", nume);
        if info != asteptat {
            for (i, (a, b)) in info.lines().zip(asteptat.lines()).enumerate() {
                assert_eq!(a, b, "varianta {}, rândul {}", nume, i + 1);
            }
        }
        assert_eq!(info, asteptat, "varianta {}", nume);
    }
}

#[test]
fn verificarea_finala_gaseste_scurgerile() {
    // fișierul variantei „gol” are scurgeri față de filtrul de probă: numărătorile uneltei, nu doar zerouri
    let f = Fapte::nou();
    let s116 = fs::read_to_string(dosar().join("s116.jsonl")).unwrap();
    let r2 = fs::read(dosar().join("r2.jsonl")).unwrap();
    let gol = FiltruExamene::gol();
    let x = IntrareAmestec { s116: &s116, r2: &r2, filtru: &gol, samanta: formulari::SAMANTA_FORMULARI4,
                             ori_r2: formulari::ORI_R2_6, sufix_id: "6" };
    let o = formulari::pas_amestec(&f, &x).unwrap();
    let (fin, curat) = formulari::verificare_finala(&f, &filtru_proba(&f), &o.antrenare).unwrap();
    assert!(!curat);
    assert_eq!(pyjson::scrie(&fin), fs::read_to_string(dosar().join("final_gol_cu_proba.json")).unwrap());
}
