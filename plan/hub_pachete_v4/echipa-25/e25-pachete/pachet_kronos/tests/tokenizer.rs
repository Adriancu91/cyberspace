//! Tokenizerul crate-ului față de cel Python al lui Kronos (`module/tokenizer_bpe.py`, Python 3.12, `../proba/valori_tokenizer.py`)
//! și față de exemplele din hub `integrare/kronos/format_greutati.md` și `vectori/vectori.json`.

use pachet_kronos::json::{self, Json};
use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::tokenizer::{self, Tokenizer};

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");
const VECTORI: &str = include_str!("../../../../integrare/kronos/vectori/vectori.json");
const AUR: &str = include_str!("aur/tokenizer.jsonl");
const CLASE: &str = include_str!("aur/tokenizer_clase.txt");

fn tok() -> Tokenizer {
    Tokenizer::din_kgr1(KGR).unwrap()
}

#[test]
fn tokenizerul_w2_din_kgr1() {
    let t = tok();
    assert_eq!(t.marime(), 16_384);
    assert_eq!(t.imbinari().len(), 16_127);
    assert_eq!(t.octeti(16_383), Some(&b"<|endoftext|>"[..]));
}

#[test]
fn exemplele_din_format_greutati() {
    let t = tok();
    assert_eq!(t.codifica("Ana are mere."), [65, 1988, 1585, 2717, 46]);
    assert_eq!(t.codifica("Capitala României este"), [7132, 1373, 2710, 5734, 1744]);
    assert_eq!(t.codifica("def suma(a, b):"), [2082, 15746, 40, 97, 44, 1376, 1754]);
    assert_eq!(t.codifica("<|endoftext|>Ana"), [16_383, 65, 1988]);
    assert_eq!(t.codifica("991 07"), [1347, 32, 263]);
    let b = |s: &str| tokenizer::bucati(s).into_iter().map(|(a, z)| s[a..z].to_string()).collect::<Vec<_>>();
    assert_eq!(b("x  = 1234;\n\n  y"), ["x", " ", " =", " ", "123", "4", ";", "\n\n ", " y"]);
    assert_eq!(b("l'are don't"), ["l", "'", "are", " don", "'t"]);
    assert_eq!(b("a\u{301}"), ["a", "\u{301}"]);
    assert_eq!(t.decodeaza(&[195, 65, 226, 130]).unwrap(), "\u{fffd}A\u{fffd}"); // C3 41 E2 82 → „�A�”
}

#[test]
fn vectorii_kgr1() {
    let v = json::citeste(VECTORI).unwrap();
    let Some(Json::Lista(texte)) = v.cheie("texte") else { panic!("texte") };
    let t = tok();
    let mut n = 0;
    for (i, x) in texte.iter().enumerate() {
        let text = match x {
            Json::Text(s) => s.clone(),
            _ => match x.cheie("text") { Some(Json::Text(s)) => s.clone(), _ => panic!("textul {}", i) },
        };
        // simbolurile sunt în f32[i].simboluri
        let Some(Json::Lista(f32)) = v.cheie("f32") else { panic!("f32") };
        let Some(Json::Lista(s)) = f32[i].cheie("simboluri") else { panic!("simboluri") };
        let vrut: Vec<u32> = s.iter().map(|x| match x { Json::Int(k) => *k as u32, _ => panic!() }).collect();
        assert_eq!(t.codifica(&text), vrut, "{}", text);
        n += 1;
    }
    assert_eq!(n, 3);
}

#[test]
fn identic_cu_tokenizerul_python() {
    let t = tok();
    let mut n = 0;
    for (i, l) in AUR.lines().enumerate() {
        let v = json::citeste(l).unwrap();
        let Some(Json::Text(text)) = v.cheie("text") else { panic!("rândul {}", i + 1) };
        let Some(Json::Lista(s)) = v.cheie("simboluri") else { panic!() };
        let vrut: Vec<u32> = s.iter().map(|x| match x { Json::Int(k) => *k as u32, _ => panic!() }).collect();
        let al_meu = t.codifica(text);
        assert_eq!(al_meu, vrut, "rândul {}: {:?}", i + 1, text);
        assert_eq!(t.decodeaza(&al_meu).unwrap(), *text);
        n += 1;
    }
    assert!(n > 1500, "{}", n);
}

#[test]
fn clasele_unicode_ca_python_3_12() {
    let mut b = Vec::with_capacity(0x110000);
    for c in 0..0x110000u32 {
        b.push(match char::from_u32(c) {
            None => 0,
            Some(x) => tokenizer::e_alnum(x) as u8 | (tokenizer::e_cifra(x) as u8) << 1 | (tokenizer::e_spatiu(x) as u8) << 2,
        });
    }
    let vrut = CLASE.split_whitespace().last().unwrap();
    assert!(CLASE.starts_with("python 3.12") && CLASE.contains("unicode 15.0.0"));
    assert_eq!(sha256_hex(&b), vrut);
    assert_eq!(pachet_kronos::unicode_clase::VERSIUNE_UNICODE, "15.0.0");
}

#[test]
fn refuza_alt_tokenizer() {
    assert!(Tokenizer::din_json(r#"{"versiune": 1, "imbinari": [], "speciale": []}"#).is_err());
    assert!(Tokenizer::din_json(r#"{"versiune": 2, "reguli": "ws", "imbinari": [[48, 48]], "speciale": []}"#).is_err());
    assert!(tokenizer::text_kgr1(b"KGR2", "x").is_err());
}
