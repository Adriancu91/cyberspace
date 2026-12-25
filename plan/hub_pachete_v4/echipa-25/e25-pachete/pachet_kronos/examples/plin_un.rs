//! Unealtă de lucru (runda 18, lista M-61): wikitext pe intrarea standard → textul desfacerii pline pe ieșire.
//! `cargo run --release --example plin_un < articol.wikitext`
use std::io::Read;
fn main() {
    let mut s = String::new();
    std::io::stdin().read_to_string(&mut s).unwrap();
    let d = pachet_kronos::plin::desface_plin(&s);
    print!("{}", d.text);
}
