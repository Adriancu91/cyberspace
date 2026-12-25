//! Proba de aur a motorului de expresii regulate (runda a cincea): pentru fiecare tipar din lanțul conversației Kronos
//! (inventarul lui `proba/inventar_re.py`, 176 de tipare diferite), rezultatele lui `rex` plus 40 de tipare de stres
//! scrise de noi (`tipare_stres.jsonl`), pe cele 835 de texte din `tests/aur/rex/texte.json` (`finditer` cu toate grupurile, `match`, `fullmatch`, `sub`, `split`) dau aceeași sumă
//! SHA-256 ca modulul `re` din Python 3.12.3 (`proba/valori_rex.py`, forma rândurilor e descrisă acolo).

use std::fs;
use std::path::{Path, PathBuf};

use pachet_kronos::json::{self, Json};
use pachet_kronos::rex::{Potrivire, Regex};
use pachet_kronos::sha256::Sha256;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/rex")
}

fn text(j: &Json) -> &str {
    match j {
        Json::Text(s) => s,
        _ => panic!("nu e text"),
    }
}

fn int(j: &Json) -> i64 {
    match j {
        Json::Int(n) => *n,
        _ => panic!("nu e număr"),
    }
}

fn spans(m: Option<&Potrivire>) -> String {
    match m {
        None => "N".into(),
        Some(m) => m
            .grupuri
            .iter()
            .map(|g| match g {
                Some((a, b)) => format!("{},{}", a, b),
                None => "-1,-1".into(),
            })
            .collect::<Vec<_>>()
            .join(" "),
    }
}

fn rand(r: &Regex, i: usize, t: &[char]) -> String {
    let toate = r.finditer(t);
    let mut sub = r.sub(r"[\g<0>]", t).unwrap();
    if r.grupuri > 0 {
        sub.push('\x1d');
        sub.push_str(&r.sub(r"<\1>", t).unwrap());
    }
    let split: Vec<String> = r.split(t).into_iter().map(|x| x.unwrap_or_else(|| "\x1e".into())).collect();
    format!(
        "{}|{}|m:{}|f:{}|s:{}|p:{}\n",
        i,
        toate.iter().map(|m| spans(Some(m))).collect::<Vec<_>>().join(";"),
        spans(r.r#match(t).as_ref()),
        spans(r.fullmatch(t).as_ref()),
        sub,
        split.join("\x1f")
    )
}

fn texte() -> Vec<Vec<char>> {
    let j = json::citeste(&fs::read_to_string(aur().join("texte.json")).unwrap()).unwrap();
    match j {
        Json::Lista(v) => v.iter().map(|x| text(x).chars().collect()).collect(),
        _ => panic!(),
    }
}

#[test]
fn rex_identic_cu_re_din_python() {
    let texte = texte();
    assert_eq!(texte.len(), 835);
    let mut diferite = Vec::new();
    let mut n = 0;
    let toate = fs::read_to_string(aur().join("tipare.jsonl")).unwrap() + &fs::read_to_string(aur().join("tipare_stres.jsonl")).unwrap();
    for l in toate.lines() {
        let j = json::citeste(l).unwrap();
        let tipar = text(j.cheie("tipar").unwrap());
        let st = int(j.cheie("steaguri").unwrap()) as u32;
        n += 1;
        let r = match Regex::nou(tipar, st & !32) {
            Ok(r) => r,
            Err(e) => {
                diferite.push(format!("{} refuzat: {:?}", text(j.cheie("loc").unwrap()), e));
                continue;
            }
        };
        assert_eq!(r.grupuri as i64, int(j.cheie("grupuri").unwrap()), "{}", tipar);
        let mut h = Sha256::new();
        for (i, t) in texte.iter().enumerate() {
            h.actualizeaza(rand(&r, i, t).as_bytes());
        }
        let s: String = h.termina().iter().map(|x| format!("{:02x}", x)).collect();
        if s != text(j.cheie("sha256").unwrap()) {
            diferite.push(format!("{} diferit: {:?}", text(j.cheie("loc").unwrap()), tipar));
        }
    }
    assert_eq!(n, 176 + 40);
    assert!(diferite.is_empty(), "{} din {} diferite:\n{}", diferite.len(), n, diferite.join("\n"));
}

#[test]
fn rex_cazuri_mici() {
    let c = |s: &str| s.chars().collect::<Vec<_>>();
    let r = Regex::nou(r"a*", 0).unwrap();
    // potrivirile goale ca în Python 3.7+: re.sub('a*', '-', 'baac') == '-b--c-'
    assert_eq!(r.sub("-", &c("baac")).unwrap(), "-b--c-");
    let r = Regex::nou(r"(?P<x>\w+) (?P<y>\w+)", 0).unwrap();
    assert_eq!(r.sub(r"\g<y> \g<x>", &c("ana are")).unwrap(), "are ana");
    let r = Regex::nou(r"(?<=[.!?])\s+(?=[A-ZĂÂÎȘȚ„])", 0).unwrap();
    let parti: Vec<_> = r.split(&c("Unu. Doi! trei. „Patru")).into_iter().map(|x| x.unwrap()).collect();
    assert_eq!(parti, ["Unu.", "Doi! trei.", "„Patru"]);
    assert!(Regex::nou(r"(a)\1", 0).is_err());
    assert!(Regex::nou(r"(?<=a+)b", 0).is_err());
    assert!(Regex::nou(r"x(?i)", 0).is_err());
}
