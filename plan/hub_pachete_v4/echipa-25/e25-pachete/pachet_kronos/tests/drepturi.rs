//! Proba lui `pachet_kronos::drepturi` (runda a șaisprezecea, `../TEXTE-VECHI.md` §5): citirea tabelelor SQL publice,
//! anii din categorii și regula celor 70 de ani, pe cazuri scrise de noi.

use pachet_kronos::drepturi::{self, Fapte, Val, Verdict};

#[test]
fn randurile_sql() {
    let sql = b"-- comentariu\nCREATE TABLE `x` (...);\nINSERT INTO `linktarget` VALUES (1,14,'Decese_\xc3\xaen_1889'),(2,0,'Alt_\\'titlu\\''),\n(3,14,'Lucr\xc4\x83ri_din_anii_1880');\nINSERT INTO `linktarget` VALUES (4,14,NULL);\n";
    let mut v = Vec::new();
    let n = drepturi::randuri_sql(sql, "linktarget", |r| v.push(r.to_vec())).unwrap();
    assert_eq!(n, 4);
    assert_eq!(v[1], vec![Val::Nr(2), Val::Nr(0), Val::Text(b"Alt_'titlu'".to_vec())]);
    assert_eq!(v[3][2], Val::Nul);
    let cl = b"INSERT INTO `categorylinks` VALUES\n(10,'X\\0\\\\y','2026-01-25 01:30:08','','page',1,1),\n(10,'','2026-01-25','','page',1,3),\n(11,'','t','','page',1,2);\n";
    let m = drepturi::categorii_din_sql(cl, sql).unwrap();
    assert_eq!(m.get(&10).unwrap(), &vec![String::from("Decese în 1889"), String::from("Lucrări din anii 1880")]);
    assert!(m.get(&11).is_none(), "ținta 2 nu e o categorie");
    assert!(drepturi::randuri_sql(b"INSERT INTO `t` VALUES (1,'neterminat", "t", |_| {}).is_err());
}

#[test]
fn anii_din_categorii() {
    let c = |x: &str| vec![String::from(x)];
    assert_eq!(drepturi::an_deces(&c("Decese în 1889")), Some((1889, 1889)));
    assert_eq!(drepturi::an_deces(&c("Decese în anii 1880")), Some((1880, 1889)));
    assert_eq!(drepturi::an_deces(&c("Decese în secolul al 19-lea")), Some((1801, 1900)));
    assert_eq!(drepturi::an_deces(&c("Decese în secolul al XVIII-lea")), Some((1701, 1800)));
    assert_eq!(drepturi::an_deces(&c("Nașteri în 1850")), None);
    assert_eq!(drepturi::an_deces(&[String::from("Decese în 1940"), String::from("Decese în anii 1940")]), Some((1940, 1949)));
    assert_eq!(drepturi::an_publicare(&c("Lucrări din 1865"), ""), Some((1865, 1865)));
    assert_eq!(drepturi::an_publicare(&[], "1865–1870"), Some((1865, 1870)));
    assert_eq!(drepturi::an_publicare(&[], "circa 18"), None);
}

#[test]
fn regula_celor_70_de_ani() {
    let an = 2026;
    let autor = |d: Option<(u32, u32)>| Fapte { autori: vec![String::from("A")], autori_deces: vec![d], ..Default::default() };
    assert_eq!(drepturi::judeca(&autor(Some((1889, 1889))), an).0, Verdict::Intra);
    assert_eq!(drepturi::judeca(&autor(Some((1955, 1955))), an).0, Verdict::Intra); // 1955 + 70 = 2025 < 2026
    assert_eq!(drepturi::judeca(&autor(Some((1956, 1956))), an).0, Verdict::NuIntra);
    assert_eq!(drepturi::judeca(&autor(Some((1950, 1959))), an), (Verdict::Neclar, "autor-fara-an-al-mortii"));
    assert_eq!(drepturi::judeca(&autor(None), an).0, Verdict::Neclar);
    // doi autori: contează cel mai târziu mort
    let doi = Fapte { autori: vec!["A".into(), "B".into()], autori_deces: vec![Some((1880, 1880)), Some((1970, 1970))], ..Default::default() };
    assert_eq!(drepturi::judeca(&doi, an).0, Verdict::NuIntra);
    // traducerea
    let mut t = autor(Some((1850, 1850)));
    t.traducere = true;
    assert_eq!(drepturi::judeca(&t, an), (Verdict::NuIntra, "traducere-fara-traducator"));
    t.traducator = "T".into();
    assert_eq!(drepturi::judeca(&t, an), (Verdict::Neclar, "traducator-fara-an-al-mortii"));
    t.traducator_deces = Some((1990, 1990));
    assert_eq!(drepturi::judeca(&t, an).0, Verdict::NuIntra);
    t.traducator_deces = Some((1920, 1920));
    assert_eq!(drepturi::judeca(&t, an).0, Verdict::Intra);
    let mut s = autor(Some((1850, 1850)));
    s.autor_strain = true;
    assert_eq!(drepturi::judeca(&s, an), (Verdict::Neclar, "autor-strain-fara-traducator"));
    // fără nume
    let anonim = |p: Option<(u32, u32)>| Fapte { anonim: true, publicare: p, ..Default::default() };
    assert_eq!(drepturi::judeca(&anonim(Some((1900, 1900))), an).0, Verdict::Intra);
    assert_eq!(drepturi::judeca(&anonim(Some((1960, 1960))), an).0, Verdict::NuIntra);
    assert_eq!(drepturi::judeca(&anonim(None), an).0, Verdict::Neclar);
    // Biblia și autorul sub drepturi, înaintea oricărei alte reguli
    let mut b = autor(Some((1800, 1800)));
    b.biblia = true;
    assert_eq!(drepturi::judeca(&b, an), (Verdict::NuIntra, "biblia-1982"));
    let mut c = autor(Some((1800, 1800)));
    c.autor_sub_drepturi = true;
    assert_eq!(drepturi::judeca(&c, an).0, Verdict::NuIntra);
}
