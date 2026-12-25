//! Proba de aur a verigii 9 (runda a patra): harta surselor W2 din crate (`harta::construieste`) e, octet cu octet,
//! JSON-ul scris de unealta lui Kronos `unelte/harta_surse_w2.py` (`construieste`, Python 3.12.3 + numpy 2.5.2), pe cele
//! 5 cazuri din `tests/aur/harta/` (`tests/aur/proba_aur_7.py`): Linux, Windows (`\r\n`), un `\r` singur (harta pică),
//! o sursă care începe cu spații (granița cade în mijlocul unui simbol: harta pică), o sursă rescrisă după amestec (harta pică). Tot W2-ul în miniatură e refăcut
//! aici doar cu crate-ul: amestecul (veriga 5), simbolurile (veriga 7), bucățile de 4.000 de simboluri. Plus `sum()`.

use std::collections::BTreeMap;
use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::harta::{self, Intrare};
use pachet_kronos::sha256::Sha256;
use pachet_kronos::tokenizer::Tokenizer;
use pachet_kronos::{amestec, json, numere, simboluri};

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/harta")
}

fn sha(b: &[u8]) -> String {
    let mut h = Sha256::new();
    h.actualizeaza(b);
    h.termina().iter().map(|x| format!("{:02x}", x)).collect()
}

fn inlocuieste(b: &[u8], vechi: &[u8], nou: &[u8], mut cate: usize) -> Vec<u8> {
    let mut o = Vec::new();
    let mut i = 0;
    while i < b.len() {
        if cate > 0 && b[i..].starts_with(vechi) {
            o.extend_from_slice(nou);
            i += vechi.len();
            cate -= 1;
        } else {
            o.push(b[i]);
            i += 1;
        }
    }
    o
}

/// Sursele unui caz: baza din `surse/`, schimbată ca în `proba_aur_7.py` (`surse(caz)`).
fn surse(caz: &str) -> BTreeMap<String, Vec<u8>> {
    let mut d = BTreeMap::new();
    for (_, _, s, _) in amestec::AMESTEC.iter() {
        if *s != "numere" {
            d.insert(s.to_string(), fs::read(aur().join("surse").join(s.replace('/', "_"))).unwrap());
        }
    }
    match caz {
        "windows" => {
            for s in ["date/tinystories_tot/antrenare.txt", "wikisource_ro"] {
                let b = inlocuieste(&d[s], b"\n", b"\r\n", usize::MAX);
                d.insert(s.to_string(), b);
            }
        }
        "cr_singur" => {
            let b = inlocuieste(&d["fabule_ro"], b" ", b"\r", 1);
            d.insert("fabule_ro".to_string(), b);
        }
        "granita_rupta" => {
            let mut b = b"    def f():\n        return 1\n".to_vec();
            b.extend_from_slice(&d["cod_instruct"]);
            d.insert("cod_instruct".to_string(), b);
        }
        _ => {}
    }
    d
}

#[test]
fn harta_identica_cu_python() {
    let tok = Tokenizer::din_kgr1(KGR).unwrap();
    let numere_inceput = numere::text_numere(1_000_000, 0).into_bytes();
    let cazuri = fs::read_to_string(aur().join("cazuri.txt")).unwrap();
    let mut cate = 0;
    for l in cazuri.lines() {
        let p: Vec<&str> = l.split_whitespace().collect();
        let (caz, marime, suma, n_sim, toate_ok) = (p[0], p[1], p[2], p[3], p[4] == "True");
        let s = surse(caz);
        let mut fisiere: BTreeMap<String, Vec<u8>> =
            s.iter().map(|(k, v)| (amestec::cale_sursa(k), v.clone())).collect();
        fisiere.insert(amestec::cale_sursa("numere"), numere_inceput.clone());
        let a = amestec::scrie_amestecul(&|c: &str| fisiere.get(c).cloned()).unwrap();
        assert_eq!((a.antrenare.len().to_string(), sha(&a.antrenare)), (marime.to_string(), suma.to_string()), "{}", caz);
        assert_eq!(a.info_json, fs::read_to_string(aur().join(caz).join("info.json")).unwrap(), "{}: info.json", caz);
        // simbolurile (veriga 7) și bucățile de 4.000
        let text = simboluri::read_text(&a.antrenare).unwrap();
        let sim = simboluri::simboluri(&tok, &text, simboluri::MARIME_BUCATA);
        assert_eq!(sim.len().to_string(), n_sim, "{}", caz);
        let octeti = simboluri::ca_int16(&sim).unwrap();
        let index = fs::read_to_string(aur().join(caz).join("index.json")).unwrap();
        let ix = json::citeste(&index).unwrap();
        assert_eq!(ix.cheie("sha256_tot").unwrap().ca_text().unwrap(), sha(&octeti), "{}: simbolurile", caz);
        let bucati: Vec<&[u8]> = octeti.chunks(8000).collect();
        // „sursa_schimbata”: harta vede fișierul wikipedia rescris după amestec
        let mut pentru_harta = fisiere.clone();
        if caz == "sursa_schimbata" {
            let c = amestec::cale_sursa("wikipedia_ro");
            let b = inlocuieste(&pentru_harta[&c], b"wikipe", b"WIKIPE", 1);
            pentru_harta.insert(c, b);
        }
        let x = Intrare {
            info_json: &a.info_json,
            amestec: &a.antrenare,
            index_json: &index,
            bucati,
            tok: &tok,
            sursa: &|c: &str| pentru_harta.get(c).cloned(),
        };
        let (h, ok) = harta::construieste(&x).unwrap();
        assert_eq!(harta::scrie(&h), fs::read_to_string(aur().join(caz).join("harta.json")).unwrap(), "{}: harta", caz);
        assert_eq!(ok, toate_ok, "{}", caz);
        cate += 1;
    }
    assert_eq!(cate, 5);
}

#[test]
fn suma_ca_python() {
    let t = fs::read_to_string(aur().join("sume_python.txt")).unwrap();
    let mut cate = 0;
    for l in t.lines() {
        let (v, r) = l.split_once(" = ").unwrap();
        let v: Vec<f64> = v.split(' ').map(|x| x.parse().unwrap()).collect();
        let s = harta::suma_python(&v);
        assert_eq!(pachet_kronos::pyjson::repr_f64(s), r, "{:?}", v);
        cate += 1;
    }
    assert_eq!(cate, 2000);
}
