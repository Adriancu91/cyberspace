//! Runda a paisprezecea (2): o coloană text dintr-un fișier parquet întreg (adus pe disc), cu cititorul nostru:
//! câte valori, câți octeți și SHA-256 (lungime u32 LE + octeți), ca `proba/parquet_tot.py` (pyarrow).
//! `cargo run --release --example parquet_tot -- <fișier.parquet> <coloana>...`

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let b = std::fs::read(&a[1]).unwrap();
    for col in &a[2..] {
        let t = std::time::Instant::now();
        let v = pachet_kronos::parquet::coloana_text(&b, col).unwrap();
        let mut h = pachet_kronos::sha256::Sha256::new();
        let mut oct = 0usize;
        for x in &v {
            h.actualizeaza(&(x.len() as u32).to_le_bytes());
            h.actualizeaza(x);
            oct += x.len();
        }
        let s: String = h.termina().iter().map(|b| format!("{:02x}", b)).collect();
        println!("{}: {} valori, {} octeți, sha256 {} ({:.2} s)", col, v.len(), oct, s, t.elapsed().as_secs_f64());
    }
}
