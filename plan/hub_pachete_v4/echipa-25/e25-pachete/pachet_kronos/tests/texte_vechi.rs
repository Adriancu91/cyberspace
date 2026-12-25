//! Proba cititorului de texte vechi (runda a cincisprezecea, `../TEXTE-VECHI.md`): funcțiile pe cazuri scrise de mână și
//! programul pe o arhivă mică scrisă de noi (`tests/aur/texte_vechi/mica.xml.bz2`), cu așteptările scrise înaintea rulării.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::texte_vechi::{self, Pages};

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/texte_vechi")
}

#[test]
fn eticheta_pages() {
    let p = Pages::citeste(r#" index="Carte X.djvu" from=3 to=5 include="9, 11-12" exclude=4 tosection=s1 "#).unwrap();
    assert_eq!(p.index, "Carte X.djvu");
    assert_eq!(p.pagini, [3, 5, 9, 11, 12]);
    assert_eq!(p.pana_la_sectiune.as_deref(), Some("s1"));
    assert_eq!(Pages::citeste(" index='a.pdf' from=2 ").unwrap().pagini, [2]);
    assert!(Pages::citeste(" from=1 to=2 ").is_none());
    assert!(Pages::citeste(" index=a.pdf from=9 to=2 ").is_none());
}

#[test]
fn lipirea_paginilor() {
    let b = |v: &[&str]| v.iter().map(|x| x.to_string()).collect::<Vec<_>>();
    assert_eq!(texte_vechi::lipeste(&b(&["un cuvânt do-", "vedit aici"])), ("un cuvânt dovedit aici".into(), 1));
    assert_eq!(texte_vechi::lipeste(&b(&["Nord-", "Vest"])).0, "Nord- Vest"); // literă mare: nu se lipește
    assert_eq!(texte_vechi::lipeste(&b(&["sfârșit de frază.  ", "Alt rând"])).0, "sfârșit de frază. Alt rând");
    assert_eq!(texte_vechi::lipeste(&b(&["paragraf\n\n", "nou"])).0, "paragraf\n\nnou");
    assert_eq!(texte_vechi::lipeste(&b(&["a", "\nb"])).0, "a\nb");
}

#[test]
fn sectiuni_si_semne() {
    let t = "x<section begin=\"a\"/>unu<section end=\"a\"/>y<section begin=b />doi<section end=b />z";
    assert_eq!(texte_vechi::sectiune(t, "a"), "unu");
    assert_eq!(texte_vechi::sectiune(t, "b"), "doi");
    assert_eq!(texte_vechi::fara_semne_de_scanare("să¬vârșit, som\u{AD}nul, 3 ¬ 4"), ("săvârșit, somnul, 3 ¬ 4".into(), 2));
    assert_eq!(texte_vechi::fara_categorii("a [[Categorie:X|y]] b [[:Categorie:Z]] [[Om|om]]"), "a  b [[:Categorie:Z]] [[Om|om]]");
    assert!(texte_vechi::ortografie_veche("maĭ"));
    assert!(!texte_vechi::ortografie_veche("mai"));
    assert!(texte_vechi::parte_legaturi("{{titlu|a=b}}\n* [[A]]\n* [[B lung]]") > 0.9);
    assert!(texte_vechi::parte_legaturi("Un text lung fără legături, cu o singură [[legătură]].") < 0.3);
}

#[test]
fn programul_pe_arhiva_mica() {
    let tmp = std::env::temp_dir().join(format!("texte_vechi_proba_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let st = Command::new(env!("CARGO_BIN_EXE_texte_vechi")).arg("--arhiva").arg(aur().join("mica.xml.bz2"))
        .arg("--iesire").arg(&tmp).output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    assert_eq!(fs::read_to_string(tmp.join("texte.jsonl")).unwrap(),
        fs::read_to_string(aur().join("texte_asteptat.jsonl")).unwrap());
    let m = fs::read_to_string(tmp.join("manifest.json")).unwrap();
    for x in ["\"principale\": 11,", "\"principale_redirectionari\": 1,", "\"luate\": 4,", "\"luate_din_pagini_scanate\": 2,",
              "\"luate_cuvinte_lipite_intre_pagini\": 1,", "\"luate_semne_de_scanare_scoase\": 2,", "\"autori_cu_copyvio\": 1,",
              "\"pagini_scanate_lipsa\": 1,", "\"pagini_scanate_necorectate_cerute\": 1,"] {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    for (motiv, n) in [("autor sau traducător încă sub drepturi", 2), ("cuprins", 1), ("dezambiguizare", 1),
                       ("pagini scanate lipsă", 1), ("pagini scanate necorectate", 1), ("prea scurt", 1)] {
        let p = m.find(motiv).unwrap_or_else(|| panic!("{}", motiv));
        let bucata: String = m[p..].chars().take(160).collect();
        assert!(bucata.contains(&format!("\"texte\": {},", n)), "{}: {}", motiv, bucata);
    }
    // a doua oară: refuz
    let st = Command::new(env!("CARGO_BIN_EXE_texte_vechi")).arg("--arhiva").arg(aur().join("mica.xml.bz2"))
        .arg("--iesire").arg(&tmp).output().unwrap();
    assert!(!st.status.success());
    let _ = fs::remove_dir_all(&tmp);
}
