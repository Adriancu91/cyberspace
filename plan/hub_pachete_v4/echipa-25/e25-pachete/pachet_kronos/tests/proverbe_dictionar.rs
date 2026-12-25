//! Proba cititoarelor de proverbe și de dicționar (runda a cincisprezecea, `../PROVERBE-DICTIONAR.md`): cazuri scrise de
//! mână și programele pe două arhive mici scrise de noi, cu așteptările scrise înaintea rulării.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::{dictionar, proverbe};

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/proverbe_dictionar")
}

#[test]
fn explicatia() {
    let d = |t: &str| proverbe::desparte_explicatia(t);
    assert_eq!(d("A da ortul popii. (A muri)"), ("A da ortul popii.".into(), "A muri".into()));
    assert_eq!(d("Vinul dezleagă limbile. (Romanii spuneau: In vino veritas.)"),
        ("Vinul dezleagă limbile.".into(), "Romanii spuneau: In vino veritas.".into()));
    assert_eq!(d("A aduce tot pui (sau ouă) de pupăză. \"(a-i merge totul rău)\""),
        ("A aduce tot pui (sau ouă) de pupăză.".into(), "a-i merge totul rău".into()));
    assert_eq!(d("A da-o în bară (a intra într-o încurcătură)"), ("A da-o în bară".into(), "a intra într-o încurcătură".into()));
    assert_eq!(d("Fără paranteză."), ("Fără paranteză.".into(), "".into()));
    assert_eq!(d("(numai paranteză)"), ("(numai paranteză)".into(), "".into()));
}

#[test]
fn de_forma() {
    for x in ["forma de plural nearticulat pentru drog.", "(înv.) forma de persoana I", "formă alternativă pentru x",
              "Pluralul lui x", "persoana a II-a singular"] {
        assert!(dictionar::e_de_forma(x), "{}", x);
    }
    for x in ["persoană care face ceva.", "acțiunea de a monta și rezultatul ei.", "(fig.) formidabil, uriaș.",
              "formație muzicală mică."] {
        assert!(!dictionar::e_de_forma(x), "{}", x);
    }
}

fn ruleaza(bin: &str, arh: &str, fis: &str, asteptat: &str, manifest: &[&str]) {
    let tmp = std::env::temp_dir().join(format!("{}_proba_{}", bin, std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let exe = if bin == "proverbe" { env!("CARGO_BIN_EXE_proverbe") } else { env!("CARGO_BIN_EXE_dictionar") };
    let st = Command::new(exe).arg("--arhiva").arg(aur().join(arh)).arg("--iesire").arg(&tmp).output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    assert_eq!(fs::read_to_string(tmp.join(fis)).unwrap(), fs::read_to_string(aur().join(asteptat)).unwrap());
    let m = fs::read_to_string(tmp.join("manifest.json")).unwrap();
    for x in manifest {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    let st = Command::new(exe).arg("--arhiva").arg(aur().join(arh)).arg("--iesire").arg(&tmp).output().unwrap();
    assert!(!st.status.success(), "a doua oară în același dosar trebuie refuzat");
    let _ = fs::remove_dir_all(&tmp);
}

#[test]
fn programul_proverbe() {
    ruleaza("proverbe", "proverbe.xml.bz2", "proverbe.jsonl", "proverbe_asteptat.jsonl",
        &["\"pagini\": 1,", "\"proverbe\": 5,", "\"cu_explicatie\": 2,", "\"cu_traducere\": 1,"]);
}

#[test]
fn programul_dictionar() {
    ruleaza("dictionar", "dictionar.xml.bz2", "dictionar.jsonl", "dictionar_asteptat.jsonl",
        &["\"cu_sectiune_romana\": 3,", "\"luate\": 2,", "\"doar_definitii_de_forma\": 1,", "\"sensuri\": 3,",
          "\"exemple\": 3,", "\"definitii_de_forma_scoase\": 2,", "\"luate_cu_referinta_dex\": 1,"]);
}

/// Runda 18: `proverbe --plin` — șabloanele de valori desfăcute, cele necunoscute din mijlocul rândului lăsate ca `[…]`;
/// fără `--plin`, aceleași proverbe ca înainte (pagină inventată de noi).
#[test]
fn proverbe_plin() {
    let w = "== Despre muncă ==\n* Cine are {{formatnum:1234}} oi n-are somn. (despre grijă)\n\
             * Omul harnic {{necunoscut|x}} nu duce lipsă.\n** Traducere: The hard-working man never lacks.\n\
             * Ziua bună se cunoaște de dimineață.{{notă|ceva}}\n";
    let v = proverbe::din_pagina(w);
    let p = proverbe::din_pagina_plin(w);
    assert_eq!(v.len(), 3);
    assert_eq!(p.len(), 3);
    assert_eq!(p[0].text, "Cine are 1234 oi n-are somn.");
    assert_eq!(p[0].explicatie, "despre grijă");
    assert_eq!(p[1].text, "Omul harnic […] nu duce lipsă.");
    assert_eq!(p[1].traducere, "The hard-working man never lacks.");
    assert_eq!(proverbe::goluri(&p[1]), 1);
    assert_eq!(p[2].text, v[2].text);
    assert_eq!(proverbe::goluri(&p[0]) + proverbe::goluri(&p[2]), 0);
    for (a, b) in v.iter().zip(&p) {
        assert_eq!(a.sectiune, b.sectiune);
    }
}

#[test]
fn programul_proverbe_plin() {
    let tmp = std::env::temp_dir().join(format!("proverbe_plin_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    let st = Command::new(env!("CARGO_BIN_EXE_proverbe")).arg("--arhiva").arg(aur().join("proverbe.xml.bz2"))
        .arg("--iesire").arg(&tmp).arg("--plin").output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    let j = fs::read_to_string(tmp.join("proverbe.jsonl")).unwrap();
    assert_eq!(j.lines().count(), 5);
    assert!(j.lines().all(|r| r.contains(", \"goluri\": ")));
    let m = fs::read_to_string(tmp.join("manifest.json")).unwrap();
    for x in ["\"proverbe\": 5,", "\"goluri\": ", "\"proverbe_cu_goluri\": ", "pachet_kronos::plin v4"] {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    let _ = fs::remove_dir_all(&tmp);
}
