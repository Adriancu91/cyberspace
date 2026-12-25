//! `numara_pachet`: numărările „ce urmează după ultimele 1 … 4 simboluri”, din exact ferestrele văzute ale unui pachet,
//! scrise pe felii `MEMFELv1` (formatul lui `e25-memoria`), cu memorie mărginită (FORMAT.md §31).
//!
//! ```text
//! cargo run --release --bin numara_pachet -- --pachet <dosar cu ferestre.bin> --sir <dosar cu index.json + bucăți>
//!     --iesire <dosar nou> [--pasi N | --vazute M] [--pozitii-felie 16777216] [--v 16384] [--k 4]
//!     [--lungime L] [--margine-s229]
//! ```
//! - `--pasi N`: primii N pași (N × adunare × lot ferestre, în ordinea din `ferestre.bin`); `--vazute M`: primele M
//!   ferestre; fără ele: toate.
//! - `--lungime`: lungimea ferestrei; implicit context + K din antetul lui `ferestre.bin` (516 la pachetele de noapte).
//! - `--margine-s229`: pozițiile p < 13 ale șirului nu se numără (ca `unelte/a2_memoria_numarata.py`); implicit toate.
//!
//! Ies: `felie_NNNNN.mfel` (una pe bucată de `--pozitii-felie` poziții ale șirului) și `manifest.json` (parametrii,
//! sumele intrărilor, pozițiile și vederile fiecărei felii, înregistrările, octeții, SHA-256, secundele). Unirea lor într-un
//! tabel `MEMNUMv2`: `numarari` (`cargo run --release --example unealta -- uneste <taieri> <iesire.tab> <felii…>`).
//! Memoria: ~24 de octeți pe poziția unei felii (+ începuturile ferestrelor, 8 octeți pe fereastră).
//!
//! **Tabelul tăiat direct, fără felii** (runda a treisprezecea, FORMAT.md §33):
//! ```text
//! numara_pachet --pachet … --sir … --iesire <dosar nou> --taiat <regula> [--ram-mb 2048] [restul ca mai sus]
//! ```
//! `<regula>`: „-” (netăiat) sau de ex. „s3,t” (a34 + b), „s2,t” (a234 + b), „s3,p8,t” — ca la unealta lui `e25-memoria`.
//! Iese `tabel.memnum2` (`MEMNUMv2`, același fișier la octet ca unirea feliilor cu aceeași regulă) + `manifest.json`.
//! Memoria: ~16 octeți pe intrare a celui mai mare interval (cel mult `--ram-mb`, afară de un simbol singur mai mare)
//! + tampoanele; discul: tabelul, plus tablourile lui cât se lipesc.

use std::fs;
use std::io::{Read, Seek, SeekFrom};
use std::path::{Path, PathBuf};
use std::time::Instant;

use pachet_kronos::bucati::{self, Tip};
use pachet_kronos::kfe1::Ferestre;
use pachet_kronos::numara::{self, Param, Vederi};
use pachet_kronos::numara_taiat::{self, Taieri};
use pachet_kronos::sha256::Sha256;
use std::io::{BufWriter, Write};
use pachet_kronos::sha256::sha256_hex;

fn arg(a: &[String], nume: &str) -> Option<String> {
    a.iter().position(|x| x == nume).and_then(|i| a.get(i + 1)).cloned()
}

fn nr(a: &[String], nume: &str) -> Result<Option<u64>, String> {
    match arg(a, nume) {
        None => Ok(None),
        Some(x) => x.parse::<u64>().map(Some).map_err(|_| format!("{}: nu e un număr întreg ≥ 0", nume)),
    }
}

fn citeste(p: &Path) -> Result<Vec<u8>, String> {
    fs::read(p).map_err(|e| format!("{}: {}", p.display(), e))
}

/// Simbolurile [a, b) ale șirului, din bucățile de pe disc (fără să citească tot șirul).
fn simboluri(dosar: &Path, ix: &bucati::Index, a: u64, b: u64) -> Result<Vec<u16>, String> {
    let w = ix.tip.octeti() as u64;
    let mut out = Vec::with_capacity((b - a) as usize);
    for bu in &ix.bucati {
        let (lo, hi) = (a.max(bu.inceput), b.min(bu.inceput + bu.simboluri));
        if lo >= hi {
            continue;
        }
        let cale = dosar.join(&bu.fisier);
        let mut f = fs::File::open(&cale).map_err(|e| format!("{}: {}", cale.display(), e))?;
        f.seek(SeekFrom::Start((lo - bu.inceput) * w)).map_err(|e| e.to_string())?;
        let mut o = vec![0u8; ((hi - lo) * w) as usize];
        f.read_exact(&mut o).map_err(|e| format!("{}: {}", cale.display(), e))?;
        for c in o.chunks_exact(w as usize) {
            let x = match ix.tip {
                Tip::Int16 => i16::from_le_bytes([c[0], c[1]]) as i64,
                Tip::Int32 => i32::from_le_bytes([c[0], c[1], c[2], c[3]]) as i64,
            };
            if !(0..65536).contains(&x) {
                return Err(format!("simbolul {} nu încape pe 16 biți", x));
            }
            out.push(x as u16);
        }
    }
    if out.len() as u64 != b - a {
        return Err(String::from("bucățile din index nu acoperă șirul"));
    }
    Ok(out)
}

fn json_text(s: &str) -> String {
    let mut o = String::from("\"");
    for ch in s.chars() {
        match ch {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            c if (c as u32) < 0x20 => o.push_str(&format!("\\u{:04x}", c as u32)),
            c => o.push(c),
        }
    }
    o.push('"');
    o
}

fn ruleaza(a: &[String]) -> Result<(), String> {
    let pachet = PathBuf::from(arg(a, "--pachet").ok_or("lipsește --pachet")?);
    let sir = PathBuf::from(arg(a, "--sir").ok_or("lipsește --sir")?);
    let iesire = PathBuf::from(arg(a, "--iesire").ok_or("lipsește --iesire")?);
    if iesire.exists() {
        return Err(format!("{} există deja (nu scriu peste)", iesire.display()));
    }
    let t0 = Instant::now();
    let fe_cale = pachet.join("ferestre.bin");
    let fe_octeti = citeste(&fe_cale)?;
    let fe = Ferestre::citeste(&fe_octeti)?;
    let pe_pas = fe.adunare as u64 * fe.lot as u64;
    let total = fe.inceputuri.len() as u64;
    let vazute = match (nr(a, "--pasi")?, nr(a, "--vazute")?) {
        (Some(_), Some(_)) => return Err(String::from("--pasi și --vazute nu merg împreună")),
        (Some(p), None) => p.checked_mul(pe_pas).ok_or("prea mulți pași")?,
        (None, Some(m)) => m,
        (None, None) => total,
    };
    if vazute > total {
        return Err(format!("pachetul are doar {} ferestre (cerute {})", total, vazute));
    }
    let lungime = nr(a, "--lungime")?.unwrap_or(fe.context as u64 + fe.k as u64);
    let p = Param {
        v: nr(a, "--v")?.unwrap_or(16384) as u32,
        k: nr(a, "--k")?.unwrap_or(4) as usize,
        margine: if a.iter().any(|x| x == "--margine-s229") { numara::MARGINE_S229 } else { 0 },
    };
    let pozitii = nr(a, "--pozitii-felie")?.unwrap_or(1 << 24);
    let ix = bucati::citeste_index(&citeste(&sir.join("index.json"))?)?;
    let n = ix.simboluri_total;
    let vederi = Vederi::noi(&fe.inceputuri[..vazute as usize], lungime)?;
    if vederi.capat() > n {
        return Err(format!("o fereastră trece de capătul șirului ({} > {} simboluri)", vederi.capat(), n));
    }
    if let Some(regula) = arg(a, "--taiat") {
        let t = Taieri::din_text(&regula)?;
        let ram = nr(a, "--ram-mb")?.unwrap_or(2048).max(1);
        fs::create_dir_all(&iesire).map_err(|e| format!("{}: {}", iesire.display(), e))?;
        return taiat(&pachet, &sir, &iesire, &ix, &vederi, p, t, &regula, ram, &fe_octeti, total, pe_pas, vazute, lungime, t0);
    }
    fs::create_dir_all(&iesire).map_err(|e| format!("{}: {}", iesire.display(), e))?;
    let mut randuri = Vec::new();
    let mut v_tot = 0u64;
    let mut rec_tot = [0u64; numara::KMAX];
    let mut octeti_tot = 0u64;
    let g = numara::granite(n, pozitii);
    for (j, &(fa, fb)) in g.iter().enumerate() {
        let t = Instant::now();
        let de_la = fa - fa.min(p.k as u64);
        let s = simboluri(&sir, &ix, de_la, fb)?;
        let f = numara::felie(&s, de_la, fa, fb, &vederi, p, v_tot)?;
        let nume = format!("felie_{:05}.mfel", j);
        fs::write(iesire.join(&nume), &f.octeti).map_err(|e| format!("{}: {}", nume, e))?;
        randuri.push(format!(
            "    {{\"fisier\": {}, \"pozitii\": [{}, {}], \"vederi\": [{}, {}], \"inregistrari\": [{}], \"octeti\": {}, \"sha256\": {}, \"secunde\": {:.3}}}",
            json_text(&nume), fa, fb, v_tot, v_tot + f.vederi,
            f.inregistrari.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(", "),
            f.octeti.len(), json_text(&sha256_hex(&f.octeti)), t.elapsed().as_secs_f64()));
        v_tot += f.vederi;
        for o in 0..numara::KMAX {
            rec_tot[o] += f.inregistrari[o];
        }
        octeti_tot += f.octeti.len() as u64;
        eprintln!("felia {}/{}: poziții {}…{}, {} octeți, {:.1} s", j + 1, g.len(), fa, fb, f.octeti.len(),
                  t.elapsed().as_secs_f64());
    }
    let m = format!(
        "{{\n  \"ce_este\": {},\n  \"format_felii\": \"MEMFELv1 (echipa-25/e25-memoria/FORMAT.md); a / b din antet = vederi\",\n  \"pachet\": {},\n  \"sha256_ferestre\": {},\n  \"sir\": {},\n  \"sha256_tot_sir\": {},\n  \"simboluri_sir\": {},\n  \"ferestre_pachet\": {},\n  \"ferestre_pe_pas\": {},\n  \"vazute\": {},\n  \"lungime_fereastra\": {},\n  \"v\": {},\n  \"k\": {},\n  \"margine\": {},\n  \"pozitii_felie\": {},\n  \"vederi\": {},\n  \"inregistrari\": [{}],\n  \"octeti_felii\": {},\n  \"secunde\": {:.3},\n  \"felii\": [\n{}\n  ]\n}}\n",
        json_text("numărările ferestrelor văzute (ca S229, unelte/a2_memoria_numarata.py), pe felii"),
        json_text(&pachet.to_string_lossy()), json_text(&sha256_hex(&fe_octeti)), json_text(&sir.to_string_lossy()),
        json_text(&ix.sha256_tot), n, total, pe_pas, vazute, lungime, p.v, p.k, p.margine, pozitii, v_tot,
        rec_tot.iter().map(|x| x.to_string()).collect::<Vec<_>>().join(", "), octeti_tot,
        t0.elapsed().as_secs_f64(), randuri.join(",\n"));
    fs::write(iesire.join("manifest.json"), m).map_err(|e| e.to_string())?;
    // ce s-a scris se recitește și se verifică (suma, ordinea, unigramele)
    for (j, _) in g.iter().enumerate() {
        let c = iesire.join(format!("felie_{:05}.mfel", j));
        numara::verifica_felie(&citeste(&c)?).map_err(|e| format!("{}: {}", c.display(), e))?;
    }
    eprintln!("gata: {} felii, {} vederi, {} octeți, {:.1} s", g.len(), v_tot, octeti_tot, t0.elapsed().as_secs_f64());
    Ok(())
}

/// Șirul citit din bucățile de pe disc.
struct SirDisc<'a> {
    dosar: &'a Path,
    ix: &'a bucati::Index,
    citite: u64,
}

impl numara_taiat::Sir for SirDisc<'_> {
    fn citeste(&mut self, de_la: u64, out: &mut [u16]) -> Result<(), String> {
        let s = simboluri(self.dosar, self.ix, de_la, de_la + out.len() as u64)?;
        out.copy_from_slice(&s);
        self.citite += out.len() as u64;
        Ok(())
    }
}

/// Tablourile scrise pe disc, câte un fișier temporar pe (nivel, tablou).
struct TablouriDisc {
    dosar: PathBuf,
    f: Vec<Option<BufWriter<fs::File>>>,
}

impl TablouriDisc {
    fn cale(&self, nivel: usize, tablou: usize) -> PathBuf {
        self.dosar.join(format!("tmp_{}_{}.bin", nivel, tablou))
    }
}

impl numara_taiat::Tablouri for TablouriDisc {
    fn adauga(&mut self, nivel: usize, tablou: usize, octeti: &[u8]) -> Result<(), String> {
        let i = (nivel - 1) * 6 + tablou;
        while self.f.len() <= i {
            self.f.push(None);
        }
        if self.f[i].is_none() {
            let c = self.cale(nivel, tablou);
            let fi = fs::File::create(&c).map_err(|e| format!("{}: {}", c.display(), e))?;
            self.f[i] = Some(BufWriter::with_capacity(1 << 20, fi));
        }
        self.f[i].as_mut().unwrap().write_all(octeti).map_err(|e| e.to_string())
    }
}

/// SHA-256 al unui fișier, citit pe bucăți (fără să-l țină în memorie).
fn suma_fisier(c: &Path) -> Result<String, String> {
    let mut f = fs::File::open(c).map_err(|e| format!("{}: {}", c.display(), e))?;
    let mut h = Sha256::new();
    let mut buf = vec![0u8; 1 << 20];
    loop {
        let k = f.read(&mut buf).map_err(|e| e.to_string())?;
        if k == 0 {
            break;
        }
        h.actualizeaza(&buf[..k]);
    }
    Ok(h.termina().iter().map(|b| format!("{:02x}", b)).collect())
}

/// Memoria de vârf a procesului (VmHWM din /proc/self/status), în MB; 0 dacă nu se poate citi.
fn varf_mb() -> f64 {
    fs::read_to_string("/proc/self/status").ok().and_then(|s| {
        s.lines().find(|l| l.starts_with("VmHWM:")).and_then(|l| l.split_whitespace().nth(1)?.parse::<f64>().ok())
    }).map_or(0.0, |kb| kb / 1024.0)
}

#[allow(clippy::too_many_arguments)]
fn taiat(pachet: &Path, sir: &Path, iesire: &Path, ix: &bucati::Index, vederi: &Vederi, p: Param, t: Taieri,
         regula: &str, ram_mb: u64, fe_octeti: &[u8], total: u64, pe_pas: u64, vazute: u64, lungime: u64,
         t0: Instant) -> Result<(), String> {
    let buget = ram_mb * 1024 * 1024 / 16;
    let mut sd = SirDisc { dosar: sir, ix, citite: 0 };
    let mut td = TablouriDisc { dosar: iesire.to_path_buf(), f: Vec::new() };
    let r = numara_taiat::numara_taiat(&mut sd, ix.simboluri_total, vederi, p, t, buget, 1 << 22, &mut td)?;
    for f in td.f.iter_mut().flatten() {
        f.flush().map_err(|e| e.to_string())?;
    }
    td.f.clear();
    let t_numarare = t0.elapsed().as_secs_f64();
    // lipirea: antetul la sfârșit, suma din mers; fiecare tablou temporar se șterge după ce e copiat
    let cale = iesire.join("tabel.memnum2");
    let mut out = BufWriter::with_capacity(1 << 20, fs::File::create(&cale).map_err(|e| format!("{}: {}", cale.display(), e))?);
    let mut h = Sha256::new();
    out.write_all(&[0u8; numara_taiat::INCEPUT2]).map_err(|e| e.to_string())?;
    let u = r.uni_octeti();
    h.actualizeaza(&u);
    out.write_all(&u).map_err(|e| e.to_string())?;
    let mut disc_varf = 0u64;
    let mut scris = (numara_taiat::INCEPUT2 + u.len()) as u64;
    let mut buf = vec![0u8; 1 << 20];
    for (nivel, tb) in r.ordine() {
        let c = td.cale(nivel, tb);
        let m = r.marime(nivel, tb);
        let mut f = fs::File::open(&c).map_err(|e| format!("{}: {}", c.display(), e))?;
        if f.metadata().map_err(|e| e.to_string())?.len() != m {
            return Err(format!("{}: altă mărime decât {}", c.display(), m));
        }
        loop {
            let k = f.read(&mut buf).map_err(|e| e.to_string())?;
            if k == 0 {
                break;
            }
            h.actualizeaza(&buf[..k]);
            out.write_all(&buf[..k]).map_err(|e| e.to_string())?;
        }
        let z = ((m + 7) & !7) - m;
        h.actualizeaza(&vec![0u8; z as usize]);
        out.write_all(&vec![0u8; z as usize]).map_err(|e| e.to_string())?;
        scris += m + z;
        // vârful discului: tabelul scris până aici + tablourile încă neșterse (cu cel de acum)
        let mut rest_tmp = 0u64;
        for (n2, t2) in r.ordine() {
            if let Ok(md) = fs::metadata(td.cale(n2, t2)) {
                rest_tmp += md.len();
            }
        }
        disc_varf = disc_varf.max(scris + rest_tmp);
        drop(f);
        fs::remove_file(&c).map_err(|e| e.to_string())?;
    }
    let suma = h.termina();
    let mut fi = out.into_inner().map_err(|e| e.to_string())?;
    fi.seek(SeekFrom::Start(0)).map_err(|e| e.to_string())?;
    fi.write_all(&r.antet(&suma)).map_err(|e| e.to_string())?;
    fi.sync_all().map_err(|e| e.to_string())?;
    drop(fi);
    let lung = fs::metadata(&cale).map_err(|e| e.to_string())?.len();
    if lung != r.octeti_fisier() || scris != lung {
        return Err(format!("tabelul are {} octeți, așteptam {}", lung, r.octeti_fisier()));
    }
    let secunde = t0.elapsed().as_secs_f64();
    let lista = |x: &[u64]| x[..r.k].iter().map(|y| y.to_string()).collect::<Vec<_>>().join(", ");
    let hex: String = suma.iter().map(|b| format!("{:02x}", b)).collect();
    let m = format!(
        "{{\n  \"ce_este\": {},\n  \"format\": \"MEMNUMv2 (echipa-25/e25-memoria/FORMAT.md, Versiunea 2); N = vederi\",\n  \"pachet\": {},\n  \"sha256_ferestre\": {},\n  \"sir\": {},\n  \"sha256_tot_sir\": {},\n  \"simboluri_sir\": {},\n  \"ferestre_pachet\": {},\n  \"ferestre_pe_pas\": {},\n  \"vazute\": {},\n  \"lungime_fereastra\": {},\n  \"v\": {},\n  \"k\": {},\n  \"margine\": {},\n  \"taieri\": {{\"regula\": {}, \"singur_de_la\": {}, \"primele\": {}, \"trepte\": {}}},\n  \"ram_mb_buget\": {},\n  \"vederi\": {},\n  \"intrari\": [{}],\n  \"intervale\": {},\n  \"varf_intrari_interval\": {},\n  \"simboluri_citite\": {},\n  \"contexte\": [{}],\n  \"perechi\": [{}],\n  \"octeti\": {},\n  \"octeti_pe_vedere\": {:.4},\n  \"sha256_continut\": {},\n  \"sha256_fisier\": {},\n  \"disc_varf\": {},\n  \"ram_varf_mb\": {:.1},\n  \"secunde_numarare\": {:.3},\n  \"secunde\": {:.3}\n}}\n",
        json_text("tabelul tăiat al ferestrelor văzute (ca S229, unelte/a2_memoria_numarata.py), direct din pachet"),
        json_text(&pachet.to_string_lossy()), json_text(&sha256_hex(fe_octeti)), json_text(&sir.to_string_lossy()),
        json_text(&ix.sha256_tot), ix.simboluri_total, total, pe_pas, vazute, lungime, p.v, p.k, p.margine,
        json_text(regula), t.singur_de_la, t.primele, t.trepte, ram_mb, r.n, lista(&r.intrari), r.intervale.len(),
        r.varf_intrari, sd.citite, lista(&r.nctx), lista(&r.npair), lung,
        if r.n > 0 { lung as f64 / r.n as f64 } else { 0.0 }, json_text(&hex),
        json_text(&suma_fisier(&cale)?), disc_varf, varf_mb(), t_numarare, secunde);
    fs::write(iesire.join("manifest.json"), m).map_err(|e| e.to_string())?;
    eprintln!("gata: {} ({} octeți, {:.3} pe vedere), {} intervale, {:.1} s, RAM vârf {:.0} MB", cale.display(), lung,
              if r.n > 0 { lung as f64 / r.n as f64 } else { 0.0 }, r.intervale.len(), secunde, varf_mb());
    Ok(())
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if let Err(e) = ruleaza(&a) {
        eprintln!("eroare: {}", e);
        std::process::exit(1);
    }
}
