//! Proba rundei a noua, partea 2: bucata nouă de Wikipedia (`pachet_kronos::wiki_nou` și programul `wiki_nou`) dă exact
//! ce dă aceeași regulă scrisă în Python peste funcțiile Kronos neschimbate (`proba/valori_wiki_nou.py`), pe o bucată
//! din arhiva Wikipedia RO de azi (`proba/bucata_wiki_nou.py`, CC BY-SA 4.0 + GFDL) + 8 cazuri scrise de noi.

use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::tokenizer::Tokenizer;
use pachet_kronos::wiki_nou::{self, BucataNoua, CopieW2, Ferit, Soarta};

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");
const SURSA: &str = "rowiki-latest-pages-articles-multistream.xml.bz2 (trei fluxuri, 1 dec 2026)";
const DESFACERE: &str = "extractorul simplu de probă din proba/bucata_wiki_nou.py";

fn dosar() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/wiki_nou")
}

fn tokenizer_json(dir: &Path) -> PathBuf {
    let p = dir.join("bpe_16384.json");
    fs::write(&p, pachet_kronos::tokenizer::text_kgr1(KGR, "tokenizer.bpe").unwrap()).unwrap();
    p
}

#[test]
fn programul_scrie_ce_scrie_regula_in_python() {
    let d = dosar();
    let tmp = std::env::temp_dir().join(format!("wiki_nou_proba_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    fs::create_dir_all(&tmp).unwrap();
    let tok = tokenizer_json(&tmp);
    let iesire = tmp.join("iesire");
    let st = Command::new(env!("CARGO_BIN_EXE_wiki_nou"))
        .arg("--articole").arg(d.join("articole.jsonl"))
        .arg("--w2-id-titlu").arg(d.join("w2_id_titlu.tsv"))
        .arg("--w2-curat").arg(d.join("w2_curat.txt"))
        .arg("--deoparte").arg(d.join("deoparte.txt"))
        .arg("--ferit").arg(d.join("ferit.txt"))
        .arg("--tokenizer").arg(&tok)
        .args(["--sursa", SURSA, "--sha256-sursa", "de-proba", "--desfacere", DESFACERE])
        .arg("--iesire").arg(&iesire)
        .output()
        .unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    let m = fs::read_to_string(iesire.join("manifest.json")).unwrap();
    let asteptat = fs::read_to_string(d.join("manifest.json")).unwrap();
    for (i, (a, b)) in m.lines().zip(asteptat.lines()).enumerate() {
        assert_eq!(a, b, "manifest, rândul {}", i + 1);
    }
    assert_eq!(m, asteptat);
    // sumele din manifest sunt ale fișierelor scrise
    let a = fs::read(iesire.join("antrenare.txt")).unwrap();
    let v = fs::read(iesire.join("validare.txt")).unwrap();
    assert!(m.contains(&sha256_hex(&a)) && m.contains(&sha256_hex(&v)));
    // simbolurile numărate pe texte = fișierul întreg codificat o dată
    let t = Tokenizer::din_kgr1(KGR).unwrap();
    let n = t.codifica(std::str::from_utf8(&a).unwrap()).len();
    assert!(m.contains(&format!("\"simboluri_antrenare\": {},", n)));
    // dosarul de ieșire nu se rescrie
    let st2 = Command::new(env!("CARGO_BIN_EXE_wiki_nou"))
        .arg("--articole").arg(d.join("articole.jsonl"))
        .arg("--w2-id-titlu").arg(d.join("w2_id_titlu.tsv"))
        .arg("--w2-curat").arg(d.join("w2_curat.txt"))
        .args(["--sursa", "x", "--sha256-sursa", "x", "--desfacere", "x"])
        .arg("--iesire").arg(&iesire)
        .output()
        .unwrap();
    assert!(!st2.status.success());
    fs::remove_dir_all(&tmp).unwrap();
}

#[test]
fn ferestrele_ca_scurgeri_examen() {
    // forma directă: h = Σ (c + 1) · B^(L−1−k), modulo 2^64
    let text = "Ăsta e un text scurt, cu ș, ț, î și un 😀 la mijloc, ca să aibă și litere din afara BMP.";
    for l in [1usize, 2, 7, 50] {
        let f = wiki_nou::ferestre(text, l);
        let c: Vec<u64> = text.chars().map(|c| c as u64 + 1).collect();
        assert_eq!(f.len(), c.len().saturating_sub(l - 1));
        for (i, h) in f.iter().enumerate() {
            let mut x = 0u64;
            for k in 0..l {
                x = x.wrapping_mul(wiki_nou::BAZA).wrapping_add(c[i + k]);
            }
            assert_eq!(*h, x);
        }
    }
    assert!(wiki_nou::ferestre("scurt", 50).is_empty());
    // valorile uneltei Kronos (`scurgeri_examen.amprente(coduri(text), l)`, `proba/valori_wiki_nou.py`)
    for r in fs::read_to_string(dosar().join("ferestre.txt")).unwrap().lines() {
        let v: Vec<&str> = r.split(' ').collect();
        let f = wiki_nou::ferestre(text, v[0].parse().unwrap());
        let tot: Vec<String> = f.iter().map(|x| x.to_string()).collect();
        assert_eq!(format!("{} {} {} {} {}", v[0], f.len(), f[0], f[f.len() - 1], sha256_hex(tot.join(" ").as_bytes())), r);
    }
}

#[test]
fn regulile_pe_rand() {
    let mut w2 = CopieW2::default();
    w2.adauga_id_titlu("1\tVechi\r\n\n2\tAlt vechi\n").unwrap();
    assert_eq!(w2.randuri, 2);
    assert!(w2.adauga_id_titlu("fara tab").is_err());
    let lung = "Un articol nou, scris de noi pentru probă, destul de lung ca să treacă pragul de trei sute de litere. ";
    w2.adauga_curat(&format!("{}\n<|endoftext|>\n", lung.repeat(4).trim()));
    let deoparte: BTreeSet<String> = wiki_nou::titluri_pe_randuri("Ținut\r\n\n");
    let mut ferit = Ferit::nou(50);
    ferit.adauga("Fraza aceasta este din textele de ferit și are peste cincizeci de litere.");
    let mut b = BucataNoua::noua(&w2, &deoparte, &mut ferit, None);
    assert_eq!(b.adauga("1", "Oricare", lung), Soarta::InW2DupaId);
    assert_eq!(b.adauga("9", "Vechi", lung), Soarta::TitluInW2);
    assert_eq!(b.adauga("9", "Ținut", lung), Soarta::Deoparte);
    assert_eq!(b.adauga("9", "Nou", "scurt"), Soarta::PreaScurt);
    assert_eq!(b.adauga("9", "Nou", &lung.repeat(4).to_uppercase()), Soarta::LaFelCaInW2);
    let t = format!("{} Fraza aceasta este din textele de ferit și are peste cincizeci de litere.", lung.repeat(4));
    assert_eq!(b.adauga("9", "Nou", &t), Soarta::AtingeFerit);
    assert_eq!(b.adauga("10", "Nou 2", &t), Soarta::Duplicat); // amprenta văzută (deși textul a fost scos)
    assert!(matches!(b.adauga("11", "Nou 3", &lung.repeat(5)), Soarta::Antrenare(_) | Soarta::Validare(_)));
    assert_eq!(b.n.citite, 8);
}
