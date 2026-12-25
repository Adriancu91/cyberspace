//! Runda a treisprezecea: tipul „personaj” al lui `extrage` față de unealta Kronos neschimbată
//! (`proba/valori_personaj.py` → `tests/aur/personaj/cazuri.jsonl`: articole Wikipedia RO, CC BY-SA 4.0 + GFDL).

use pachet_kronos::fapte::Fapte;
use pachet_kronos::json::{self, Json};

#[test]
fn personaj_ca_unealta_kronos() {
    let p = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/personaj/cazuri.jsonl");
    let f = Fapte::nou();
    let (mut cu, mut n) = (0, 0);
    for r in std::fs::read_to_string(p).unwrap().lines() {
        let c = json::citeste(r).unwrap();
        let t = |k: &str| c.cheie(k).unwrap().ca_text().unwrap().to_string();
        let (x, verb, text) = (t("x"), t("verb"), t("text"));
        let asteptat = c.cheie("r").unwrap();
        let am = f.extrage_json("personaj", &text, &x, "om", &verb).unwrap_or(Json::Nul);
        assert_eq!(&am, asteptat, "{}", x);
        assert_eq!(f.extrage_json("personaj", &text, &x, "ce", &verb), None, "{}", x);
        if *asteptat != Json::Nul {
            cu += 1;
        }
        n += 1;
    }
    assert_eq!((cu, n), (30, 180));
}
