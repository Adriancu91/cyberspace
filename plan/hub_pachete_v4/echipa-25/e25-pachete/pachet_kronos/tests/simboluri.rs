//! Proba de aur a verigii 7 (runda a patra): simbolurile amestecului din crate (`simboluri::simboluri`, pe bucăți
//! tăiate ca `bucati_intre_texte`) și numele fișierului din cache (`simboluri::nume_cache`, SHA-1 al nostru) sunt cele
//! date de unealta lui Kronos (`unelte/pregateste_amestec_ws.py`, `module/model_continuu.py`), pe cazurile din
//! `tests/aur/simboluri.txt` (`tests/aur/valori_simboluri.py`). Tokenizerul: cel W2, din `mic_f32.kgr` (hub).

use std::collections::BTreeMap;
use std::fs;
use std::path::Path;

use pachet_kronos::sha1::Sha1;
use pachet_kronos::sha256::Sha256;
use pachet_kronos::tokenizer::{text_kgr1, Tokenizer};
use pachet_kronos::{amestec, numere, simboluri};

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");
const AUR: &str = include_str!("aur/simboluri.txt");

fn sha(b: &[u8]) -> String {
    let mut h = Sha256::new();
    h.actualizeaza(b);
    h.termina().iter().map(|x| format!("{:02x}", x)).collect()
}

/// Amestecul „complet” din veriga 5, refăcut de crate (dovedit identic în `tests/amestec.rs`).
fn amestecul_complet() -> Vec<u8> {
    let dosar = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/amestec/complet");
    let mut fisiere: BTreeMap<String, Vec<u8>> = BTreeMap::new();
    for (_, _, sursa, _) in amestec::AMESTEC.iter() {
        if let Ok(b) = fs::read(dosar.join(sursa.replace('/', "_"))) {
            fisiere.insert(amestec::cale_sursa(sursa), b);
        }
    }
    fisiere.insert(amestec::cale_sursa("numere"), numere::text_numere(1_000_000, 0).into_bytes());
    amestec::scrie_amestecul(&|c: &str| fisiere.get(c).cloned()).unwrap().antrenare
}

/// `b.replace(vechi, nou, cate)` pe octeți.
fn inlocuieste(b: &[u8], vechi: u8, nou: &[u8], mut cate: usize) -> Vec<u8> {
    let mut o = Vec::new();
    for &x in b {
        if x == vechi && cate > 0 {
            o.extend_from_slice(nou);
            cate -= 1;
        } else {
            o.push(x);
        }
    }
    o
}

#[test]
fn simbolurile_si_numele_identice_cu_python() {
    let tok = Tokenizer::din_kgr1(KGR).unwrap();
    let octeti_tok = text_kgr1(KGR, "tokenizer.bpe").unwrap().into_bytes();
    let mix = amestecul_complet();
    let antet: Vec<&str> = AUR.lines().next().unwrap().split_whitespace().collect();
    assert_eq!((mix.len().to_string(), sha(&mix)), (antet[2].to_string(), antet[3].to_string()));
    let multi = format!("{}coada fara despartitor ăă",
                        "ăîș 日本 😀 cuvânt <|endoftext|>\nalt text 123 <|endoftext|>".repeat(40)).into_bytes();
    let mut r_singur = inlocuieste(&mix[..5000], b'\n', b"\r", 7);
    r_singur.extend_from_slice(&mix[5000..10000]);
    let cazuri: BTreeMap<&str, Vec<u8>> = BTreeMap::from([
        ("complet_linux", mix.clone()),
        ("complet_windows", inlocuieste(&mix, b'\n', b"\r\n", usize::MAX)),
        ("r_singur", r_singur),
        ("multiocteti", multi),
    ]);
    let mut cate = 0;
    for l in AUR.lines().skip(1).filter(|l| !l.starts_with("sha1 ")) {
        let p: Vec<&str> = l.split_whitespace().collect();
        let text = simboluri::read_text(&cazuri[p[0]]).unwrap();
        if p[1] == "intreg" {
            assert_eq!(sha(&simboluri::ca_int16(&tok.codifica(&text)).unwrap()), p[2], "{} întreg", p[0]);
            assert_eq!(simboluri::nume_cache(&text, &octeti_tok), p[3], "{}: numele din cache", p[0]);
        } else {
            let marime: usize = p[1].parse().unwrap();
            let bucati = simboluri::bucati_intre_texte(&text, marime);
            let lungimi: Vec<String> = bucati.iter().map(|b| b.chars().count().to_string()).collect();
            assert_eq!(bucati.len().to_string(), p[2], "{} {}: câte bucăți", p[0], marime);
            assert_eq!(sha(lungimi.join(",").as_bytes()), p[4], "{} {}: lungimile", p[0], marime);
            let s = simboluri::simboluri(&tok, &text, marime);
            assert_eq!(sha(&simboluri::ca_int16(&s).unwrap()), p[3], "{} {}: simbolurile", p[0], marime);
            assert_eq!(p[5], "egal");
        }
        cate += 1;
    }
    assert_eq!(cate, 20);
}

#[test]
fn sha1_pe_vectorii_clasici() {
    let mut cate = 0;
    for l in AUR.lines().filter(|l| l.starts_with("sha1 ")) {
        let p: Vec<&str> = l.split(' ').collect(); // șirul gol lasă câmpul din mijloc gol
        let v: Vec<u8> = if let Some(r) = p[1].strip_prefix("mare") {
            let (n, b) = r.split_once('_').unwrap();
            let n: usize = n.parse().unwrap();
            if b == "97" { vec![b'a'; n] } else { (0..n).map(|i| (i % 256) as u8).collect() }
        } else {
            (0..p[1].len()).step_by(2).map(|i| u8::from_str_radix(&p[1][i..i + 2], 16).unwrap()).collect()
        };
        let mut h = Sha1::new();
        for bucata in v.chunks(77) {
            h.actualizeaza(bucata);
        }
        let s: String = h.termina().iter().map(|x| format!("{:02x}", x)).collect();
        assert_eq!(s, p[2]);
        cate += 1;
    }
    assert_eq!(cate, 5);
}
