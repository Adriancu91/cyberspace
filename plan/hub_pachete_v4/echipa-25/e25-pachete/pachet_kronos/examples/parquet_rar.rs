//! Runda a paisprezecea (2): proba cititorului pe fișiere parquet adevărate prea mari ca să le aducem întregi
//! (FineWeb-2 `ron_Latn`, 4,8 GB fiecare, ZSTD): doar coada (metadatele) și bucățile câtorva grupuri de rânduri.
//! ```text
//! parquet_rar intervale <coada> <marime> <coloana> <grupuri: 0,1,2>         → „start lungime” pe rând, de adus cu Range
//! parquet_rar citeste   <coada> <marime> <coloana> <grupuri> <start:fișier>...  → câte valori și SHA-256 (lungime u32 LE + octeți)
//! ```

use pachet_kronos::parquet::{coloana_text_din, thrift, Rar};
use pachet_kronos::sha256::Sha256;

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let coada = std::fs::read(&a[2]).unwrap();
    let marime: usize = a[3].parse().unwrap();
    let col = &a[4];
    let grupuri: Vec<usize> = a[5].split(',').map(|x| x.parse().unwrap()).collect();
    let n = coada.len();
    let l = u32::from_le_bytes(coada[n - 8..n - 4].try_into().unwrap()) as usize;
    let (m, _) = thrift(&coada[n - 8 - l..n - 8]).unwrap();
    if a[1] == "intervale" {
        let rg = m.camp(4).and_then(|x| x.lista()).unwrap();
        for &g in &grupuri {
            for c in rg[g].camp(1).and_then(|x| x.lista()).unwrap() {
                let md = c.camp(3).unwrap();
                let p = md.camp(3).and_then(|x| x.lista()).unwrap();
                if p.len() == 1 && p[0].bin() == Some(col.as_bytes()) {
                    let mut st = md.camp(9).and_then(|x| x.int()).unwrap();
                    if let Some(d) = md.camp(11).and_then(|x| x.int()).filter(|&d| d > 0) {
                        st = st.min(d);
                    }
                    let lung = md.camp(7).and_then(|x| x.int()).unwrap(); // total_compressed_size
                    println!("{} {}", st, lung);
                }
            }
        }
        return;
    }
    let date: Vec<(usize, Vec<u8>)> = a[6..].iter().map(|x| {
        let (s, f) = x.split_once(':').unwrap();
        (s.parse().unwrap(), std::fs::read(f).unwrap())
    }).collect();
    let mut bucati: Vec<(usize, &[u8])> = date.iter().map(|(s, b)| (*s, &b[..])).collect();
    bucati.push((marime - n, &coada[..]));
    let v = coloana_text_din(&m, &Rar { bucati }, col, Some(&grupuri)).unwrap();
    let mut h = Sha256::new();
    let mut oct = 0usize;
    for x in &v {
        h.actualizeaza(&(x.len() as u32).to_le_bytes());
        h.actualizeaza(x);
        oct += x.len();
    }
    let s: String = h.termina().iter().map(|b| format!("{:02x}", b)).collect();
    println!("{} valori, {} octeți, sha256 {}", v.len(), oct, s);
}
