#![allow(dead_code)]
//! Ce folosesc împreună `verifica_noapte` și `aduna_pachet`: citirea unui dosar de pachet de pe disc (sumele socotite pe
//! bucăți, numerele nefinite ale startului numărate din mers) și judecata lui cu `pachet_kronos::noapte`.

use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};

use pachet_kronos::kgr::Kgr;
use pachet_kronos::noapte::{self, Asteptari, Fisier, Intrare, Raport};
use pachet_kronos::sha256::Sha256;

/// Cât din start se citește pentru chei și tabel.
pub const ANTET_START: u64 = 64 << 20;

/// Un fișier de pe disc: numele din pachet, suma, mărimea și calea de unde se citește.
#[derive(Clone, Debug)]
pub struct FisierDisc {
    pub f: Fisier,
    pub cale: PathBuf,
    /// Doar la `start_f32.kgr`: numerele F32 nefinite din zona de date.
    pub nefinite: Option<u64>,
}

pub fn hex(d: &[u8; 32]) -> String {
    d.iter().map(|b| format!("{:02x}", b)).collect()
}

/// SHA-256 al fișierului, citit pe bucăți; pentru start, și numerele F32 nefinite din zona de date.
pub fn suma(c: &Path, date_de_la: Option<u64>) -> Result<(String, u64), String> {
    let mut f = fs::File::open(c).map_err(|e| format!("{}: {}", c.display(), e))?;
    let mut h = Sha256::new();
    let mut buf = vec![0u8; 1 << 20];
    let mut poz = 0u64;
    let mut nef = 0u64;
    let mut rest: Vec<u8> = Vec::new();
    loop {
        let k = f.read(&mut buf).map_err(|e| format!("{}: {}", c.display(), e))?;
        if k == 0 {
            break;
        }
        h.actualizeaza(&buf[..k]);
        if let Some(d) = date_de_la {
            let a = if poz + k as u64 <= d { k } else if poz >= d { 0 } else { (d - poz) as usize };
            if a < k {
                rest.extend_from_slice(&buf[a..k]);
                let m = rest.len() / 4 * 4;
                nef += rest[..m].chunks_exact(4).filter(|x| !f32::from_le_bytes([x[0], x[1], x[2], x[3]]).is_finite()).count() as u64;
                rest.drain(..m);
            }
        }
        poz += k as u64;
    }
    Ok((hex(&h.termina()), nef))
}

/// Începutul startului (cheile și tabelul) + mărimea lui.
pub fn citeste_antet_start(c: &Path) -> Option<(Vec<u8>, u64)> {
    let m = fs::metadata(c).ok()?.len();
    let mut f = fs::File::open(c).ok()?;
    let mut b = vec![0u8; m.min(ANTET_START) as usize];
    f.read_exact(&mut b).ok()?;
    Some((b, m))
}

/// Toate fișierele obișnuite ale dosarului (în ordinea numelor), cu sumele, și subdosarele.
pub fn listeaza(d: &Path) -> Result<(Vec<FisierDisc>, Vec<String>), String> {
    let mut nume: Vec<(String, bool)> = Vec::new();
    for e in fs::read_dir(d).map_err(|e| format!("{}: {}", d.display(), e))? {
        let e = e.map_err(|e| e.to_string())?;
        let n = e.file_name().into_string().map_err(|_| String::from("un nume de fișier nu e UTF-8"))?;
        nume.push((n, e.file_type().map_err(|e| e.to_string())?.is_dir()));
    }
    nume.sort();
    let mut fisiere = Vec::new();
    let mut subdosare = Vec::new();
    for (n, dir) in nume {
        if dir {
            subdosare.push(n);
            continue;
        }
        let c = d.join(&n);
        let marime = fs::metadata(&c).map_err(|e| e.to_string())?.len();
        let date_start = if n == "start_f32.kgr" {
            citeste_antet_start(&c).and_then(|(b, m)| Kgr::citeste_antet(&b, m).ok()).map(|k| k.inceput_date as u64)
        } else {
            None
        };
        let (s, nef) = suma(&c, date_start)?;
        fisiere.push(FisierDisc { f: Fisier { nume: n, marime, sha256: s }, cale: c, nefinite: date_start.map(|_| nef) });
    }
    Ok((fisiere, subdosare))
}

/// Judecă pachetul format din fișierele date (pot veni din dosare diferite).
pub fn judeca(fisiere: &[FisierDisc], subdosare: Vec<String>, ast: Asteptari) -> Raport {
    let cale = |n: &str| fisiere.iter().find(|f| f.f.nume == n).map(|f| f.cale.clone());
    let citeste = |n: &str| cale(n).and_then(|c| fs::read(c).ok());
    let (sume, fe, re, ix) = (citeste("SHA256SUMS"), citeste("ferestre.bin"), citeste("reteta.json"), citeste("index.json"));
    let start = cale("start_f32.kgr").and_then(|c| citeste_antet_start(&c));
    let nefinite = fisiere.iter().find(|f| f.f.nume == "start_f32.kgr").and_then(|f| f.nefinite);
    let i = Intrare {
        fisiere: fisiere.iter().map(|f| f.f.clone()).collect(), subdosare, sume: sume.as_deref(), ferestre: fe.as_deref(),
        reteta: re.as_deref(), index: ix.as_deref(), start_antet: start.as_ref().map(|(b, _)| &b[..]), start_nefinite: nefinite,
        asteptari: ast,
    };
    noapte::verifica(&i)
}

/// Rândurile raportului pe ecran.
pub fn tipareste(r: &Raport) {
    for b in &r.bune {
        println!("  bun    {}", b);
    }
    for b in &r.atentie {
        println!("  ATENȚIE {}", b);
    }
    for b in &r.refuzuri {
        println!("  REFUZ  {}", b);
    }
}

/// Așteptările nopții din argumente: `--minute M`, `--forma LxE`, `--vocabular V` (implicit 16.384, al plăcii; `0` = nu
/// se cere), `--start <sha>`, `--ferestre <sha>` (sumele hotărâte, ≥ 8 cifre hex), `--pasi N` (pașii rândului).
pub fn asteptari(a: &[String]) -> Result<Asteptari, String> {
    let arg = |n: &str| a.iter().position(|x| x == n).and_then(|i| a.get(i + 1)).cloned();
    let mut ast = Asteptari { vocabular: Some(noapte::VOCABULAR_PLACA), ..Asteptari::default() };
    if let Some(v) = arg("--vocabular") {
        let v: u64 = v.parse().map_err(|_| "--vocabular: aștept un număr întreg")?;
        ast.vocabular = if v == 0 { None } else { Some(v) };
    }
    for (o, loc) in [("--start", &mut ast.start), ("--ferestre", &mut ast.ferestre)] {
        if let Some(v) = arg(o) {
            let c = v.trim().trim_end_matches('…');
            if c.len() < 8 || !c.bytes().all(|b| b.is_ascii_hexdigit()) {
                return Err(format!("{}: aștept suma hotărâtă, cel puțin 8 cifre hex (de ex. 98c154eb)", o));
            }
            *loc = Some(c.to_string());
        }
    }
    if let Some(p) = arg("--pasi") {
        ast.pasi = Some(p.parse().map_err(|_| "--pasi: aștept un număr întreg")?);
    }
    if let Some(m) = arg("--minute") {
        ast.minute = Some(m.parse::<f64>().map_err(|_| "--minute: aștept un număr")?);
    }
    if let Some(f) = arg("--forma") {
        let (l, e) = f.split_once(['x', 'X', '×']).ok_or("--forma: aștept straturi x lățime, de ex. 12x768")?;
        ast.forma = Some((l.trim().parse().map_err(|_| "--forma: straturi")?, e.trim().parse().map_err(|_| "--forma: lățime")?));
    }
    Ok(ast)
}

/// Argumentele care nu sunt opțiuni (și nici valoarea unei opțiuni).
pub fn pozitionale(a: &[String]) -> Vec<String> {
    let mut out = Vec::new();
    let mut i = 1;
    while i < a.len() {
        if a[i].starts_with("--") {
            i += 2;
        } else {
            out.push(a[i].clone());
            i += 1;
        }
    }
    out
}
