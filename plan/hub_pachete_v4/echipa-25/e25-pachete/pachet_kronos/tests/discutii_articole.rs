//! Proba lui `discutii --spatiu 1` (runda a șaisprezecea): discuțiile articolelor, cu regulile din
//! `biblioteca/retete/discutii-articole/RETETA.md` §3. Arhiva `tests/aur/discutii_articole/mica.xml.bz2` e făcută de
//! `../proba/fa_discutii_articole.py` din pagini INVENTATE (câte un fir pe fiecare regulă); arhiva adevărată se poate lua
//! abia în 1–6 ianuarie 2027, deci aici nu e nimic măsurat pe discuții adevărate.

use std::fs;
use std::path::PathBuf;
use std::process::Command;

use pachet_kronos::discutii::{self, Optiuni};
use pachet_kronos::json::{self, Json};

fn aur() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/aur/discutii_articole")
}

#[test]
fn datele_personale() {
    for (t, a) in [
        ("scrie-mi la ana.test@exemplu.ro", Some("email")),
        ("sunați la 0722 123 456", Some("telefon")),
        ("+40 722 123 456", Some("telefon")),
        ("ISBN 978-973-50-1234-5", Some("telefon")), // prinde și lucruri nevinovate: așa cere rețeta
        ("pe str. Florilor nr. 5", Some("adresa")),
        ("Bulevardul Unirii, la nr.12", Some("adresa")),
        ("în anul 1903, la pagina 12", None),
        ("ora 17:09, 3 martie 2019", None),
        ("@Ana Test, ai dreptate", None),
        ("strada are 2 km", None),
    ] {
        assert_eq!(discutii::date_personale(t), a, "{}", t);
    }
}

#[test]
fn regulile_pe_pagina_inventata() {
    let x = String::from_utf8(pachet_kronos::bz2::dezarhiveaza(&fs::read(aur().join("mica.xml.bz2")).unwrap()).unwrap()).unwrap();
    let a = x.find("<title>Discuție:Râul Inventat</title>").unwrap();
    let t0 = x[a..].find("xml:space=\"preserve\">").unwrap() + a + 21;
    let t1 = x[t0..].find("</text>").unwrap() + t0;
    let w = x[t0..t1].replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", "\"").replace("&amp;", "&");
    let (f, n) = discutii::fire_cu(&w, &Optiuni { anonim: true, articole: true, ..Default::default() });
    let ce: Vec<(usize, &str)> = f.iter().map(|x| (x.nr, x.titlu.as_str())).collect();
    assert_eq!(ce, vec![(1, "Lungimea râului"), (5, "Arhivare")]);
    assert_eq!(f[0].an, Some(2019));
    assert_eq!(f[0].intrebare, "Cât de lung e de fapt râul? În articol scrie altceva decât în cartea mea.");
    assert_eq!(f[0].raspunsuri[1].text, "Mulțumesc! Atunci schimb cifra.");
    assert!(f[0].raspunsuri[1].de_la_intrebator);
    assert_eq!(f[1].raspunsuri.len(), 1, "răspunsul robotului a ieșit");
    assert_eq!(
        (n.fire_email, n.fire_telefon, n.fire_adresa, n.replici_robot, n.replici_sablon, n.replici_scurte,
         n.fire_un_vorbitor, n.fire_fara_raspuns_lung),
        (1, 1, 1, 1, 1, 1, 2, 1)
    );
}

#[test]
fn programul_cap_coada() {
    let tmp = std::env::temp_dir().join(format!("disc_art_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let fara_vii = Command::new(env!("CARGO_BIN_EXE_discutii")).args(["--spatiu", "1", "--arhiva"])
        .arg(aur().join("mica.xml.bz2")).arg("--iesire").arg(tmp.join("x")).output().unwrap();
    assert!(!fara_vii.status.success(), "fără lista oamenilor în viață trebuie să refuze");
    let st = Command::new(env!("CARGO_BIN_EXE_discutii")).args(["--spatiu", "1", "--arhiva"])
        .arg(aur().join("mica.xml.bz2")).arg("--vii").arg(aur().join("rafturi.tsv"))
        .arg("--iesire").arg(tmp.join("d")).output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    let fire: Vec<Json> = fs::read_to_string(tmp.join("d/fire.jsonl")).unwrap().lines().map(|l| json::citeste(l).unwrap()).collect();
    let id: Vec<&str> = fire.iter().map(|f| f.cheie("id").unwrap().ca_text().unwrap()).collect();
    assert_eq!(id, vec!["101#1", "101#5"]);
    assert!(!tmp.join("d/perechi.jsonl").exists());
    let n = json::citeste(&fs::read_to_string(tmp.join("d/numaratori.json")).unwrap()).unwrap();
    let art = n.cheie("articole").unwrap();
    let k = |o: &Json, c: &str| match o.cheie(c) { Some(Json::Int(x)) => *x, x => panic!("{}: {:?}", c, x) };
    assert_eq!(k(&n, "pagini_luate"), 1);
    assert_eq!(k(art, "pagini_aruncate_oameni_in_viata"), 1);
    assert_eq!(k(n.cheie("total").unwrap(), "fire"), 2);
    assert_eq!(k(n.cheie("anonim").unwrap(), "ramase_cu_semnul_NUME"), 0);
    let tot = fs::read_to_string(tmp.join("d/fire.jsonl")).unwrap();
    for x in ["Ana", "Bogdan", "Corina", "ArhivaBot", "[utilizator]", "@"] {
        assert!(!tot.contains(x), "{} a rămas", x);
    }
    // cu --vii-categorii, din categorii.jsonl: aceeași pagină afară
    fs::write(tmp.join("categorii.jsonl"), "{\"id\": \"2\", \"title\": \"Ion Viu\", \"categorii\": [\"Oameni în viață\"], \"din_formate\": []}\n").unwrap();
    let st = Command::new(env!("CARGO_BIN_EXE_anonimizeaza")).args(["--spatiu", "1", "--arhiva"])
        .arg(aur().join("mica.xml.bz2")).arg("--vii-categorii").arg(tmp.join("categorii.jsonl"))
        .arg("--iesire").arg(tmp.join("e")).output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    assert_eq!(fs::read_to_string(tmp.join("e/fire.jsonl")).unwrap(), tot);
    let _ = fs::remove_dir_all(&tmp);
}
