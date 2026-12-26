//! Proba lui `w2_plin` (nota centrului 25 dec 09:47, `../PENTRU-KRONOS-PLIN.md` §2): bucata W2 cu aceleași articole, textul
//! desfăcut din nou. Pe fișierul parquet de probă scris de noi (`tests/aur/parquet/gzip_plain.parquet`); „textele reparate”
//! sunt făcute aici, din textele lui (o frază scrisă de noi adăugată, articole scoase).

use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::Mutex;

use pachet_kronos::curatare::{self, Curatare, Rezultat};
use pachet_kronos::{amestec, parquet, pyjson, sha256::sha256_hex};

struct Rand {
    id: String,
    titlu: String,
    text: String,
    /// 0 = văzut (antrenare în N), 1 = antrenare nevăzută, 2 = validare, 3 = afară
    parte: u8,
}

/// Numele temporare date deja în acest proces (fel, nume). Testele unui fișier rulează **în paralel, în același proces**
/// (deci cu același `process::id()`): două teste cu același nume ar scrie în același dosar și și-ar citi unul altuia
/// ieșirile. Așa a picat `reparat_lipsa_si_impartirea_veche` pe Windows (26 dec, S247: „left: 0, right: 41” — a citit
/// `antrenare.txt` scris de `neschimbat_da_bucata_vazuta_la_octet`, care folosea și el numele „veche”). Paza oprește
/// testul **la fel pe orice sistem, oricât de repede ar merge**: un nume dat a doua oară → panică, nu o cursă.
static NUME_DATE: Mutex<Vec<(&'static str, String)>> = Mutex::new(Vec::new());

fn temporar(fel: &'static str, nume: &str, coada: &str) -> PathBuf {
    let mut d = NUME_DATE.lock().unwrap_or_else(|e| e.into_inner());
    assert!(!d.iter().any(|(f, n)| *f == fel && n == nume),
        "numele temporar „{}” ({}) e folosit de două ori: testele rulează în paralel și și-ar scrie unul peste altul", nume, fel);
    d.push((fel, nume.to_string()));
    std::env::temp_dir().join(format!("w2_plin_{}_{}_{}{}", fel, nume, std::process::id(), coada))
}

fn pq() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet/gzip_plain.parquet")
}

/// Rândurile probei, cu partea lor în W2 pentru N = sfârșitul textului de antrenare `k` (sau toate, cu `None`), și
/// antrenarea întreagă (octeții amestecului) cu granițele ei.
fn randuri(k: Option<usize>) -> (Vec<Rand>, Vec<u8>, Vec<usize>) {
    let d = std::fs::read(pq()).unwrap();
    let s = |c: &str| -> Vec<String> { parquet::coloana_text(&d, c).unwrap().into_iter().map(|b| String::from_utf8(b).unwrap()).collect() };
    let (ids, tit, tx) = (s("id"), s("title"), s("text"));
    let mut cur = Curatare::noua(curatare::sursa("wikipedia_ro").unwrap());
    let (mut v, mut a, mut g) = (Vec::new(), Vec::new(), Vec::new());
    for ((id, ti), t) in ids.into_iter().zip(tit).zip(tx) {
        let parte = match cur.adauga(&curatare::din_coloane(&[&t])) {
            Some(Rezultat::Antrenare(o)) => {
                a.extend_from_slice(&o);
                g.push(a.len());
                if k.map_or(true, |k| g.len() <= k) { 0 } else { 1 }
            }
            Some(Rezultat::Validare(_)) => 2,
            _ => 3,
        };
        v.push(Rand { id, titlu: ti, text: t, parte });
    }
    (v, a, g)
}

fn articole(r: &[Rand], schimba: impl Fn(usize, &Rand) -> Option<String>, nume: &str) -> PathBuf {
    let mut s = String::new();
    for (i, x) in r.iter().enumerate() {
        if let Some(t) = schimba(i, x) {
            let mut l = String::from("{\"id\": ");
            pyjson::text(&x.id, &mut l);
            l += ", \"title\": ";
            pyjson::text(&x.titlu, &mut l);
            l += ", \"text\": ";
            pyjson::text(&t, &mut l);
            l += &format!(", \"goluri\": {}, \"semne\": [{}]}}\n", if i % 3 == 0 { 2 } else { 0 }, if i % 5 == 0 { "\"SCHELET\"" } else { "" });
            s += &l;
        }
    }
    let p = temporar("art", nume, ".jsonl");
    std::fs::write(&p, s).unwrap();
    p
}

fn ruleaza(art: &Path, extra: &[&str], nume: &str) -> (std::process::Output, PathBuf) {
    let ies = temporar("ies", nume, "");
    let _ = std::fs::remove_dir_all(&ies);
    let o = Command::new(env!("CARGO_BIN_EXE_w2_plin")).arg("--parquet").arg(pq()).arg("--articole").arg(art)
        .arg("--iesire").arg(&ies).args(extra).output().unwrap();
    (o, ies)
}

fn are(m: &str, x: &[String]) {
    for y in x {
        assert!(m.contains(y.as_str()), "{} lipsește din\n{}", y, m);
    }
}

#[test]
fn neschimbat_da_bucata_vazuta_la_octet() {
    let (r, a, g) = randuri(Some(100));
    let n = g[99];
    let d = n + (g[100] - n) / 2;
    let art = articole(&r, |_, x| Some(x.text.clone()), "la_fel");
    for imp in ["veche", "noua"] {
        let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string(), "--octeti-doriti", &d.to_string(), "--impartire", imp], &format!("la_fel_{}", imp));
        assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
        let b = std::fs::read(ies.join("antrenare.txt")).unwrap();
        assert_eq!(b, &a[..n], "impartire {}", imp);
        let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
        are(&m, &[format!("\"sha256\": \"{}\"", sha256_hex(&a[..n])), String::from("\"antrenare_text_la_fel_cu_w2\": 100,"),
            String::from("\"antrenare_text_schimbat\": 0,"), String::from("\"lipsa_din_arhiva\": 0,"), String::from("\"din_cele_vazute\": 100,")]);
        std::fs::remove_dir_all(&ies).unwrap();
    }
    // `--buget octeti` cu D: tot amestecul tăiat la D, deci aceeași bucată
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string(), "--octeti-doriti", &d.to_string(), "--buget", "octeti"], "oct");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    assert_eq!(std::fs::read(ies.join("antrenare.txt")).unwrap(), &a[..n]);
    std::fs::remove_dir_all(&ies).unwrap();
    std::fs::remove_file(&art).unwrap();
}

#[test]
fn reparat_lipsa_si_impartirea_veche() {
    let (r, _, g) = randuri(Some(100));
    let n = g[99];
    let fraza = " Suprafața ariei protejate este de 1.234 de hectare.";
    // fiecare al doilea articol primește fraza; fiecare al șaptelea lipsește din „arhivă”
    let art = articole(&r, |i, x| if i % 7 == 0 { None } else if i % 2 == 0 { Some(format!("{}{}", x.text, fraza)) } else { Some(x.text.clone()) }, "rep");
    let vazute: Vec<usize> = (0..r.len()).filter(|&i| r[i].parte == 0).collect();
    let lipsa_v = vazute.iter().filter(|&&i| i % 7 == 0).count();
    let lipsa_toate = (0..r.len()).filter(|&i| r[i].parte != 3 && i % 7 == 0).count();
    let schimb = vazute.iter().filter(|&&i| i % 7 != 0 && i % 2 == 0).count();
    // --lipsa veche: toate cele 100 rămân, cele lipsă cu textul W2
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string()], "veche");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    are(&m, &[format!("\"lipsa_din_arhiva\": {},", lipsa_toate), format!("\"antrenare_text_schimbat\": {},", schimb),
        format!("\"antrenare_text_la_fel_cu_w2\": {},", 100 - schimb), String::from("\"din_cele_vazute\": 100,")]);
    let b = String::from_utf8(std::fs::read(ies.join("antrenare.txt")).unwrap()).unwrap();
    assert_eq!(b.matches("<|endoftext|>").count(), 100);
    assert_eq!(b.matches(fraza.trim()).count(), schimb);
    // în validare: aceleași articole ca în W2 (împărțirea veche), nu după amprenta textului nou
    let val_w2 = (0..r.len()).filter(|&i| r[i].parte == 2).count();
    are(&m, &[format!("\"texte\": {},", val_w2)]);
    let l = std::fs::read_to_string(ies.join("lipsa.tsv")).unwrap();
    assert_eq!(l.lines().count(), 1 + lipsa_toate);
    assert!(l.lines().skip(1).all(|x| x.split('\t').count() == 2), "lipsa.tsv: doar id și partea");
    std::fs::remove_dir_all(&ies).unwrap();
    // --lipsa scoate: cele văzute lipsă ies
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string(), "--lipsa", "scoate"], "scoate");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    are(&m, &[format!("\"din_cele_vazute\": {},", 100 - lipsa_v), String::from("\"lipsa_pastrate_cu_textul_w2\": 0,")]);
    std::fs::remove_dir_all(&ies).unwrap();
    std::fs::remove_file(&art).unwrap();
}

#[test]
fn bugetul_in_octeti_taie_ca_amestecul() {
    let (r, _, g) = randuri(Some(100));
    let n = g[99];
    let d = n + (g[100] - n) / 2;
    let fraza = " Textul a fost completat cu o frază scrisă de noi pentru probă.";
    let art = articole(&r, |_, x| Some(format!("{}{}", x.text, fraza)), "oct");
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string(), "--octeti-doriti", &d.to_string(), "--buget", "octeti"], "oct2");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let b = std::fs::read(ies.join("antrenare.txt")).unwrap();
    assert!(b.len() <= d && b.ends_with(b"\n<|endoftext|>\n"));
    // aceeași tăietură pe toată antrenarea nouă (cu `--buget texte` fără N = toată antrenarea W2, reparată)
    let (o2, ies2) = ruleaza(&art, &[], "tot");
    assert!(o2.status.success(), "{}", String::from_utf8_lossy(&o2.stderr));
    let tot = std::fs::read(ies2.join("antrenare.txt")).unwrap();
    assert_eq!(amestec::inceputul(&tot, d), &b[..]);
    let k = String::from_utf8_lossy(&b).matches("<|endoftext|>").count();
    assert!(k < 100, "textele mai lungi: mai puține încap în același buget ({})", k);
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    are(&m, &[format!("\"texte\": {},", k), format!("\"octeti\": {},", b.len())]);
    for x in [ies, ies2] {
        std::fs::remove_dir_all(x).unwrap();
    }
    std::fs::remove_file(&art).unwrap();
}

#[test]
fn refuzuri() {
    let (r, _, g) = randuri(None);
    let art = articole(&r, |_, x| Some(x.text.clone()), "ref");
    // N în mijlocul unui text
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &(g[10] + 5).to_string()], "n_rau");
    assert_eq!(o.status.code(), Some(1));
    assert!(!ies.join("manifest.json").exists() && !ies.join("antrenare.txt").exists());
    // bugetul în octeți fără D
    let (o, _) = ruleaza(&art, &["--octeti-invatati", &g[10].to_string(), "--buget", "octeti"], "fara_d");
    assert_eq!(o.status.code(), Some(1));
    // D care n-ar tăia la N
    let (o, _) = ruleaza(&art, &["--octeti-invatati", &g[10].to_string(), "--octeti-doriti", &g[11].to_string()], "d_rau");
    assert_eq!(o.status.code(), Some(1));
    // a doua oară în același dosar
    let (o, ies) = ruleaza(&art, &[], "dublu");
    assert!(o.status.success());
    let o2 = Command::new(env!("CARGO_BIN_EXE_w2_plin")).arg("--parquet").arg(pq()).arg("--articole").arg(&art)
        .arg("--iesire").arg(&ies).output().unwrap();
    assert_eq!(o2.status.code(), Some(1));
    std::fs::remove_dir_all(&ies).unwrap();
    // un id de două ori în articole
    let s = std::fs::read_to_string(&art).unwrap();
    let prim = s.lines().next().unwrap().to_string();
    std::fs::write(&art, format!("{}\n{}", prim, s)).unwrap();
    let (o, _) = ruleaza(&art, &[], "id2");
    assert_eq!(o.status.code(), Some(1));
    std::fs::remove_file(&art).unwrap();
}

#[test]
fn simbolurile_cu_tokenizerul_w2() {
    use pachet_kronos::tokenizer::Tokenizer;
    let kgr = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../../integrare/kronos/vectori/mic_f32.kgr");
    let tok = Tokenizer::din_kgr1(&std::fs::read(&kgr).unwrap()).unwrap();
    let (r, a, g) = randuri(Some(100));
    let n = g[99];
    let asteptat = tok.codifica(std::str::from_utf8(&a[..n]).unwrap()).len();
    let art = articole(&r, |_, x| Some(x.text.clone()), "tok");
    let (o, ies) = ruleaza(&art, &["--octeti-invatati", &n.to_string(), "--tokenizer", kgr.to_str().unwrap()], "tok");
    assert!(o.status.success(), "{}", String::from_utf8_lossy(&o.stderr));
    let m = std::fs::read_to_string(ies.join("manifest.json")).unwrap();
    // A (văzut) și B (neschimbat) au aceleași simboluri; numărate pe texte, ca la `wiki_nou`
    assert_eq!(m.matches(&format!("\"simboluri\": {},", asteptat)).count(), 2, "{}", m);
    std::fs::remove_dir_all(&ies).unwrap();
    std::fs::remove_file(&art).unwrap();
}

/// Paza de mai sus pică la fel pe Linux și pe Windows: același nume cerut de două ori → panică, oricare ar fi viteza.
#[test]
fn paza_numelor_temporare() {
    let p = temporar("paza", "o_data", "");
    assert!(p.to_string_lossy().contains("w2_plin_paza_o_data_"));
    let a_doua = std::panic::catch_unwind(|| temporar("paza", "o_data", ""));
    assert!(a_doua.is_err(), "același nume dat de două ori trebuie să oprească testul");
    // alt fel sau alt nume: merge
    let _ = temporar("paza", "alt_nume", "");
    let _ = temporar("alt_fel", "o_data", "");
}
