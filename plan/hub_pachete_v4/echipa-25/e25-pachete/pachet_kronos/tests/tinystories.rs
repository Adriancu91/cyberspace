//! Proba de aur a verigii 3 (runda a patra): pregătirea TinyStories din crate (`tinystories::pregateste`) scrie
//! aceleași `antrenare.txt`, `validare.txt` și `info.json` (octet cu octet) ca unealta lui Kronos
//! `module/date_tinystories.py` (Python 3.12.3), pe cele 3 cazuri din `tests/aur/tinystories/` (`proba_aur_5.py`:
//! texte de umplutură în formatul TinyStories, nu TinyStories). Plus `_povesti_intregi` pe 5.001 de lungimi.

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::tinystories::{self, Cerute, Intrare};
use pachet_kronos::Randuri;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/tinystories")
}

fn cazuri() -> (Json, String, String) {
    let j = json::citeste(&fs::read_to_string(aur().join("cazuri.json")).unwrap()).unwrap();
    let ut = j.cheie("url_antrenare").unwrap().ca_text().unwrap().to_string();
    let uv = j.cheie("url_validare").unwrap().ca_text().unwrap().to_string();
    (j, ut, uv)
}

fn cerute(s: &Json, ut: &str, uv: &str) -> Cerute {
    let f = |k: &str| s.cheie(k).and_then(|v| v.ca_f64()).unwrap_or(0.0);
    let fara = match s.cheie("fara_povestile_din") {
        Some(Json::Lista(v)) => v.iter().map(|x| x.ca_text().unwrap().to_string()).collect(),
        _ => Vec::new(),
    };
    Cerute {
        megaocteti: f("megaocteti"),
        procent_validare: f("procent_validare"),
        url_antrenare: ut.to_string(),
        url_validare: uv.to_string(),
        decalaj_antrenare_mo: f("decalaj_antrenare_mo"),
        decalaj_validare_mo: f("decalaj_validare_mo"),
        fara_povestile_din: fara,
        validare_din: s.cheie("validare_din").and_then(|v| v.ca_text()).unwrap_or("").to_string(),
    }
}

/// Fișierele `antrenare.txt` / `validare.txt` care există într-un dosar `fara_povestile_din` (doar cel al cazului
/// „bucata”, scris de Python; celălalt dosar nu există).
fn alte(c: &Cerute) -> Vec<Vec<u8>> {
    let mut v = Vec::new();
    for d in c.fara_povestile_din.iter() {
        if d.ends_with("/bucata") {
            for n in ["antrenare.txt", "validare.txt"] {
                v.push(fs::read(aur().join("bucata").join(n)).unwrap());
            }
        }
    }
    v
}

fn ruleaza(c: &Cerute, r: Randuri) -> Result<tinystories::Iesire, String> {
    let tren = fs::read(aur().join("tren.txt")).unwrap();
    let valid = fs::read(aur().join("valid.txt")).unwrap();
    let r2 = fs::read(aur().join("r2_validare.txt")).unwrap();
    let alte = alte(c);
    let i = Intrare {
        antrenare: tinystories::felie(&tren, c.bucata_antrenare()),
        validare: c.bucata_validare().map(|b| tinystories::felie(&valid, b)),
        validare_din: if c.validare_din.is_empty() { None } else { Some(&r2[..]) },
        alte: alte.iter().map(|x| &x[..]).collect(),
    };
    tinystories::pregateste(c, &i, r)
}

fn windows(b: &[u8]) -> Vec<u8> {
    let mut o = Vec::new();
    for &x in b {
        if x == b'\n' {
            o.push(b'\r');
        }
        o.push(x);
    }
    o
}

#[test]
fn tinystories_identic_cu_python() {
    let (j, ut, uv) = cazuri();
    let lista = match j.cheie("cazuri") {
        Some(Json::Obiect(kv)) => kv.clone(),
        _ => panic!(),
    };
    assert_eq!(lista.len(), 3);
    for (caz, s) in lista.iter() {
        let c = cerute(s, &ut, &uv);
        let iesire = ruleaza(&c, Randuri::Linux).unwrap();
        let d = aur().join(caz);
        assert!(iesire.antrenare == fs::read(d.join("antrenare.txt")).unwrap(), "{}: antrenare.txt", caz);
        assert!(iesire.validare == fs::read(d.join("validare.txt")).unwrap(), "{}: validare.txt", caz);
        assert_eq!(String::from_utf8(iesire.info_json.clone()).unwrap(),
                   fs::read_to_string(d.join("info.json")).unwrap(), "{}: info.json", caz);
        // pe Windows: aceleași texte cu `\r\n` (write_text); copia validării rămâne octet cu octet
        let w = ruleaza(&c, Randuri::Windows).unwrap();
        assert!(w.antrenare == windows(&iesire.antrenare) && w.info_json == windows(&iesire.info_json));
        if c.validare_din.is_empty() {
            assert!(w.validare == windows(&iesire.validare));
        } else {
            assert!(w.validare == iesire.validare);
        }
    }
}

#[test]
fn fara_povesti_ramase_e_eroare_ca_in_python() {
    // aceeași situație în care unealta Python a ridicat ValueError la prima încercare a probei: antrenarea întreagă
    // e deja în setul „bucata”
    let (_, ut, uv) = cazuri();
    let c = Cerute {
        megaocteti: 0.02, procent_validare: 0.2, url_antrenare: ut, url_validare: uv, decalaj_antrenare_mo: 0.002,
        decalaj_validare_mo: 0.004, fara_povestile_din: vec![String::from("/tmp/claude-0/lucru5/bucata")],
        validare_din: String::new(),
    };
    let e = ruleaza(&c, Randuri::Linux).err().expect("trebuia să fie eroare");
    assert!(e.contains("nu are destule povești întregi"));
}

#[test]
fn povesti_intregi_identic_cu_python() {
    let tren = fs::read(aur().join("tren.txt")).unwrap();
    let t = fs::read_to_string(aur().join("povesti_intregi.txt")).unwrap();
    let mut cate = 0;
    for l in t.lines() {
        let p: Vec<usize> = l.split_whitespace().map(|x| x.parse().unwrap()).collect();
        let v = tinystories::povesti_intregi(&tren[..p[0]]);
        assert_eq!((v.len(), v.iter().map(|x| x.len()).sum::<usize>()), (p[1], p[2]), "n = {}", p[0]);
        cate += 1;
    }
    assert_eq!(cate, 5001);
}
