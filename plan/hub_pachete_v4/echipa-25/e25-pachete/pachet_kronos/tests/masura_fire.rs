//! Runda a douăsprezecea (3): `masura_fire` pe 4 fire scrise de noi (`tests/aur/masura_fire/fire.jsonl`), cu numerele
//! socotite de mână: răspunsurile altora au 23, 2, 3 și 25 de cuvinte; întrebările 6, 3, 16, 4.

use std::process::Command;

use pachet_kronos::json::{self, Json};

fn ruleaza(extra: &[&str]) -> Json {
    let f = concat!(env!("CARGO_MANIFEST_DIR"), "/tests/aur/masura_fire/fire.jsonl");
    let o = Command::new(env!("CARGO_BIN_EXE_masura_fire")).arg(f).args(extra).output().unwrap();
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    json::citeste(&String::from_utf8(o.stdout).unwrap()).unwrap()
}

fn n(j: &Json, g: &str, k: &str) -> i64 {
    j.cheie(g).unwrap().cheie(k).unwrap().ca_i64().unwrap()
}

#[test]
fn numerele_socotite_de_mana() {
    let j = ruleaza(&[]);
    for (g, fire, bune, rasp, lungi, cuv) in [("toate", 4, 2, 4, 2, 75), ("pana_in_2022", 2, 1, 1, 1, 31),
        ("fara_an", 1, 1, 2, 1, 44), ("oracol", 2, 1, 2, 1, 31), ("cafenea", 2, 1, 2, 1, 44)] {
        assert_eq!((n(&j, g, "fire"), n(&j, g, "fire_cu_raspuns_lung"), n(&j, g, "raspunsuri"), n(&j, g, "raspunsuri_lungi"),
                    n(&j, g, "cuvinte_in_firele_cu_raspuns_lung")), (fire, bune, rasp, lungi, cuv), "{}", g);
    }
    assert_eq!(n(&j, "toate", "raspunsuri_de_la_intrebator"), 1);
    assert_eq!(j.cheie("toate").unwrap().cheie("cuvinte_raspuns").unwrap().cheie("mediana").unwrap().ca_i64(), Some(23));
    // pragul mai mare: nimic nu trece de 25 de cuvinte
    let j = ruleaza(&["--prag-cuvinte", "25"]);
    assert_eq!(n(&j, "toate", "fire_cu_raspuns_lung"), 0);
    // cu tokenizerul W2: simbolurile firelor bune
    let kgr = concat!(env!("CARGO_MANIFEST_DIR"), "/../../../integrare/kronos/vectori/mic_f32.kgr");
    let j = ruleaza(&["--tokenizer", kgr]);
    assert!(n(&j, "toate", "simboluri_in_firele_cu_raspuns_lung") > 75);
    assert_eq!(n(&j, "toate", "simboluri_in_firele_cu_raspuns_lung"),
               n(&j, "pana_in_2022", "simboluri_in_firele_cu_raspuns_lung") + n(&j, "fara_an", "simboluri_in_firele_cu_raspuns_lung"));
}
