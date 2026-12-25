//! Linia de sosire a pașilor 6–8: **un text mic → pachet întreg, doar cu crate-ul**, comparat octet cu octet cu ce au
//! scris uneltele lui Kronos neschimbate (`../proba/proba_aur_2.py`, Python 3.12.3 + PyTorch 2.14.1+cpu), în
//! `tests/aur/pachet_intreg/`:
//! text → tokenizer → `bucata_NNNNN.bin` + `index.json` (pasul 6) → `ferestre.bin`, `FORMAT.md`, `reteta.json`,
//! `SHA256SUMS` (pasul 8, `pachet_os.py`) → șirul unic W2 + conversație și pachetul S219 (pasul 7,
//! `pachet_os_amestec.py`).
//!
//! Singurele valori luate din ieșirile Python sunt cele care țin de ceas și de mașină, nu de date (`FORMAT.md` §11):
//! `scris_la`, `secunde`, `ram_varf_mb`, mărimea fișierului `.pt` (`sursa.octeti`) și felul legării (`hard link`).
//! Tot restul (simbolurile, bucățile, sumele, ferestrele, rețetele) e socotit aici, din text.

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::bucati::{self, Metadate, Tip};
use pachet_kronos::json::{self, Json};
use pachet_kronos::reteta::{self, SumeDate};
use pachet_kronos::s219;
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::tokenizer::{text_kgr1, Tokenizer};
use pachet_kronos::Randuri;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/pachet_intreg")
}

fn citeste_json(p: &Path) -> Json {
    json::citeste(&fs::read_to_string(p).unwrap()).unwrap()
}

/// Bucățile unui dosar din aur: (nume, octeți), fără `index.json`, în ordinea numelor.
fn dosar(p: &Path) -> Vec<(String, Vec<u8>)> {
    let mut v: Vec<(String, Vec<u8>)> = fs::read_dir(p).unwrap().map(|e| {
        let e = e.unwrap();
        (e.file_name().into_string().unwrap(), fs::read(e.path()).unwrap())
    }).collect();
    v.sort();
    v
}

struct Sir {
    bucati: Vec<(String, Vec<u8>)>,
    index: Vec<u8>,
}

impl Sir {
    /// Toate fișierele dosarului (bucățile și `index.json`): nume, SHA-256, octeți.
    fn sume(&self) -> Vec<(String, String, u64)> {
        let mut v: Vec<(String, String, u64)> =
            self.bucati.iter().map(|(n, b)| (n.clone(), sha256_hex(b), b.len() as u64)).collect();
        v.push((String::from("index.json"), sha256_hex(&self.index), self.index.len() as u64));
        v
    }
}

fn tokenizer() -> (Tokenizer, String) {
    let kgr = fs::read(Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../integrare/kronos/vectori/mic_f32.kgr")).unwrap();
    let text = text_kgr1(&kgr, "tokenizer.bpe").unwrap();
    (Tokenizer::din_json(&text).unwrap(), sha256_hex(text.as_bytes()))
}

/// Pasul 6: un text → șirul pe bucăți, cu metadatele de ceas / mașină luate din `index.json` al unealtei.
fn sir_din_text(tok: &Tokenizer, tok_sha: &str, nume: &str, dosar_aur: &str, tip: Tip, marime: u64, cu_tok: bool) -> Sir {
    let text = fs::read_to_string(aur().join(format!("intrari/text_{}.txt", nume))).unwrap();
    let simboluri = tok.codifica(&text);
    let py = citeste_json(&aur().join(format!("bucati/{}/index.json", dosar_aur)));
    let m = Metadate {
        sursa_fisier: format!("lucru/cache/simboluri_{}.pt", nume),
        sursa_octeti: py.cheie("sursa").unwrap().cheie("octeti").unwrap().ca_i64().unwrap() as u64,
        tokenizer: if cu_tok { Some((String::from("date/ws/bpe_16384.json"), String::from(tok_sha))) } else { None },
        scris_la: String::from(py.cheie("scris_la").unwrap().ca_text().unwrap()),
        secunde: py.cheie("secunde").unwrap().ca_f64().unwrap(),
        ram_varf_mb: py.cheie("ram_varf_mb").unwrap().ca_i64(),
        doar_primele: None,
    };
    let (b, index) = bucati::scrie_sir(&simboluri, tip, marime, &m, Randuri::Linux).unwrap();
    Sir { bucati: b, index }
}

fn la_fel(nume: &str, al_meu: &[u8], dosar: &Path) {
    let py = fs::read(dosar.join(nume)).unwrap();
    assert!(al_meu == py.as_slice(), "{}/{}: crate-ul a scris altceva ({} octeți față de {})\n{}", dosar.display(), nume,
            al_meu.len(), py.len(), String::from_utf8_lossy(al_meu));
}

fn siruri() -> (Sir, Sir, Sir, String) {
    let (tok, tok_sha) = tokenizer();
    let rez = citeste_json(&aur().join("REZUMAT.json"));
    assert_eq!(rez.cheie("tokenizer_sha256").unwrap().ca_text().unwrap(), tok_sha);
    let w2 = sir_din_text(&tok, &tok_sha, "w2", "w2_amestec_be12", Tip::Int16, 400, true);
    let conv = sir_din_text(&tok, &tok_sha, "conv", "conv_be12", Tip::Int16, 250, true);
    let i32_ = sir_din_text(&tok, &tok_sha, "i32", "proba_i32", Tip::Int32, 64, false);
    (w2, conv, i32_, tok_sha)
}

#[test]
fn pasul_6_bucatile_si_indexul_identice() {
    let (w2, conv, i32_, _) = siruri();
    for (s, d, n) in [(&w2, "w2_amestec_be12", 7), (&conv, "conv_be12", 5), (&i32_, "proba_i32", 8)] {
        let dir = aur().join("bucati").join(d);
        assert_eq!(s.bucati.len(), n);
        let py = dosar(&dir);
        assert_eq!(py.len(), n + 1);
        for (nume, b) in &s.bucati {
            la_fel(nume, b, &dir);
        }
        la_fel("index.json", &s.index, &dir);
        // Citirea și verificarea (ca `date_bucati.py verifica`), și un octet stricat se vede.
        let ix = bucati::citeste_index(&s.index).unwrap();
        let mut bs: Vec<&[u8]> = s.bucati.iter().map(|(_, b)| b.as_slice()).collect();
        bucati::verifica(&ix, &bs).unwrap();
        let mut stricat = s.bucati[0].1.clone();
        stricat[0] ^= 1;
        bs[0] = &stricat;
        assert!(bucati::verifica(&ix, &bs).is_err());
    }
}

fn pachete_os(w2: &Sir, tok_sha: &str) -> Vec<(&'static str, Vec<(String, Vec<u8>)>)> {
    let harta_b = fs::read(aur().join("intrari/harta.json")).unwrap();
    let harta = json::citeste(std::str::from_utf8(&harta_b).unwrap()).unwrap();
    let rez = |n: &str| citeste_json(&aur().join(format!("intrari/rezultat_{}.json", n)));
    let (p1, p1c, p2, p3) = (rez("P1_uniform"), rez("P1_uniform_conf"), rez("P2_amestec"), rez("P3_natural"));
    let date = SumeDate { bucati: w2.sume(), harta_sha256: sha256_hex(&harta_b), tokenizer_sha256: String::from(tok_sha) };
    let cazuri = [
        ("uniform", reteta::Intrare { din_rulare: "lucru/laborator/P1_uniform", rezultat: &p1, samanta: None,
            referinte: vec![("lucru/laborator/P1_uniform", &p1), ("lucru/laborator/P1_uniform_conf", &p1c)], pasi: None,
            harta: &harta, date: Some(date.clone()) }),
        ("amestec", reteta::Intrare { din_rulare: "lucru/laborator/P2_amestec", rezultat: &p2, samanta: Some(4242),
            referinte: vec![("lucru/laborator/P2_amestec", &p2)], pasi: Some(30), harta: &harta, date: None }),
        ("natural", reteta::Intrare { din_rulare: "lucru/laborator/P3_natural", rezultat: &p3, samanta: None,
            referinte: vec![("lucru/laborator/P3_natural/", &p3), ("lucru/laborator/P1_uniform", &p1)], pasi: None,
            harta: &harta, date: Some(date) }),
    ];
    cazuri.iter().map(|(n, i)| (*n, reteta::pachet_os(i, Randuri::Linux).unwrap())).collect()
}

#[test]
fn pasul_8_pachetul_pachet_os_identic() {
    let (w2, _, _, tok_sha) = siruri();
    for (nume, fis) in pachete_os(&w2, &tok_sha) {
        let dir = aur().join("pachete").join(nume);
        assert_eq!(dosar(&dir).len(), fis.len(), "{}", nume);
        for (n, b) in &fis {
            la_fel(n, b, &dir);
        }
    }
}

#[test]
fn pasul_7_sirul_unic_si_pachetele_s219_identice() {
    let (w2, conv, _, tok_sha) = siruri();
    let py = citeste_json(&aur().join("bucati/w2conv/index.json"));
    let m = s219::MetaSir {
        legare: String::from(py.cheie("sursa").unwrap().cheie("legare").unwrap().ca_text().unwrap()),
        scris_la: String::from(py.cheie("scris_la").unwrap().ca_text().unwrap()),
        secunde: py.cheie("secunde").unwrap().ca_f64().unwrap(),
    };
    let surse = [
        s219::Sursa { cale: "lucru/bucati/w2_amestec_be12", index: &w2.index, bucati: w2.bucati.iter().map(|(_, b)| b.as_slice()).collect() },
        s219::Sursa { cale: "lucru/bucati/conv_be12", index: &conv.index, bucati: conv.bucati.iter().map(|(_, b)| b.as_slice()).collect() },
    ];
    let (leg, index) = s219::leaga_sir(&surse, &m, Randuri::Linux).unwrap();
    let dir = aur().join("bucati/w2conv");
    la_fel("index.json", &index, &dir);
    assert_eq!(leg.len(), 12);
    let mut sir = Sir { bucati: Vec::new(), index: index.clone() };
    for l in &leg {
        let b = &surse[l.sursa].bucati[l.bucata];
        la_fel(&l.fisier, b, &dir);
        sir.bucati.push((l.fisier.clone(), b.to_vec()));
    }
    assert_eq!(dosar(&dir).len(), 13);

    let vechi = pachete_os(&w2, &tok_sha);
    let din = |n: &str| vechi.iter().find(|(x, _)| *x == n).unwrap().1.clone();
    let fisier = |v: &[(String, Vec<u8>)], n: &str| v.iter().find(|(x, _)| x == n).unwrap().1.clone();
    for (nume, vechiul, procent, samanta, sume) in
        [("s219_10", "amestec", 10.0, 2219, true), ("s219_50", "uniform", 50.0, 5, false), ("s219_12_5", "natural", 12.5, -77, true)]
    {
        let v = din(vechiul);
        let (fb, rj) = (fisier(&v, "ferestre.bin"), fisier(&v, "reteta.json"));
        let din_pachet = format!("lucru/pachet_os/{}", vechiul);
        let i = s219::Intrare { din_pachet: &din_pachet, sir: "lucru/bucati/w2conv", ferestre_vechi: &fb,
                                reteta_veche: &rj, index_sir: &index, procent, samanta,
                                date: if sume { Some(sir.sume()) } else { None } };
        let fis = s219::pachet(&i, Randuri::Linux).unwrap();
        let dir = aur().join("pachete").join(nume);
        assert_eq!(dosar(&dir).len(), fis.len(), "{}", nume);
        for (n, b) in &fis {
            la_fel(n, b, &dir);
        }
    }
}

#[test]
fn randurile_windows_doar_adauga_cr() {
    // Pachetele reale sunt făcute pe Windows (`Path.write_text` → `\r\n`): aceleași fișiere text, cu `\r` în plus.
    let (w2, _, _, tok_sha) = siruri();
    let harta = citeste_json(&aur().join("intrari/harta.json"));
    let p2 = citeste_json(&aur().join("intrari/rezultat_P2_amestec.json"));
    let i = reteta::Intrare { din_rulare: "lucru/laborator/P2_amestec", rezultat: &p2, samanta: Some(4242),
                              referinte: vec![("lucru/laborator/P2_amestec", &p2)], pasi: Some(30), harta: &harta, date: None };
    let lin = reteta::pachet_os(&i, Randuri::Linux).unwrap();
    let win = reteta::pachet_os(&i, Randuri::Windows).unwrap();
    for ((n, a), (_, b)) in lin.iter().zip(&win) {
        if n == "ferestre.bin" {
            assert_eq!(a, b);
        } else if n != "SHA256SUMS" && n != "reteta.json" {
            let fara: Vec<u8> = b.iter().copied().filter(|c| *c != b'\r').collect();
            assert_eq!(&fara, a, "{}", n);
        }
    }
    let _ = (w2, tok_sha);
}

#[test]
fn refuzuri_ca_unealta() {
    let harta = citeste_json(&aur().join("intrari/harta.json"));
    let p2 = citeste_json(&aur().join("intrari/rezultat_P2_amestec.json"));
    let schimba = |k: &str, v: Json| {
        let mut r = p2.clone();
        let mut a = r.cheie("argumente").unwrap().clone();
        a.pune(k, v);
        r.pune("argumente", a);
        r
    };
    let incearca = |r: &Json| reteta::pachet_os(&reteta::Intrare { din_rulare: "x", rezultat: r, samanta: None,
        referinte: vec![("x", r)], pasi: None, harta: &harta, date: None }, Randuri::Linux);
    assert!(incearca(&schimba("amestec_2", Json::text("en=1"))).unwrap_err().contains("amestec-2"));
    assert!(incearca(&schimba("ferestre_trepte", Json::text("8:0.5"))).unwrap_err().contains("L3"));
    assert!(incearca(&schimba("k", Json::Int(1))).unwrap_err().contains("rețeta 1"));
    assert!(incearca(&schimba("amestec", Json::text("en=0.5"))).unwrap_err().contains("suma"));
    let mut fara = p2.clone();
    if let Some(Json::Obiect(kv)) = fara.cheie("argumente").cloned().as_mut() {
        kv.retain(|(k, _)| k != "qk_norm");
        fara.pune("argumente", Json::Obiect(kv.clone()));
    }
    assert!(incearca(&fara).unwrap_err().contains("qk_norm"));
    let mut rea = harta.clone();
    rea.pune("verificari", Json::obiect(vec![("toate_ok", Json::Bool(false))]));
    assert!(reteta::pachet_os(&reteta::Intrare { din_rulare: "x", rezultat: &p2, samanta: None, referinte: vec![("x", &p2)],
        pasi: None, harta: &rea, date: None }, Randuri::Linux).unwrap_err().contains("verificările"));
}
