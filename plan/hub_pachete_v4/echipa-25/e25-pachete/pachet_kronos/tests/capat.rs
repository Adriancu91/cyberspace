//! Proba capătului (runda a zecea, `../WIKI-NOU.md` §7): `wiki_nou --arhiva` — de la arhiva `.bz2` la bucata gata de
//! amestec într-o singură comandă — dă exact ce dau pașii separați (`desface` → `articole.jsonl` → `wiki_nou
//! --articole`): `manifest.json`, `antrenare.txt`, `validare.txt` identice la octet; o sumă a arhivei greșită oprește
//! programul.

use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::sha256::sha256_hex;
use pachet_kronos::wikitext::DESFACERE;

const KGR: &[u8] = include_bytes!("../../../../integrare/kronos/vectori/mic_f32.kgr");

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur")
}

fn comun(c: &mut Command, tok: &Path) {
    let d = aur().join("wiki_nou");
    c.arg("--w2-id-titlu").arg(d.join("w2_id_titlu.tsv"))
        .arg("--w2-curat").arg(d.join("w2_curat.txt"))
        .arg("--deoparte").arg(d.join("deoparte.txt"))
        .arg("--ferit").arg(d.join("ferit.txt"))
        .arg("--tokenizer").arg(tok);
}

#[test]
fn arhiva_intr_o_comanda_ca_pasii_separati() {
    let tmp = std::env::temp_dir().join(format!("capat_proba_{}", std::process::id()));
    let _ = fs::remove_dir_all(&tmp);
    fs::create_dir_all(&tmp).unwrap();
    let tok = tmp.join("bpe_16384.json");
    fs::write(&tok, pachet_kronos::tokenizer::text_kgr1(KGR, "tokenizer.bpe").unwrap()).unwrap();
    let a1 = aur().join("wikitext/s_721546425.bz2");
    let a2 = aur().join("wikitext/s_859237686.bz2");
    let sume = format!("{} {}", sha256_hex(&fs::read(&a1).unwrap()), sha256_hex(&fs::read(&a2).unwrap()));

    // 1. o singură comandă, cu suma dată (cea adevărată) și articolele scrise alături
    let i1 = tmp.join("intr_o_comanda");
    let mut c = Command::new(env!("CARGO_BIN_EXE_wiki_nou"));
    c.arg("--arhiva").arg(&a1).arg("--arhiva").arg(&a2).args(["--sha256-sursa", &sume])
        .arg("--scrie-articole").arg(tmp.join("articole.jsonl")).arg("--iesire").arg(&i1);
    comun(&mut c, &tok);
    let st = c.output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));

    // 2. pașii separați: `desface` → articole.jsonl → `wiki_nou --articole`
    let st = Command::new(env!("CARGO_BIN_EXE_desface")).arg(&a1).arg(&a2).output().unwrap();
    assert!(st.status.success());
    fs::write(tmp.join("articole_desface.jsonl"), &st.stdout).unwrap();
    assert_eq!(st.stdout, fs::read(tmp.join("articole.jsonl")).unwrap(), "desface = --scrie-articole");
    let i2 = tmp.join("pasi_separati");
    let mut c = Command::new(env!("CARGO_BIN_EXE_wiki_nou"));
    c.arg("--articole").arg(tmp.join("articole.jsonl"))
        .args(["--sursa", "s_721546425.bz2 s_859237686.bz2", "--sha256-sursa", &sume, "--desfacere", DESFACERE])
        .arg("--iesire").arg(&i2);
    comun(&mut c, &tok);
    let st = c.output().unwrap();
    assert!(st.status.success(), "{}", String::from_utf8_lossy(&st.stderr));
    for f in ["manifest.json", "antrenare.txt", "validare.txt"] {
        assert_eq!(fs::read(i1.join(f)).unwrap(), fs::read(i2.join(f)).unwrap(), "{}", f);
    }
    let m = fs::read_to_string(i1.join("manifest.json")).unwrap();
    assert!(m.contains(&sume) && m.contains(DESFACERE));
    // articole noi există în bucata cea mai nouă (id-uri peste W2): ceva ajunge în antrenare
    assert!(fs::metadata(i1.join("antrenare.txt")).unwrap().len() > 10_000);

    // 3. stricarea: o sumă greșită oprește programul și nu lasă dosarul de ieșire
    let i3 = tmp.join("suma_gresita");
    let mut c = Command::new(env!("CARGO_BIN_EXE_wiki_nou"));
    c.arg("--arhiva").arg(&a1).arg("--arhiva").arg(&a2).args(["--sha256-sursa", "0000"]).arg("--iesire").arg(&i3);
    comun(&mut c, &tok);
    let st = c.output().unwrap();
    assert!(!st.status.success());
    assert!(String::from_utf8_lossy(&st.stderr).contains("suma arhivei"));
    assert!(!i3.exists());
    fs::remove_dir_all(&tmp).unwrap();
}
