//! Runda a treisprezecea (C4): sursa probei = ieșirea C3 a variantei „gol” (`tests/aur/formulari`, identică cu unealta
//! Kronos: `pas gol` din `rezultate.txt`), scrisă ca `antrenare.jsonl`.
//!
//! cargo run --release --example c4_sursa -- <fișier nou>
use pachet_kronos::fapte::Fapte;
use pachet_kronos::formulari::{self, FiltruExamene, IntrareAmestec};

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let d = std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/aur/formulari");
    let s116 = std::fs::read_to_string(d.join("s116.jsonl")).unwrap();
    let r2 = std::fs::read(d.join("r2.jsonl")).unwrap();
    let gol = FiltruExamene::gol();
    let x = IntrareAmestec { s116: &s116, r2: &r2, filtru: &gol, samanta: formulari::SAMANTA_FORMULARI4,
                             ori_r2: formulari::ORI_R2_6, sufix_id: "6" };
    let o = formulari::pas_amestec(&Fapte::nou(), &x).unwrap();
    std::fs::write(&a[1], o.antrenare.as_bytes()).unwrap();
    eprintln!("{} octeți, sha256 {}", o.antrenare.len(), pachet_kronos::sha256::sha256_hex(o.antrenare.as_bytes()));
}
