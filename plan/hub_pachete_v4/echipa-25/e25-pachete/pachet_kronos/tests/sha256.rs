//! SHA-256 scris de noi, față de vectorii publici.
//! - FIPS 180-2 (NIST, 2002), anexa B: „abc”, mesajul de 448 de biți, un milion de „a”;
//! - FIPS 180-4 / NIST „SHA-256 example” (mesajul de 896 de biți) și mesajul gol (suma lui e cea din NIST CSRC
//!   „Examples with Intermediate Values”);
//! - lungimile de lângă marginea blocului (55…128 de „a”): valori din `hashlib` (Python 3.13), doar ca a doua părere
//!   pentru completare.

use pachet_kronos::sha256::{sha256_hex, Sha256, hex};

#[test]
fn vectorii_nist() {
    assert_eq!(sha256_hex(b""), "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855");
    assert_eq!(sha256_hex(b"abc"), "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
    assert_eq!(
        sha256_hex(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"),
        "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
    );
    assert_eq!(
        sha256_hex(b"abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu"),
        "cf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1"
    );
    assert_eq!(sha256_hex(&vec![b'a'; 1_000_000]), "cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0");
}

#[test]
fn marginea_blocului() {
    for (n, h) in [
        (55, "9f4390f8d30c2dd92ec9f095b65e2b9ae9b0a925a5258e241c9f1e910f734318"),
        (56, "b35439a4ac6f0948b6d6f9e3c6af0f5f590ce20f1bde7090ef7970686ec6738a"),
        (57, "f13b2d724659eb3bf47f2dd6af1accc87b81f09f59f2b75e5c0bed6589dfe8c6"),
        (63, "7d3e74a05d7db15bce4ad9ec0658ea98e3f06eeecf16b4c6fff2da457ddc2f34"),
        (64, "ffe054fe7ae0cb6dc65c3af9b61d5209f439851db43d0ba5997337df154668eb"),
        (65, "635361c48bb9eab14198e76ea8ab7f1a41685d6ad62aa9146d301d4f17eb0ae0"),
        (119, "31eba51c313a5c08226adf18d4a359cfdfd8d2e816b13f4af952f7ea6584dcfb"),
        (120, "2f3d335432c70b580af0e8e1b3674a7c020d683aa5f73aaaedfdc55af904c21c"),
        (128, "6836cf13bac400e9105071cd6af47084dfacad4e5e302c94bfed24e013afb73e"),
    ] {
        assert_eq!(sha256_hex(&vec![b'a'; n]), h, "{} octeți", n);
    }
}

#[test]
fn pe_bucati_la_fel_ca_dintr_odata() {
    let date: Vec<u8> = (0..10_000u32).map(|i| (i * 31 + i / 7) as u8).collect();
    let tot = sha256_hex(&date);
    for pas in [1usize, 3, 55, 63, 64, 65, 1000] {
        let mut s = Sha256::new();
        for b in date.chunks(pas) {
            s.actualizeaza(b);
        }
        assert_eq!(hex(&s.termina()), tot, "bucăți de {}", pas);
    }
}
