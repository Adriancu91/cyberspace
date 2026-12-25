//! Unealta de probă (cu std) pentru crate-ul `numarari`. Scrisă de noi.
//!   unealta construieste <simb.bin u16> <V> <K> <n_max> <iesire.tab>
//!   unealta prob <tab> <cerere.bin u16> <alfa> <iesire.f64>   (p a simbolului adevărat, poziție cu poziție)
//!   unealta dist <tab> <cerere.bin u16> <alfa> <n_poz> <iesire.f64>  (distribuția întreagă la primele n_poz poziții)
//!   unealta masoara <tab> <cerere.bin u16> <alfa> <repetari>
//! v2 (SIM-T): construieste2 / prob2 / prob_fer2 / dist2 / masoara2 (aceleași argumente, plus
//! <taieri> la construire: „-” sau de ex. „s3,p8,t” = singur_de_la 3, primele 8, trepte; „m” = masa tăiată trece la coborâre), și
//!   unealta felii <simb.bin> <V> <K> <n_max> <marime_felie> <dosar>   (scrie feliile pe disc)
//!   unealta uneste <taieri> <iesire.tab> <felie>...                    (le unește citind din fișiere)
use numarari::v2::Sursa;
use numarari::{construieste, construieste2, uneste, Tabel, Tabel2, Taieri};
use std::io::{Read, Seek, SeekFrom};

fn taieri(s: &str) -> Taieri {
    let mut t = Taieri::NIMIC;
    if s != "-" {
        for p in s.split(',') {
            match &p[..1] {
                "s" => t.singur_de_la = p[1..].parse().unwrap(),
                "p" => t.primele = p[1..].parse().unwrap(),
                "t" => t.trepte = true,
                "m" => t.masa = true,
                _ => panic!("tăiere necunoscută"),
            }
        }
    }
    t
}

/// Memoria de vârf a procesului (VmHWM din /proc/self/status), în MB.
fn varf_mb() -> f64 {
    let s = std::fs::read_to_string("/proc/self/status").unwrap_or_default();
    for l in s.lines() {
        if let Some(r) = l.strip_prefix("VmHWM:") {
            return r
                .trim()
                .trim_end_matches("kB")
                .trim()
                .parse::<f64>()
                .unwrap_or(0.0)
                / 1024.0;
        }
    }
    0.0
}

struct Fisier(std::fs::File, u64);
impl Sursa for Fisier {
    fn citeste(&mut self, poz: u64, buf: &mut [u8]) -> Result<(), numarari::Eroare> {
        self.0
            .seek(SeekFrom::Start(poz))
            .map_err(|_| numarari::Eroare::Lungime)?;
        self.0
            .read_exact(buf)
            .map_err(|_| numarari::Eroare::Lungime)
    }
    fn lungime(&mut self) -> u64 {
        self.1
    }
}
use std::time::Instant;

fn citeste_simb(cale: &str) -> Vec<u16> {
    let b = std::fs::read(cale).expect("citire");
    b.chunks_exact(2)
        .map(|c| u16::from_le_bytes([c[0], c[1]]))
        .collect()
}

fn scrie_f64(cale: &str, v: &[f64]) {
    let mut b = Vec::with_capacity(8 * v.len());
    for x in v {
        b.extend_from_slice(&x.to_le_bytes());
    }
    std::fs::write(cale, b).expect("scriere");
}

fn ctx(q: &[u16], i: usize, k: usize) -> &[u16] {
    &q[i.saturating_sub(k)..i]
}

fn median(mut v: Vec<f64>) -> f64 {
    v.sort_by(|a, b| a.partial_cmp(b).unwrap());
    v[v.len() / 2]
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    match a[1].as_str() {
        "construieste" => {
            let mut s = citeste_simb(&a[2]);
            let v: u32 = a[3].parse().unwrap();
            let k: usize = a[4].parse().unwrap();
            let n: usize = a[5].parse().unwrap();
            s.truncate(n);
            let t0 = Instant::now();
            let f = construieste(&s, v, k).expect("construire");
            let dt = t0.elapsed().as_secs_f64();
            std::fs::write(&a[6], &f).unwrap();
            let t = Tabel::deschide(&f).unwrap();
            let mut niv = String::new();
            for o in 1..=k {
                let (c, p) = t.marime_nivel(o);
                niv += &format!("{{\"k\":{},\"contexte\":{},\"perechi\":{}}},", o, c, p);
            }
            niv.pop();
            println!(
                "{{\"simboluri\":{},\"V\":{},\"K\":{},\"octeti\":{},\"secunde_construire\":{:.4},\"niveluri\":[{}]}}",
                s.len(), v, k, f.len(), dt, niv
            );
        }
        "construieste2" => {
            let mut s = citeste_simb(&a[2]);
            let v: u32 = a[3].parse().unwrap();
            let k: usize = a[4].parse().unwrap();
            let n: usize = a[5].parse().unwrap();
            let t = taieri(&a[6]);
            s.truncate(n);
            let t0 = Instant::now();
            let f = construieste2(&s, v, k, t).expect("construire");
            let dt = t0.elapsed().as_secs_f64();
            std::fs::write(&a[7], &f).unwrap();
            println!("{}", info2(&f, s.len(), dt, varf_mb()));
        }
        "felii" => {
            // citește din fișier doar bucata fiecărei felii (plus cel mult K simboluri dinainte)
            let mut fis = std::fs::File::open(&a[2]).unwrap();
            let n_fis = (fis.metadata().unwrap().len() / 2) as usize;
            let v: u32 = a[3].parse().unwrap();
            let k: usize = a[4].parse().unwrap();
            let n: usize = a[5].parse::<usize>().unwrap().min(n_fis);
            let m: usize = a[6].parse().unwrap();
            let t0 = Instant::now();
            let (mut i, mut j, mut oct) = (0usize, 0usize, 0usize);
            while i < n || (n == 0 && j == 0) {
                let b = (i + m).min(n);
                let i0 = i.saturating_sub(k);
                let mut buf = vec![0u8; 2 * (b - i0)];
                fis.seek(SeekFrom::Start(2 * i0 as u64)).unwrap();
                fis.read_exact(&mut buf).unwrap();
                let buc: Vec<u16> = buf
                    .chunks_exact(2)
                    .map(|c| u16::from_le_bytes([c[0], c[1]]))
                    .collect();
                drop(buf);
                let f = numarari::v2::felie_la(&buc, i0, i, b, v, k).expect("felie");
                oct += f.len();
                std::fs::write(format!("{}/felie-{:05}.fel", a[7], j), &f).unwrap();
                i = b;
                j += 1;
            }
            println!(
                "{{\"felii\":{},\"octeti_felii\":{},\"secunde\":{:.3},\"varf_mb\":{:.1}}}",
                j,
                oct,
                t0.elapsed().as_secs_f64(),
                varf_mb()
            );
        }
        "uneste" => {
            let t = taieri(&a[2]);
            let mut surse: Vec<Fisier> = a[4..]
                .iter()
                .map(|c| {
                    let f = std::fs::File::open(c).unwrap();
                    let l = f.metadata().unwrap().len();
                    Fisier(f, l)
                })
                .collect();
            let t0 = Instant::now();
            let f = uneste(&mut surse, t).expect("unire");
            let dt = t0.elapsed().as_secs_f64();
            std::fs::write(&a[3], &f).unwrap();
            let n = Tabel2::deschide(&f).unwrap().n() as usize;
            println!("{}", info2(&f, n, dt, varf_mb()));
        }
        "prob2" => {
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel2::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let p: Vec<f64> = (0..q.len())
                .map(|i| t.prob(ctx(&q, i, t.k()), q[i], alfa))
                .collect();
            scrie_f64(&a[5], &p);
        }
        "prob_fer2" => {
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel2::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let w: usize = a[5].parse().unwrap();
            let p: Vec<f64> = (0..q.len())
                .map(|i| {
                    let s = (i / w) * w;
                    let lo = s.max(i.saturating_sub(t.k()));
                    t.prob(&q[lo..i], q[i], alfa)
                })
                .collect();
            scrie_f64(&a[6], &p);
        }
        "dist2" => {
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel2::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let n: usize = a[5].parse().unwrap();
            let mut tot = Vec::new();
            let mut d = vec![0.0; t.v()];
            for i in 0..n.min(q.len()) {
                t.distributie(ctx(&q, i, t.k()), alfa, &mut d);
                tot.extend_from_slice(&d);
            }
            scrie_f64(&a[6], &tot);
        }
        "masoara2" => {
            let f = std::fs::read(&a[2]).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let rep: usize = a[5].parse().unwrap();
            let t0 = Instant::now();
            let t = Tabel2::deschide(&f).unwrap();
            let s_desch = t0.elapsed().as_secs_f64();
            let mut ns = Vec::new();
            let mut acc = 0.0;
            for _ in 0..rep {
                let t0 = Instant::now();
                for i in 0..q.len() {
                    acc += t.prob(ctx(&q, i, t.k()), q[i], alfa);
                }
                ns.push(t0.elapsed().as_secs_f64() * 1e9 / q.len() as f64);
            }
            let nd = q.len().min(20_000);
            let mut nsd = Vec::new();
            let mut d = vec![0.0; t.v()];
            for _ in 0..rep {
                let t0 = Instant::now();
                for i in 0..nd {
                    t.distributie(ctx(&q, i, t.k()), alfa, &mut d);
                    acc += d[q[i] as usize];
                }
                nsd.push(t0.elapsed().as_secs_f64() * 1e9 / nd as f64);
            }
            println!(
                "{{\"pozitii\":{},\"repetari\":{},\"ns_cautare_median\":{:.1},\"ns_cautare_min\":{:.1},\"ns_distributie_median\":{:.1},\"ms_deschide\":{:.3},\"control\":{:.6}}}",
                q.len(), rep, median(ns.clone()), ns.iter().cloned().fold(f64::MAX, f64::min), median(nsd), s_desch * 1e3, acc
            );
        }
        "prob" => {
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let p: Vec<f64> = (0..q.len())
                .map(|i| t.prob(ctx(&q, i, t.k()), q[i], alfa))
                .collect();
            scrie_f64(&a[5], &p);
        }
        "prob_fer" => {
            // ca „prob”, dar contextul nu trece peste marginea ferestrei de `w` simboluri
            // (ferestre fixe, fără suprapunere, începând de la 0) — ca modelul
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let w: usize = a[5].parse().unwrap();
            let p: Vec<f64> = (0..q.len())
                .map(|i| {
                    let s = (i / w) * w;
                    let lo = s.max(i.saturating_sub(t.k()));
                    t.prob(&q[lo..i], q[i], alfa)
                })
                .collect();
            scrie_f64(&a[6], &p);
        }
        "dist" => {
            let f = std::fs::read(&a[2]).unwrap();
            let t = Tabel::deschide_verificat(&f).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let n: usize = a[5].parse().unwrap();
            let mut tot = Vec::new();
            let mut d = vec![0.0; t.v()];
            for i in 0..n.min(q.len()) {
                t.distributie(ctx(&q, i, t.k()), alfa, &mut d);
                tot.extend_from_slice(&d);
            }
            scrie_f64(&a[6], &tot);
        }
        "masoara" => {
            let f = std::fs::read(&a[2]).unwrap();
            let q = citeste_simb(&a[3]);
            let alfa: f64 = a[4].parse().unwrap();
            let rep: usize = a[5].parse().unwrap();
            let t0 = Instant::now();
            let t = Tabel::deschide(&f).unwrap();
            let s_desch = t0.elapsed().as_secs_f64();
            let t0 = Instant::now();
            let _ = Tabel::deschide_verificat(&f).unwrap();
            let s_desch_sha = t0.elapsed().as_secs_f64();
            // simbol cu simbol: la fiecare poziție, o căutare cu contextul de până la K simboluri
            let mut ns = Vec::new();
            let mut acc = 0.0;
            for _ in 0..rep {
                let t0 = Instant::now();
                for i in 0..q.len() {
                    acc += t.prob(ctx(&q, i, t.k()), q[i], alfa);
                }
                ns.push(t0.elapsed().as_secs_f64() * 1e9 / q.len() as f64);
            }
            // distribuția întreagă (ce trebuie la generare, pentru argmax peste amestec)
            let nd = q.len().min(20_000);
            let mut nsd = Vec::new();
            let mut d = vec![0.0; t.v()];
            for _ in 0..rep {
                let t0 = Instant::now();
                for i in 0..nd {
                    t.distributie(ctx(&q, i, t.k()), alfa, &mut d);
                    acc += d[q[i] as usize];
                }
                nsd.push(t0.elapsed().as_secs_f64() * 1e9 / nd as f64);
            }
            println!(
                "{{\"pozitii\":{},\"repetari\":{},\"ns_cautare_median\":{:.1},\"ns_cautare_min\":{:.1},\"ns_distributie_median\":{:.1},\"ms_deschide\":{:.3},\"ms_deschide_cu_sha\":{:.3},\"control\":{:.6}}}",
                q.len(), rep, median(ns.clone()), ns.iter().cloned().fold(f64::MAX, f64::min),
                median(nsd), s_desch * 1e3, s_desch_sha * 1e3, acc
            );
        }
        _ => panic!("comandă necunoscută"),
    }
}

fn info2(f: &[u8], n: usize, dt: f64, varf: f64) -> String {
    let t = Tabel2::deschide(f).unwrap();
    let mut niv = String::new();
    for o in 1..=t.k() {
        let (c, p) = t.marime_nivel(o);
        niv += &format!("{{\"k\":{},\"contexte\":{},\"perechi\":{}}},", o, c, p);
    }
    niv.pop();
    let tt = t.taieri();
    format!(
        "{{\"simboluri\":{},\"V\":{},\"K\":{},\"taieri\":{{\"singur_de_la\":{},\"primele\":{},\"trepte\":{}}},\"octeti\":{},\"octeti_pe_simbol\":{:.4},\"secunde_construire\":{:.4},\"varf_mb\":{:.1},\"niveluri\":[{}]}}",
        n, t.v(), t.k(), tt.singur_de_la, tt.primele, tt.trepte, f.len(), f.len() as f64 / n.max(1) as f64, dt, varf, niv
    )
}
