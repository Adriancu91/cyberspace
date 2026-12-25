//! Curățarea textului brut (runda a treia, pasul 10) față de unealta Kronos `unelte/curata_date_ws.py`, rulată
//! neschimbată de `../proba/proba_aur_3.py` (Python 3.12.3 + pyarrow 25.0.1), și BLAKE2b / operațiile de text față de
//! vectorii publici și de Python (`../proba/valori_curatare.py`).

use pachet_kronos::blake2b::{blake2b_8, Blake2b};
use pachet_kronos::curatare::{self, curata, din_coloane, Curatare};
use pachet_kronos::json::{self, Json};
use pachet_kronos::sha256::{sha256_hex, Sha256};
use pachet_kronos::text_py::{cuvinte, e_litera, e_spatiu, mici, nfc, strip};

fn hex(b: &[u8]) -> String {
    b.iter().map(|x| format!("{:02x}", x)).collect()
}

fn blake(n: usize, date: &[u8]) -> String {
    let mut b = Blake2b::new(n);
    b.actualizeaza(date);
    let mut o = vec![0u8; n];
    b.termina(&mut o);
    hex(&o)
}

#[test]
fn blake2b_vectorii_publici_si_python() {
    let kat = include_str!("aur/blake2b_kat.txt");
    let mut n = 0;
    for rand in kat.lines().filter(|r| !r.starts_with('#')) {
        let p: Vec<&str> = rand.split(' ').collect();
        let intrare: Vec<u8> = match p[0].strip_prefix("mod251_") {
            Some(m) => (0..m.parse::<usize>().unwrap()).map(|i| (i % 251) as u8).collect(),
            None => (0..p[0].parse::<usize>().unwrap()).map(|i| i as u8).collect(),
        };
        assert_eq!(blake(64, &intrare), p[1], "BLAKE2b-512, {}", p[0]);
        assert_eq!(hex(&blake2b_8(&intrare)), p[2], "BLAKE2b-8, {}", p[0]);
        // pe bucăți (granițele de 128 de octeți)
        let mut b = Blake2b::new(8);
        for bucata in intrare.chunks(37) {
            b.actualizeaza(bucata);
        }
        let mut o = [0u8; 8];
        b.termina(&mut o);
        assert_eq!(hex(&o), p[2]);
        n += 1;
    }
    assert_eq!(n, 258);
}

fn suma_pe_caractere(f: impl Fn(char) -> String) -> String {
    let mut h = Sha256::new();
    for c in (0u32..0x110000).filter_map(char::from_u32) {
        h.actualizeaza(f(c).as_bytes());
        h.actualizeaza(&[0]);
    }
    hex(&h.termina())
}

#[test]
fn text_ca_python() {
    let aur = include_str!("aur/text_py.txt");
    let mut linii = aur.lines();
    let mut sume = std::collections::HashMap::new();
    for _ in 0..4 {
        let l = linii.next().unwrap();
        let (k, v) = l.split_once(' ').unwrap();
        sume.insert(k, v);
    }
    assert_eq!(suma_pe_caractere(|c| nfc(&c.to_string())), sume["nfc"], "NFC pe fiecare caracter");
    assert_eq!(suma_pe_caractere(|c| mici(&c.to_string())), sume["lower"], "lower() pe fiecare caracter");
    assert_eq!(suma_pe_caractere(|c| String::from(if e_litera(c) { "1" } else { "0" })), sume["isalpha"]);
    assert_eq!(suma_pe_caractere(|c| String::from(if e_spatiu(c) { "1" } else { "0" })), sume["isspace"]);
    let mut n = 0;
    for l in linii {
        let v = match json::citeste(l).unwrap() {
            Json::Lista(v) => v,
            _ => panic!(),
        };
        let t: Vec<&str> = v.iter().map(|x| match x {
            Json::Text(s) => s.as_str(),
            _ => panic!(),
        }).collect();
        assert_eq!(nfc(t[0]), t[1], "NFC {:?}", t[0]);
        assert_eq!(mici(t[0]), t[2], "lower {:?}", t[0]);
        assert_eq!(cuvinte(t[0]).collect::<Vec<_>>().join(" "), t[3], "split {:?}", t[0]);
        assert_eq!(strip(t[0]), t[4], "strip {:?}", t[0]);
        n += 1;
    }
    assert_eq!(n, 1500);
}

fn randuri_intrare(jsonl: &str) -> Vec<Option<String>> {
    jsonl
        .lines()
        .map(|l| {
            let v = match json::citeste(l).unwrap() {
                Json::Lista(v) => v,
                _ => panic!(),
            };
            // ca `texte_parquet`: un rând cu o valoare care nu e text se sare
            let mut valori = Vec::new();
            for x in &v {
                match x {
                    Json::Text(s) => valori.push(s.as_str()),
                    _ => return None,
                }
            }
            Some(din_coloane(&valori))
        })
        .collect()
}

fn proba(sursa: &str, jsonl: &str, antrenare: &[u8], validare: &[u8], info: &str) {
    let s = curatare::sursa(sursa).unwrap();
    let texte: Vec<String> = randuri_intrare(jsonl).into_iter().flatten().collect();
    let refs: Vec<&str> = texte.iter().map(|x| x.as_str()).collect();
    let (a, v, n) = curata(s, &refs);
    assert_eq!(sha256_hex(&a), sha256_hex(antrenare), "{}: antrenare.txt", sursa);
    assert_eq!(sha256_hex(&v), sha256_hex(validare), "{}: validare.txt", sursa);
    // info.json: totul, cu ora `curatat` luată din fișierul unealtei
    let ora = match json::citeste(info).unwrap().cheie("curatat") {
        Some(Json::Text(t)) => t.clone(),
        _ => panic!(),
    };
    let mut c = Curatare::noua(s);
    for t in &refs {
        c.adauga(t);
    }
    assert_eq!(c.n, n);
    assert_eq!(c.info_json(&ora, &sha256_hex(&a), &sha256_hex(&v)), info, "{}: info.json", sursa);
}

#[test]
fn proba_de_aur_wikipedia() {
    proba(
        "wikipedia_ro",
        include_str!("aur/curatare/wikipedia_ro/intrare.jsonl"),
        include_bytes!("aur/curatare/wikipedia_ro/antrenare.txt"),
        include_bytes!("aur/curatare/wikipedia_ro/validare.txt"),
        include_str!("aur/curatare/wikipedia_ro/info.json"),
    );
}

#[test]
fn proba_de_aur_cod_instruct() {
    proba(
        "cod_instruct",
        include_str!("aur/curatare/cod_instruct/intrare.jsonl"),
        include_bytes!("aur/curatare/cod_instruct/antrenare.txt"),
        include_bytes!("aur/curatare/cod_instruct/validare.txt"),
        include_str!("aur/curatare/cod_instruct/info.json"),
    );
}

#[test]
fn limita_opreste_curatarea() {
    // fineweb2_ro are limita_gb = 3.0: aici o sursă cu limita mică, ca să se vadă oprirea după textul care o atinge
    let mut s = curatare::sursa("fineweb2_ro").unwrap().clone();
    s.limita_gb = Some(1e-6); // 1.000 de octeți
    let text = "a".repeat(400);
    let texte: Vec<String> = (0..10).map(|i| format!("{} {}", text, i)).collect();
    let refs: Vec<&str> = texte.iter().map(|x| x.as_str()).collect();
    let (a, v, n) = curata(&s, &refs);
    // fiecare text are 400 + 2 + 15 = 417 octeți; al treilea trece de 1.000 și oprește citirea
    assert_eq!(n.citite, 3);
    assert_eq!(a.len() + v.len(), 3 * 417);
}
