//! Runda a douăsprezecea (2′): cititorul nostru de parquet (`pachet_kronos::parquet`) și programul `w2_id_titlu`.
//! Fișierele mici din `tests/aur/parquet/` le-a scris pyarrow 27.0.0 (`proba/valori_parquet.py`, texte scrise de noi);
//! proba pe copia W2 adevărată (467 MB, nu e în hub) e `w2_adevarat` (`W2_PARQUET=<dosar> … -- --ignored`).

use std::path::{Path, PathBuf};
use std::process::Command;

use pachet_kronos::parquet::{self, T};
use pachet_kronos::sha256::sha256_hex;

fn aur() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/parquet")
}

#[test]
fn snappy_vectori_scrisi_de_mana() {
    // (comprimat, desfăcut) — fiecare element din „format_description.txt”, scris de noi
    let cazuri: Vec<(Vec<u8>, Vec<u8>)> = vec![
        (vec![0], vec![]),
        (b"\x05\x10hello".to_vec(), b"hello".to_vec()),                                   // literal de 5
        (vec![10, 0x00, b'a', 0x15, 0x01], vec![b'a'; 10]),                               // copie 1 octet: 9, suprapusă
        (b"\x0c\x0cabcd\x1e\x04\x00".to_vec(), b"abcdabcdabcd".to_vec()),                // copie 2 octeți: 8 de la 4
        (b"\x07\x04xy\x13\x02\x00\x00\x00".to_vec(), b"xyxyxyx".to_vec()),               // copie 4 octeți: 5 de la 2 (întâi scrisesem eticheta literalului greșit: 0x08 = 3 octeți)
    ];
    for (c, d) in &cazuri {
        assert_eq!(&parquet::snappy(c).unwrap(), d);
    }
    // literal lung: 100 de octeți, lungimea pe un octet după eticheta 60
    let mut c = vec![100, 0xf0, 99];
    c.extend((0..100u8).collect::<Vec<_>>());
    assert_eq!(parquet::snappy(&c).unwrap(), (0..100u8).collect::<Vec<_>>());
    // stricate: copie de la 0, copie dinaintea începutului, lungime anunțată greșit, literal trunchiat
    for r in [vec![4, 0x00, b'a', 0x01, 0x00], vec![10, 0x00, b'a', 0x15, 0x02], b"\x06\x10hello".to_vec(), b"\x05\x10hel".to_vec()] {
        assert!(parquet::snappy(&r).is_err(), "{:?}", r);
    }
}

#[test]
fn rle_hibrid_ca_in_specificatie() {
    // exemplul din „Encodings”: 0 … 7 pe 3 biți, bit-packed = 10001000 11000110 11111010
    assert_eq!(parquet::rle_hibrid(&[3, 0x88, 0xc6, 0xfa], 3, 8).unwrap(), (0..8).collect::<Vec<u32>>());
    // o rulare: 5 × 7 pe 3 biți (ce urmează după ea nu se mai citește); apoi bit-packed 1 0 1 1 pe 1 bit (un grup de 8,
    // doar 4 cerute)
    assert_eq!(parquet::rle_hibrid(&[10, 7, 3, 0b1101], 3, 5).unwrap(), vec![7; 5]);
    assert_eq!(parquet::rle_hibrid(&[3, 0b1101], 1, 4).unwrap(), vec![1, 0, 1, 1]);
    // lățime 0: toate zero
    assert_eq!(parquet::rle_hibrid(&[6], 0, 3).unwrap(), vec![0, 0, 0]);
    assert!(parquet::rle_hibrid(&[3, 0x88], 3, 8).is_err());
}

#[test]
fn thrift_compact_scris_de_mana() {
    // struct { 1: i32 = -3, 2: string "ab", 4: list<i32> [1, 2], 5: struct { 1: true } }
    let b = [0x15, 0x05, 0x18, 0x02, b'a', b'b', 0x29, 0x25, 0x02, 0x04, 0x1c, 0x11, 0x00, 0x00];
    let (t, l) = parquet::thrift(&b).unwrap();
    assert_eq!(l, b.len());
    assert_eq!(t.camp(1).unwrap().int(), Some(-3));
    assert_eq!(t.camp(2).unwrap().bin(), Some(&b"ab"[..]));
    assert_eq!(t.camp(4).unwrap().lista().unwrap(), &[T::Int(1), T::Int(2)]);
    assert_eq!(t.camp(5).unwrap().camp(1), Some(&T::Bool(true)));
    assert!(parquet::thrift(&b[..5]).is_err());
}

fn tsv(f: &Path) -> String {
    let d = std::fs::read(f).unwrap();
    let id = parquet::coloana_text(&d, "id").unwrap();
    let ti = parquet::coloana_text(&d, "title").unwrap();
    let mut s = String::new();
    for (a, b) in id.iter().zip(&ti) {
        s.push_str(std::str::from_utf8(a).unwrap());
        s.push('\t');
        s.push_str(std::str::from_utf8(b).unwrap());
        s.push('\n');
    }
    s
}

#[test]
fn fisierele_mici_ca_pyarrow() {
    let asteptat = std::fs::read_to_string(aur().join("asteptat.tsv")).unwrap();
    for f in ["snappy_dict", "fara_plain", "v2", "pagini_mici", "required"] {
        let p = aur().join(format!("{}.parquet", f));
        assert_eq!(tsv(&p), asteptat, "{}", f);
        let d = std::fs::read(&p).unwrap();
        assert_eq!(parquet::coloane(&d).unwrap().0, 300);
    }
    let d = std::fs::read(aur().join("fara_plain.parquet")).unwrap();
    assert_eq!(parquet::coloane(&d).unwrap().1, vec!["id", "url", "title", "text"]);
    let text = parquet::coloana_text(&d, "text").unwrap();
    assert_eq!(text[16], "ș".repeat(16).into_bytes());
    // valoarea lipsă e refuzată, nu scrisă; coloana care nu există, la fel; fișierul stricat, la fel
    let l = std::fs::read(aur().join("cu_lipsa.parquet")).unwrap();
    assert!(parquet::coloana_text(&l, "title").unwrap_err().contains("lipsă"));
    assert_eq!(parquet::coloana_text(&l, "id").unwrap().len(), 5);
    assert!(parquet::coloana_text(&d, "nu_exista").is_err());
    let mut r = d.clone();
    let n = r.len();
    r[n - 1] = b'X';
    assert!(parquet::coloane(&r).is_err());
}

#[test]
fn programul_pe_fisierele_mici() {
    let o = Command::new(env!("CARGO_BIN_EXE_w2_id_titlu")).arg(aur().join("snappy_dict.parquet"))
        .arg(aur().join("v2.parquet")).output().unwrap();
    assert!(o.status.success());
    let a = std::fs::read_to_string(aur().join("asteptat.tsv")).unwrap();
    assert_eq!(String::from_utf8(o.stdout).unwrap(), format!("{}{}", a, a));
    let o = Command::new(env!("CARGO_BIN_EXE_w2_id_titlu")).arg(aur().join("cu_lipsa.parquet")).output().unwrap();
    assert!(!o.status.success());
}

#[test]
#[ignore]
fn w2_adevarat() {
    // cele două fișiere publice `wikimedia/wikipedia` `20231101.ro` (revizia b04c8d1ceb): aceeași ieșire ca pyarrow
    let d = PathBuf::from(std::env::var("W2_PARQUET").expect("W2_PARQUET=<dosarul cu train-0000{0,1}-of-00002.parquet>"));
    let o = Command::new(env!("CARGO_BIN_EXE_w2_id_titlu")).arg(d.join("train-00000-of-00002.parquet"))
        .arg(d.join("train-00001-of-00002.parquet")).output().unwrap();
    assert!(o.status.success());
    assert_eq!(o.stdout.len(), 11_801_874);
    assert_eq!(sha256_hex(&o.stdout), "e8d226b4e32cd75b5eb7c3995b5593cfb08c6f3baaa158f7260ee5f43325e31c");
}

/// Runda a paisprezecea (2): ce îi lipsea cititorului (`e25-note/PARQUET-PENTRU-PACHETE.md`): DELTA_LENGTH_BYTE_ARRAY,
/// DELTA_BYTE_ARRAY, GZIP, ZSTD. Fișierele le-a scris pyarrow 27.0.0 (`proba/valori_parquet_r14.py`); fiecare coloană
/// trebuie să fie exact cea din `asteptat_r14.tsv`. BROTLI și LZ4 sunt refuzate cu numele lor.
#[test]
fn delta_gzip_zstd_ca_pyarrow() {
    let t = std::fs::read_to_string(aur().join("asteptat_r14.tsv")).unwrap();
    let rand: Vec<Vec<&str>> = t.lines().map(|l| l.split('\t').collect()).collect();
    assert_eq!(rand.len(), 300);
    let fis = ["gzip_dict", "gzip_plain", "gzip_9_v2", "delta_lungimi", "delta_prefix", "delta_prefix_v2_mici",
               "zstd_1", "zstd_3", "zstd_19", "zstd_dict_v2", "zstd_delta"];
    for f in fis {
        let b = std::fs::read(aur().join(format!("{}.parquet", f))).unwrap();
        for (i, col) in ["id", "title", "text"].iter().enumerate() {
            let v = parquet::coloana_text(&b, col).unwrap_or_else(|e| panic!("{} / {}: {}", f, col, e));
            assert_eq!(v.len(), 300, "{} / {}", f, col);
            for (k, x) in v.iter().enumerate() {
                assert_eq!(std::str::from_utf8(x).unwrap(), rand[k][i], "{} / {} rândul {}", f, col, k);
            }
        }
    }
    for (f, nume) in [("brotli", "BROTLI (4)"), ("lz4", "LZ4 (7)")] {
        let b = std::fs::read(aur().join(format!("{}.parquet", f))).unwrap();
        let e = parquet::coloana_text(&b, "title").unwrap_err();
        assert!(e.contains(nume), "{}: {}", f, e);
    }
}

#[test]
fn delta_binar_cazuri_scrise_de_mana() {
    // exemplul 1 din „Encodings” (DELTA_BINARY_PACKED): 1 2 3 4 5 → antet 128 4 5 2, delta minimă 1, lățimi 0 0 0 0
    let d = [0x80, 0x01, 0x04, 0x05, 0x02, 0x02, 0, 0, 0, 0];
    let (v, k) = parquet::delta_binar(&d).unwrap();
    assert_eq!((v, k), (vec![1, 2, 3, 4, 5], 10));
    // o singură valoare: doar antetul
    assert_eq!(parquet::delta_binar(&[0x80, 0x01, 0x04, 0x01, 0x07]).unwrap(), (vec![-4], 5));
    // nicio valoare
    assert_eq!(parquet::delta_binar(&[0x80, 0x01, 0x04, 0x00, 0x00]).unwrap(), (vec![], 5));
    // stricate: bloc care nu e multiplu de 128, mini-bloc care nu e multiplu de 32, tăiat, lățime peste 64
    for r in [vec![0x40, 0x01, 0x02, 0x01], vec![0x80, 0x01, 0x05, 0x02, 0x00, 0x00], vec![0x80, 0x01, 0x04, 0x05, 0x02, 0x02, 0, 0],
              vec![0x80, 0x01, 0x04, 0x05, 0x02, 0x02, 65, 0, 0, 0]] {
        assert!(parquet::delta_binar(&r).is_err(), "{:?}", r);
    }
    // DELTA_BYTE_ARRAY: prefixul mai lung decât valoarea dinainte e refuzat
    let mut d = vec![0x80, 0x01, 0x04, 0x02, 0x00, 0x0a, 0, 0, 0, 0]; // prefixe 0, 5
    d.extend_from_slice(&[0x80, 0x01, 0x04, 0x02, 0x02, 0x01, 0, 0, 0, 0]); // sufixe de 1 și 1
    d.extend_from_slice(b"ab");
    assert!(parquet::delta_prefix(&d, 2).is_err());
}

#[test]
fn gzip_vectori_ai_sistemului() {
    // `gzip -n -9` și `gzip -1` ai sistemului peste un text al nostru (aici, nu în hub), și doi membri lipiți
    use pachet_kronos::inflate;
    let text: Vec<u8> = (0..20000u32).map(|i| b"casa masa drum rau munte "[(i % 25) as usize] ^ (i / 997) as u8 & 1).collect();
    let tmp = std::env::temp_dir().join(format!("gzip_r14_{}", std::process::id()));
    std::fs::create_dir_all(&tmp).unwrap();
    std::fs::write(tmp.join("t"), &text).unwrap();
    let mut tot = Vec::new();
    for niv in ["-1", "-6", "-9"] {
        let o = Command::new("gzip").args(["-c", "-n", niv]).arg(tmp.join("t")).output().unwrap();
        assert!(o.status.success());
        assert_eq!(inflate::gzip(&o.stdout).unwrap(), text, "gzip {}", niv);
        assert_eq!(inflate::zlib_sau_gzip(&o.stdout).unwrap(), text);
        // cu numele în antet (FNAME)
        let o2 = Command::new("gzip").args(["-c", niv]).arg(tmp.join("t")).output().unwrap();
        assert_eq!(inflate::gzip(&o2.stdout).unwrap(), text, "gzip {} cu nume", niv);
        tot.extend_from_slice(&o.stdout);
        // tăiat sau cu CRC schimbat: refuzat
        let c = &o.stdout;
        for k in [0, 5, 10, c.len() / 2, c.len() - 8, c.len() - 1] {
            assert!(inflate::gzip(&c[..k]).is_err(), "tăiat la {}", k);
        }
        let mut x = c.clone();
        let n = x.len();
        x[n - 6] ^= 1;
        assert_eq!(inflate::gzip(&x).unwrap_err(), "gzip: CRC-32 greșit");
    }
    let mut trei = text.clone();
    trei.extend_from_slice(&text);
    trei.extend_from_slice(&text);
    assert_eq!(inflate::gzip(&tot).unwrap(), trei, "trei membri lipiți");
    assert_eq!(inflate::crc32(b"123456789"), 0xCBF4_3926, "valoarea de control CRC-32");
    std::fs::remove_dir_all(&tmp).unwrap();
}
