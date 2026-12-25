//! Runda a paisprezecea (2): ce arhivare și ce codări are fiecare coloană a unui fișier parquet, citit **doar din coada
//! lui** (metadatele), cu cititorul nostru Thrift (`pachet_kronos::parquet`). Intrarea: fișiere `<nume>.coada` = ultimii
//! octeți ai fișierului parquet (cel puțin metadatele + 8), luați de pe rețea cu o cerere „Range”.
//! `cargo run --release --example arhivari_parquet -- <fișier.coada>...`

use pachet_kronos::parquet::{thrift, T};

fn main() {
    let cod = ["UNCOMPRESSED", "SNAPPY", "GZIP", "LZO", "BROTLI", "LZ4", "ZSTD", "LZ4_RAW"];
    let enc = ["PLAIN", "?1", "PLAIN_DICTIONARY", "RLE", "BIT_PACKED", "DELTA_BINARY_PACKED", "DELTA_LENGTH_BYTE_ARRAY",
               "DELTA_BYTE_ARRAY", "RLE_DICTIONARY", "BYTE_STREAM_SPLIT"];
    for a in std::env::args().skip(1) {
        let b = std::fs::read(&a).unwrap();
        let n = b.len();
        assert_eq!(&b[n - 4..], b"PAR1", "{}", a);
        let l = u32::from_le_bytes(b[n - 8..n - 4].try_into().unwrap()) as usize;
        let (m, _) = thrift(&b[n - 8 - l..n - 8]).unwrap();
        let rg = m.camp(4).and_then(|x| x.lista()).unwrap();
        let randuri = m.camp(3).and_then(|x| x.int()).unwrap();
        let mut vazute: std::collections::BTreeMap<String, std::collections::BTreeSet<String>> = Default::default();
        for g in rg {
            for c in g.camp(1).and_then(|x| x.lista()).unwrap() {
                let md = c.camp(3).unwrap();
                let nume: Vec<String> = md.camp(3).and_then(|x| x.lista()).unwrap().iter()
                    .map(|p| String::from_utf8_lossy(p.bin().unwrap()).into_owned()).collect();
                let codec = md.camp(4).and_then(|x| x.int()).unwrap() as usize;
                let e: Vec<&str> = md.camp(2).and_then(|x| x.lista()).unwrap().iter()
                    .map(|x| match x { T::Int(i) => enc.get(*i as usize).copied().unwrap_or("?"), _ => "?" }).collect();
                vazute.entry(nume.join(".")).or_default().insert(format!("{} [{}]", cod.get(codec).copied().unwrap_or("?"), e.join(",")));
            }
        }
        println!("{}\t{} rânduri, {} grupuri", a.rsplit('/').next().unwrap(), randuri, rg.len());
        for (k, v) in vazute {
            println!("    {}: {}", k, v.into_iter().collect::<Vec<_>>().join(" | "));
        }
    }
}
