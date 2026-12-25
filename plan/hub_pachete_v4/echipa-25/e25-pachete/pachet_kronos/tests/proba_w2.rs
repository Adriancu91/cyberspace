//! Proba lui `proba_w2` (runda 18, partea a doua, `../RAMASE.md` §7): tăierea în felii, tragerea (aceleași numere ca
//! `random.Random(s).sample(range(n), k)` din Python 3.12, scoase în sesiune cu `python3 -c`) și programul, pe fișierul
//! parquet de probă scris de noi (`tests/aur/parquet/snappy_dict.parquet`, `proba/valori_parquet.py`).

use std::path::Path;
use std::process::Command;

use pachet_kronos::proba_felii;

#[test]
fn taierea() {
    assert_eq!(proba_felii::taie(&[], 10), vec![]);
    assert_eq!(proba_felii::taie(&[3, 3, 3, 3, 3], 6), vec![(0, 2), (2, 4), (4, 5)]);
    assert_eq!(proba_felii::taie(&[50, 1, 1], 10), vec![(0, 1), (1, 3)]);
    // un text mai lung decât ținta e o felie întreagă, nerupt
    assert_eq!(proba_felii::taie(&[1, 100_000, 1], 40_000), vec![(0, 2), (2, 3)]);
}

#[test]
fn tragerea_ca_python() {
    let plus1 = |v: Vec<u64>| v.into_iter().map(|x| x + 1).collect::<Vec<_>>();
    assert_eq!(proba_felii::trage(3000, 40, 20261225).unwrap(), vec![1612, 367, 1059, 698, 1257, 692, 2615, 324, 1430,
        2398, 1043, 2575, 3, 1725, 1846, 1671, 371, 992, 2414, 2886, 804, 2491, 828, 1124, 1618, 2876, 1412, 1793, 792, 1862,
        50, 2422, 755, 1852, 993, 2362, 1173, 2849, 2018, 2228]);
    assert_eq!(proba_felii::trage(100, 40, 1).unwrap(), vec![17, 72, 97, 8, 32, 15, 63, 57, 60, 83, 48, 26, 12, 62, 3, 49,
        55, 77, 0, 92, 34, 29, 75, 13, 40, 85, 2, 74, 69, 1, 89, 27, 54, 98, 28, 56, 93, 35, 14, 22]);
    assert_eq!(proba_felii::trage(41, 40, 7).unwrap(), vec![20, 9, 25, 3, 4, 34, 6, 23, 37, 13, 1, 2, 31, 28, 29, 7, 26,
        17, 27, 30, 18, 32, 38, 21, 12, 33, 19, 0, 8, 24, 36, 35, 11, 15, 10, 16, 39, 40, 22, 5]);
    assert_eq!(proba_felii::trage(5, 5, 2230).unwrap(), vec![1, 2, 3, 0, 4]);
    assert_eq!(plus1(proba_felii::trage(15, 5, 7).unwrap()), vec![6, 3, 7, 11, 1]);
    assert!(proba_felii::trage(3, 4, 1).is_err());
}

fn ruleaza(extra: &[&str], nume: &str) -> (std::process::Output, std::path::PathBuf) {
    let pq = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet/snappy_dict.parquet");
    let ies = std::env::temp_dir().join(format!("proba_w2_{}_{}", nume, std::process::id()));
    let _ = std::fs::remove_dir_all(&ies);
    let mut c = Command::new(env!("CARGO_BIN_EXE_proba_w2"));
    c.arg("--parquet").arg(&pq).args(["--samanta", "7", "--felii", "5", "--cuvinte", "20", "--brut", "--iesire"]).arg(&ies);
    c.args(extra);
    (c.output().unwrap(), ies)
}

#[test]
fn programul() {
    let (o, ies) = ruleaza(&[], "tot");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    for x in ["\"randuri_parquet\": 300,", "\"texte_in_felii\": 300,", "\"felii\": 15,", "\"samanta\": \"7\",",
              "\"alese_texte\": ", "\"curatare\": \"fara (--brut)\","] {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    assert!(m.contains("\"ordinea_tragerii\": [\n  6,\n  3,\n  7,\n  11,\n  1\n ],"), "{}", m);
    let mut f: Vec<String> = std::fs::read_dir(&ies).unwrap().map(|e| e.unwrap().file_name().to_string_lossy().into_owned()).collect();
    f.sort();
    assert_eq!(f, vec!["felia-0001.jsonl", "felia-0003.jsonl", "felia-0006.jsonl", "felia-0007.jsonl", "felia-0011.jsonl",
        "felii.tsv", "manifest.json"]);
    // felia 1: primele 22 de rânduri (textul 0 e gol, deci 0 cuvinte), cu id-urile și titlurile din parquet
    let f1 = std::fs::read_to_string(ies.join("felia-0001.jsonl")).unwrap();
    assert_eq!(f1.lines().count(), 22);
    assert!(f1.starts_with("{\"id\": \"1000\", \"title\": \"Brașov\", \"text\": \"\"}\n{\"id\": \"1007\", \"title\": \"Iași (0)\", \"text\": \"ș\"}\n"));
    let t = std::fs::read_to_string(ies.join("felii.tsv")).unwrap();
    assert_eq!(t.lines().count(), 16);
    assert!(t.contains("\n1\t22\t20\t1000\t1147\n"));
    // a doua oară în același dosar: refuzat
    let mut c = Command::new(env!("CARGO_BIN_EXE_proba_w2"));
    let pq = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet/snappy_dict.parquet");
    let o = c.arg("--parquet").arg(&pq).args(["--samanta", "7", "--brut", "--iesire"]).arg(&ies).output().unwrap();
    assert_eq!(o.status.code(), Some(1));
    std::fs::remove_dir_all(&ies).unwrap();
}

#[test]
fn programul_fara_ids_si_curatarea() {
    let dir = std::env::temp_dir().join(format!("proba_w2_lista_{}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let fara = dir.join("afara.tsv");
    let s: String = (0..300).step_by(10).map(|i| format!("{}\tAFARA-automat\n", 1000 + 7 * i)).collect();
    std::fs::write(&fara, s).unwrap();
    let (o, ies) = ruleaza(&["--fara", fara.to_str().unwrap()], "fara");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    for x in ["\"scoase_fara\": 30,", "\"texte_in_felii\": 270,", "\"felii\": 13,"] {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    assert!(m.contains("\"ordinea_tragerii\": [\n  6,\n  3,\n  7,\n  1,\n  2\n ],"), "{}", m);
    std::fs::remove_dir_all(&ies).unwrap();
    // cu curățarea `wikipedia_ro`, textele de probă (sub 300 de litere) sunt toate prea scurte: nicio felie
    let pq = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet/snappy_dict.parquet");
    let ies2 = dir.join("cur");
    let o = Command::new(env!("CARGO_BIN_EXE_proba_w2")).arg("--parquet").arg(&pq).args(["--samanta", "1", "--iesire"])
        .arg(&ies2).output().unwrap();
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies2.join("manifest.json")).unwrap();
    for x in ["\"prea_scurte\": 300,", "\"antrenare\": 0,", "\"felii\": 0,"] {
        assert!(m.contains(x), "{} lipsește din\n{}", x, m);
    }
    std::fs::remove_dir_all(&dir).unwrap();
}

// --- nota centrului 25 dec 07:12: `--octeti-invatati N` trebuie să cadă exact pe tăietura amestecului -------------------

#[test]
fn taietura_pe_lungimi() {
    use pachet_kronos::proba_felii::Taietura;
    // trei texte de 10, 20, 30 de octeți, cu 2, 3, 4 rânduri; n = 30 (exact după al doilea, fără crlf)
    let mut t = Taietura::default();
    let intra: Vec<bool> = [(10, 2), (20, 3), (30, 4)].iter().map(|&(l, r)| t.adauga(30, l, r, false)).collect();
    assert_eq!(intra, vec![true, true, false]);
    assert!(t.exacta(30, false) && !t.exacta(30, true) && t.exact_lf && !t.exact_crlf);
    assert_eq!((t.texte, t.octeti, t.granita_urmatoare), (2, 30, Some(60)));
    assert!(t.la_fel_cu_doriti(30, 30) && t.la_fel_cu_doriti(30, 59) && !t.la_fel_cu_doriti(30, 60) && !t.la_fel_cu_doriti(30, 29));
    // aceleași texte cu crlf: sumele 12, 35, 69; n = 35 cade exact doar cu crlf
    let mut t = Taietura::default();
    for &(l, r) in &[(10, 2), (20, 3), (30, 4)] {
        t.adauga(35, l, r, true);
    }
    assert!(t.exacta(35, true) && !t.exact_lf && (t.texte, t.octeti) == (2, 35));
    // n în mijlocul unui text: nu e exact
    let mut t = Taietura::default();
    for &(l, r) in &[(10, 2), (20, 3)] {
        t.adauga(25, l, r, false);
    }
    assert!(!t.exacta(25, false) && (t.texte, t.octeti, t.granita_urmatoare) == (1, 10, Some(30)));
    // n după toate textele (sursa luată întreagă): nu e exact dacă nu e chiar suma, nicio graniță următoare
    let mut t = Taietura::default();
    t.adauga(100, 10, 2, false);
    assert!(!t.exacta(100, false) && t.granita_urmatoare.is_none() && !t.la_fel_cu_doriti(10, 100));
}

/// Antrenarea `wikipedia_ro` a parquet-ului de probă, făcută cu `curatare::curata` (dovedită la octet cu unealta lui
/// Kronos în runda a treia), și sfârșiturile textelor ei.
fn antrenarea_probei() -> (std::path::PathBuf, Vec<u8>, Vec<usize>) {
    use pachet_kronos::{curatare, parquet};
    let pq = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet/gzip_plain.parquet");
    let d = std::fs::read(&pq).unwrap();
    let tx: Vec<String> = parquet::coloana_text(&d, "text").unwrap().into_iter().map(|b| String::from_utf8(b).unwrap()).collect();
    let brute: Vec<String> = tx.iter().map(|t| curatare::din_coloane(&[t])).collect();
    let r: Vec<&str> = brute.iter().map(|s| s.as_str()).collect();
    let (a, _, n) = curatare::curata(curatare::sursa("wikipedia_ro").unwrap(), &r);
    assert_eq!(n.texte_antrenare, 166);
    let sep = b"\n<|endoftext|>\n";
    let granite: Vec<usize> = (sep.len()..=a.len()).filter(|&i| &a[i - sep.len()..i] == sep).collect();
    assert_eq!(granite.len(), 166);
    (pq, a, granite)
}

fn cu_n(pq: &Path, extra: &[&str], nume: &str) -> (std::process::Output, std::path::PathBuf) {
    let ies = std::env::temp_dir().join(format!("proba_w2_n_{}_{}", nume, std::process::id()));
    let _ = std::fs::remove_dir_all(&ies);
    std::fs::create_dir_all(&ies).unwrap();
    let o = Command::new(env!("CARGO_BIN_EXE_proba_w2")).arg("--parquet").arg(pq)
        .args(["--samanta", "3", "--felii", "2", "--cuvinte", "500"]).args(extra).arg("--iesire").arg(ies.join("p"))
        .output().unwrap();
    (o, ies)
}

#[test]
fn octeti_invatati_exact() {
    use pachet_kronos::{amestec, sha256::sha256_hex};
    let (pq, a, g) = antrenarea_probei();
    let n = g[99]; // după al 100-lea text
    let d = n + (g[100] - n) / 2; // „octeții doriți”: între N și sfârșitul textului 101
    assert_eq!(amestec::inceputul(&a, d).len(), n);
    let (o, ies) = cu_n(&pq, &["--octeti-invatati", &n.to_string(), "--octeti-doriti", &d.to_string(), "--scrie-invatat",
        ies_cale("bucata").to_str().unwrap()], "bun");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let bucata = std::fs::read(ies_cale("bucata")).unwrap();
    assert_eq!(bucata, &a[..n]);
    let m = std::fs::read_to_string(ies.join("p/manifest.json")).unwrap();
    for x in [format!("\"octeti_invatati\": {},", n), String::from("\"texte\": 100,"), format!("\"octeti\": {},", n),
              String::from("\"lf\": true,"), String::from("\"crlf\": false"), format!("\"sha256\": \"{}\"", sha256_hex(&a[..n])),
              format!("\"granita_urmatoare\": {},", g[100]), format!("\"octeti_doriti\": {},", d),
              String::from("\"texte_in_felii\": 100,")] {
        assert!(m.contains(&x), "{} lipsește din\n{}", x, m);
    }
    // a doua oară cu același fișier de bucată: refuzat, fără să atingă nimic
    let (o2, ies2) = cu_n(&pq, &["--octeti-invatati", &n.to_string(), "--scrie-invatat", ies_cale("bucata").to_str().unwrap()], "dublu");
    assert_eq!(o2.status.code(), Some(1));
    assert!(!ies2.join("p").exists());
    assert_eq!(std::fs::read(ies_cale("bucata")).unwrap(), bucata);
    std::fs::remove_file(ies_cale("bucata")).unwrap();
    for x in [ies, ies2] {
        std::fs::remove_dir_all(x).unwrap();
    }
}

fn ies_cale(nume: &str) -> std::path::PathBuf {
    std::env::temp_dir().join(format!("proba_w2_{}_{}.txt", nume, std::process::id()))
}

#[test]
fn octeti_invatati_crlf() {
    let (pq, a, g) = antrenarea_probei();
    // sfârșitul textului 50 numărat cu `\n` = 2 octeți
    let n = g[49] + a[..g[49]].iter().filter(|&&c| c == b'\n').count();
    let f = ies_cale("crlf");
    let _ = std::fs::remove_file(&f);
    let (o, ies) = cu_n(&pq, &["--octeti-invatati", &n.to_string(), "--crlf", "--scrie-invatat", f.to_str().unwrap()], "crlf");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let mut asteptat = Vec::new();
    for &c in &a[..g[49]] {
        if c == b'\n' {
            asteptat.push(b'\r');
        }
        asteptat.push(c);
    }
    assert_eq!(std::fs::read(&f).unwrap(), asteptat);
    let m = std::fs::read_to_string(ies.join("p/manifest.json")).unwrap();
    assert!(m.contains("\"texte\": 50,") && m.contains("\"crlf\": true"), "{}", m);
    // același N fără --crlf: refuzat (N nu cade pe nicio graniță fără crlf), și spune că ar cădea cu --crlf
    let (o2, ies2) = cu_n(&pq, &["--octeti-invatati", &n.to_string()], "crlf_lipsa");
    assert_eq!(o2.status.code(), Some(1));
    assert!(String::from_utf8_lossy(&o2.stderr).contains("CU --crlf cade exact"), "{}", String::from_utf8_lossy(&o2.stderr));
    assert!(!ies2.join("p").exists());
    std::fs::remove_file(&f).unwrap();
    for x in [ies, ies2] {
        std::fs::remove_dir_all(x).unwrap();
    }
}

#[test]
fn octeti_invatati_refuzuri() {
    let (pq, a, g) = antrenarea_probei();
    let f = ies_cale("refuz");
    let _ = std::fs::remove_file(&f);
    let cazuri: Vec<(Vec<String>, &str)> = vec![
        // în mijlocul unui text
        (vec!["--octeti-invatati".into(), (g[9] + 1).to_string(), "--scrie-invatat".into(), f.to_str().unwrap().into()],
         "nu cade pe sfârșitul"),
        // octeții doriți după următoarea graniță: amestecul ar fi tăiat mai târziu
        (vec!["--octeti-invatati".into(), g[9].to_string(), "--octeti-doriti".into(), g[10].to_string(), "--scrie-invatat".into(),
              f.to_str().unwrap().into()], "amestec::inceputul"),
        // octeții doriți înaintea lui N
        (vec!["--octeti-invatati".into(), g[9].to_string(), "--octeti-doriti".into(), (g[9] - 1).to_string()], "amestec::inceputul"),
        // N după toată antrenarea (nu e o tăietură)
        (vec!["--octeti-invatati".into(), (a.len() + 7).to_string()], "nu cade pe sfârșitul"),
        // fără N
        (vec!["--crlf".into()], "merg doar cu --octeti-invatati"),
        (vec!["--octeti-doriti".into(), "5".into()], "merg doar cu --octeti-invatati"),
        (vec!["--octeti-invatati".into(), g[9].to_string(), "--brut".into()], "nu merge cu --brut"),
    ];
    for (i, (extra, mesaj)) in cazuri.iter().enumerate() {
        let e: Vec<&str> = extra.iter().map(|s| s.as_str()).collect();
        let (o, ies) = cu_n(&pq, &e, &format!("refuz{}", i));
        assert_eq!(o.status.code(), Some(1), "cazul {}", i);
        let err = String::from_utf8_lossy(&o.stderr);
        assert!(err.contains(mesaj), "cazul {}: {}", i, err);
        assert!(!ies.join("p").exists(), "cazul {}: a scris dosarul", i);
        assert!(!f.exists(), "cazul {}: a lăsat bucata", i);
        let mut pf = f.clone().into_os_string();
        pf.push(".partial");
        assert!(!Path::new(&pf).exists(), "cazul {}: a lăsat bucata parțială", i);
        std::fs::remove_dir_all(ies).unwrap();
    }
}
