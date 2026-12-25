//! `numarari` — tabelul de numărări „ce simbol urmează” (memoria din RAM), scris de noi.
//!
//! * `construieste`: din șirul de simboluri (u16) face fișierul (formatul în `../FORMAT.md`).
//! * `Tabel::deschide`: citește fișierul **fără copiere** (doar privește octeții).
//! * `Tabel::prob`: p(y | ultimele cel mult K simboluri), netezire recursivă cu α și
//!   coborâre la contextul mai scurt când cel lung lipsește.
//! * `amesteca`: amestecul la ieșire cu prezicerea modelului; cu λ = 0 dă exact prezicerea modelului.
//!
//! `no_std + alloc`, fără dependențe. Ordinea operațiilor pe numere f64 e aceeași ca în
//! referința Python (`../oracol/numarari_ref.py`), ca rezultatele să fie identice la ultimul bit.
#![cfg_attr(not(test), no_std)]
extern crate alloc;

mod sha256;
pub use sha256::sha256;
pub mod v2;
pub use v2::{construieste2, felie, uneste, Tabel2, Taieri};

use alloc::vec::Vec;

/// Semnătura de la începutul fișierului.
pub const MAGIC: &[u8; 8] = b"MEMNUMv1";
/// Versiunea formatului.
pub const VERSIUNE: u32 = 1;
/// Cel mai lung context (4 simboluri × 16 biți = o cheie u64).
pub const KMAX: usize = 4;
/// Octeții antetului dinaintea sumei SHA-256.
pub const ANTET: usize = 96;
/// De aici începe conținutul acoperit de SHA-256.
pub const INCEPUT: usize = ANTET + 32;

/// Ce poate merge prost.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Eroare {
    /// Parametri greșiți la construire (V, K, simbol ≥ V, prea multe simboluri).
    Parametri,
    /// Fișierul nu începe cu semnătura sau are altă versiune.
    Semnatura,
    /// Lungimea fișierului nu se potrivește cu antetul.
    Lungime,
    /// Structura internă e stricată (chei nesortate, indici greșiți, sume greșite).
    Structura,
    /// Suma SHA-256 nu se potrivește.
    Sha,
}

#[inline]
fn pad8(n: usize) -> usize {
    (n + 7) & !7
}

/// Cheia unui context: cel mai vechi simbol în biții de sus.
#[inline]
pub fn cheie(ctx: &[u16]) -> u64 {
    let mut k = 0u64;
    for &t in ctx {
        k = (k << 16) | t as u64;
    }
    k
}

fn pune_u32s(out: &mut Vec<u8>, v: impl Iterator<Item = u32>) {
    for x in v {
        out.extend_from_slice(&x.to_le_bytes());
    }
    out.resize(pad8(out.len()), 0);
}

/// Construiește fișierul tabelului din șirul de simboluri `simb` (toate < `v`), cu contexte 1 … `k`.
pub fn construieste(simb: &[u16], v: u32, k: usize) -> Result<Vec<u8>, Eroare> {
    if v == 0 || v > 65536 || k == 0 || k > KMAX || simb.len() >= u32::MAX as usize {
        return Err(Eroare::Parametri);
    }
    if simb.iter().any(|&t| t as u32 >= v) {
        return Err(Eroare::Parametri);
    }
    let mut corp: Vec<u8> = Vec::new();
    let mut uni = alloc::vec![0u32; v as usize];
    for &t in simb {
        uni[t as usize] += 1;
    }
    pune_u32s(&mut corp, uni.iter().copied());
    let mut nctx = [0u64; KMAX];
    let mut npair = [0u64; KMAX];
    let mut perechi: Vec<u128> = Vec::new();
    for ord in 1..=k {
        perechi.clear();
        if simb.len() > ord {
            perechi.reserve(simb.len() - ord);
            // cheia contextului se ține „pe rulate”: se mută 16 biți și intră simbolul nou
            let masca: u64 = if ord == 4 {
                u64::MAX
            } else {
                (1u64 << (16 * ord)) - 1
            };
            let mut c = cheie(&simb[..ord]);
            for i in ord..simb.len() {
                perechi.push(((c as u128) << 16) | simb[i] as u128);
                c = ((c << 16) | simb[i] as u64) & masca;
            }
        }
        perechi.sort_unstable();
        let mut chei: Vec<u64> = Vec::new();
        let mut start: Vec<u32> = alloc::vec![0];
        let mut tot: Vec<u32> = Vec::new();
        let mut urm: Vec<u16> = Vec::new();
        let mut cnt: Vec<u32> = Vec::new();
        let mut i = 0;
        while i < perechi.len() {
            let p = perechi[i];
            let mut j = i + 1;
            while j < perechi.len() && perechi[j] == p {
                j += 1;
            }
            let ch = (p >> 16) as u64;
            if chei.last() != Some(&ch) {
                if !chei.is_empty() {
                    start.push(urm.len() as u32);
                }
                chei.push(ch);
                tot.push(0);
            }
            urm.push((p & 0xffff) as u16);
            cnt.push((j - i) as u32);
            *tot.last_mut().unwrap() += (j - i) as u32;
            i = j;
        }
        if !chei.is_empty() {
            start.push(urm.len() as u32);
        }
        nctx[ord - 1] = chei.len() as u64;
        npair[ord - 1] = urm.len() as u64;
        for x in &chei {
            corp.extend_from_slice(&x.to_le_bytes());
        }
        corp.resize(pad8(corp.len()), 0);
        pune_u32s(&mut corp, start.iter().copied());
        pune_u32s(&mut corp, tot.iter().copied());
        for x in &urm {
            corp.extend_from_slice(&x.to_le_bytes());
        }
        corp.resize(pad8(corp.len()), 0);
        pune_u32s(&mut corp, cnt.iter().copied());
    }
    let mut out: Vec<u8> = Vec::with_capacity(INCEPUT + corp.len());
    out.extend_from_slice(MAGIC);
    for x in [VERSIUNE, v, k as u32, 0] {
        out.extend_from_slice(&x.to_le_bytes());
    }
    out.extend_from_slice(&(simb.len() as u64).to_le_bytes());
    for x in nctx.iter().chain(npair.iter()) {
        out.extend_from_slice(&x.to_le_bytes());
    }
    debug_assert_eq!(out.len(), ANTET);
    out.extend_from_slice(&sha256(&corp));
    out.extend_from_slice(&corp);
    Ok(out)
}

#[derive(Clone, Copy, Default, Debug)]
struct Nivel {
    nctx: usize,
    chei: usize,
    start: usize,
    tot: usize,
    urm: usize,
    cnt: usize,
}

/// Tabelul deschis peste octeții fișierului (fără copiere).
#[derive(Clone, Copy, Debug)]
pub struct Tabel<'a> {
    d: &'a [u8],
    v: usize,
    k: usize,
    n: u64,
    niv: [Nivel; KMAX],
}

#[inline]
fn rd16(d: &[u8], o: usize) -> u16 {
    u16::from_le_bytes([d[o], d[o + 1]])
}
#[inline]
fn rd32(d: &[u8], o: usize) -> u32 {
    u32::from_le_bytes([d[o], d[o + 1], d[o + 2], d[o + 3]])
}
#[inline]
fn rd64(d: &[u8], o: usize) -> u64 {
    let mut b = [0u8; 8];
    b.copy_from_slice(&d[o..o + 8]);
    u64::from_le_bytes(b)
}

impl<'a> Tabel<'a> {
    /// Deschide fișierul și îi verifică structura (fără SHA-256; pentru ea: `deschide_verificat`).
    pub fn deschide(d: &'a [u8]) -> Result<Self, Eroare> {
        if d.len() < INCEPUT || &d[..8] != MAGIC || rd32(d, 8) != VERSIUNE {
            return Err(Eroare::Semnatura);
        }
        let v = rd32(d, 12) as usize;
        let k = rd32(d, 16) as usize;
        let n = rd64(d, 24);
        if v == 0 || v > 65536 || k == 0 || k > KMAX || rd32(d, 20) != 0 {
            return Err(Eroare::Structura);
        }
        let mut niv = [Nivel::default(); KMAX];
        let mut p = INCEPUT + pad8(4 * v);
        for ord in 0..KMAX {
            let nc = rd64(d, 32 + 8 * ord);
            let np = rd64(d, 64 + 8 * ord);
            if ord >= k {
                if nc != 0 || np != 0 {
                    return Err(Eroare::Structura);
                }
                continue;
            }
            if nc > u32::MAX as u64 || np > u32::MAX as u64 || nc > np {
                return Err(Eroare::Structura);
            }
            let (nc, np) = (nc as usize, np as usize);
            let l = &mut niv[ord];
            l.nctx = nc;
            l.chei = p;
            p += 8 * nc;
            l.start = p;
            p += pad8(4 * (nc + 1));
            l.tot = p;
            p += pad8(4 * nc);
            l.urm = p;
            p += pad8(2 * np);
            l.cnt = p;
            p += pad8(4 * np);
            if p > d.len() {
                return Err(Eroare::Lungime);
            }
        }
        if p != d.len() {
            return Err(Eroare::Lungime);
        }
        let t = Tabel { d, v, k, n, niv };
        t.verifica_structura()?;
        Ok(t)
    }

    /// Ca `deschide`, plus verificarea sumei SHA-256 a conținutului.
    pub fn deschide_verificat(d: &'a [u8]) -> Result<Self, Eroare> {
        let t = Self::deschide(d)?;
        if sha256(&d[INCEPUT..]) != d[ANTET..INCEPUT] {
            return Err(Eroare::Sha);
        }
        Ok(t)
    }

    fn verifica_structura(&self) -> Result<(), Eroare> {
        let d = self.d;
        let mut s: u64 = 0;
        for y in 0..self.v {
            s += rd32(d, INCEPUT + 4 * y) as u64;
        }
        if s != self.n {
            return Err(Eroare::Structura);
        }
        for ord in 0..self.k {
            let l = &self.niv[ord];
            let np = rd64(d, 64 + 8 * ord) as usize;
            if rd32(d, l.start) != 0 || rd32(d, l.start + 4 * l.nctx) as usize != np {
                return Err(Eroare::Structura);
            }
            let lim = if ord == 3 {
                u64::MAX
            } else {
                (1u64 << (16 * (ord + 1))) - 1
            };
            let mut tot_toate: u64 = 0;
            for j in 0..l.nctx {
                let ch = rd64(d, l.chei + 8 * j);
                if ch > lim || (j > 0 && ch <= rd64(d, l.chei + 8 * (j - 1))) {
                    return Err(Eroare::Structura);
                }
                let (a, b) = (
                    rd32(d, l.start + 4 * j) as usize,
                    rd32(d, l.start + 4 * j + 4) as usize,
                );
                if a >= b || b > np {
                    return Err(Eroare::Structura);
                }
                let mut t: u64 = 0;
                for i in a..b {
                    let y = rd16(d, l.urm + 2 * i) as usize;
                    let c = rd32(d, l.cnt + 4 * i);
                    if y >= self.v
                        || c == 0
                        || (i > a && y <= rd16(d, l.urm + 2 * (i - 1)) as usize)
                    {
                        return Err(Eroare::Structura);
                    }
                    t += c as u64;
                }
                if t != rd32(d, l.tot + 4 * j) as u64 {
                    return Err(Eroare::Structura);
                }
                tot_toate += t;
            }
            if tot_toate != self.n.saturating_sub(ord as u64 + 1) {
                return Err(Eroare::Structura);
            }
        }
        Ok(())
    }

    /// Mărimea vocabularului.
    pub fn v(&self) -> usize {
        self.v
    }
    /// Cel mai lung context.
    pub fn k(&self) -> usize {
        self.k
    }
    /// Câte simboluri au fost numărate.
    pub fn n(&self) -> u64 {
        self.n
    }
    /// Suma SHA-256 scrisă în antet.
    pub fn sha(&self) -> &'a [u8] {
        &self.d[ANTET..INCEPUT]
    }
    /// Câte contexte și câte perechi (context, următorul) are nivelul `ord` (1 … K).
    pub fn marime_nivel(&self, ord: usize) -> (u64, u64) {
        (
            rd64(self.d, 32 + 8 * (ord - 1)),
            rd64(self.d, 64 + 8 * (ord - 1)),
        )
    }

    /// Caută contextul la nivelul `ord` (0-bazat). Întoarce (început, sfârșit, total).
    #[inline]
    fn gaseste(&self, ord: usize, ch: u64) -> Option<(usize, usize, u32)> {
        let l = &self.niv[ord];
        let (mut lo, mut hi) = (0usize, l.nctx);
        while lo < hi {
            let m = (lo + hi) / 2;
            let x = rd64(self.d, l.chei + 8 * m);
            if x < ch {
                lo = m + 1;
            } else if x > ch {
                hi = m;
            } else {
                let a = rd32(self.d, l.start + 4 * m) as usize;
                let b = rd32(self.d, l.start + 4 * m + 4) as usize;
                return Some((a, b, rd32(self.d, l.tot + 4 * m)));
            }
        }
        None
    }

    #[inline]
    fn numar(&self, ord: usize, a: usize, b: usize, y: u16) -> u32 {
        let l = &self.niv[ord];
        let (mut lo, mut hi) = (a, b);
        while lo < hi {
            let m = (lo + hi) / 2;
            let x = rd16(self.d, l.urm + 2 * m);
            if x < y {
                lo = m + 1;
            } else if x > y {
                hi = m;
            } else {
                return rd32(self.d, l.cnt + 4 * m);
            }
        }
        0
    }

    /// Lungimea celui mai lung context găsit în tabel (0 … K) pentru ultimele simboluri din `ctx`.
    pub fn lungime(&self, ctx: &[u16]) -> usize {
        let mut l = 0;
        for ord in 1..=self.k {
            if ctx.len() < ord
                || self
                    .gaseste(ord - 1, cheie(&ctx[ctx.len() - ord..]))
                    .is_none()
            {
                break;
            }
            l = ord;
        }
        l
    }

    /// p(y | ultimele cel mult K simboluri din `ctx`), cu netezirea `alfa` (> 0):
    /// p₋₁ = 1/V; p₀ = (c(y) + α·p₋₁)/(N + α); p_k = (c_k(y) + α·p_{k−1})/(C_k + α);
    /// dacă un context de lungime k lipsește, rămâne p_{k−1} (coborâre).
    pub fn prob(&self, ctx: &[u16], y: u16, alfa: f64) -> f64 {
        let d = self.d;
        let mut p = 1.0 / self.v as f64;
        p = (rd32(d, INCEPUT + 4 * y as usize) as f64 + alfa * p) / (self.n as f64 + alfa);
        for ord in 1..=self.k {
            if ctx.len() < ord {
                break;
            }
            match self.gaseste(ord - 1, cheie(&ctx[ctx.len() - ord..])) {
                None => break,
                Some((a, b, t)) => {
                    let c = self.numar(ord - 1, a, b, y);
                    p = (c as f64 + alfa * p) / (t as f64 + alfa);
                }
            }
        }
        p
    }

    /// Toată distribuția (V numere) pentru contextul dat, în `out` (lungime V).
    /// Fiecare `out[y]` e identic la ultimul bit cu `prob(ctx, y, alfa)`.
    pub fn distributie(&self, ctx: &[u16], alfa: f64, out: &mut [f64]) {
        assert_eq!(out.len(), self.v);
        let d = self.d;
        let p0 = 1.0 / self.v as f64;
        let nn = self.n as f64 + alfa;
        for (y, o) in out.iter_mut().enumerate() {
            *o = (rd32(d, INCEPUT + 4 * y) as f64 + alfa * p0) / nn;
        }
        for ord in 1..=self.k {
            if ctx.len() < ord {
                break;
            }
            match self.gaseste(ord - 1, cheie(&ctx[ctx.len() - ord..])) {
                None => break,
                Some((a, b, t)) => {
                    let l = &self.niv[ord - 1];
                    let tt = t as f64 + alfa;
                    // întâi toți cu numărul 0 (0.0 + x == x exact), apoi cei văzuți
                    let mut urm_i = a;
                    let mut urm_y = if a < b {
                        rd16(d, l.urm + 2 * a) as usize
                    } else {
                        usize::MAX
                    };
                    for (y, o) in out.iter_mut().enumerate() {
                        if y == urm_y {
                            let c = rd32(d, l.cnt + 4 * urm_i) as f64;
                            *o = (c + alfa * *o) / tt;
                            urm_i += 1;
                            urm_y = if urm_i < b {
                                rd16(d, l.urm + 2 * urm_i) as usize
                            } else {
                                usize::MAX
                            };
                        } else {
                            *o = (alfa * *o) / tt;
                        }
                    }
                }
            }
        }
    }
}

/// Amestecul la ieșire: (1 − λ)·p_model + λ·p_tabel. Cu λ = 0 întoarce exact `p_model`.
#[inline]
pub fn amesteca(p_model: f64, p_tabel: f64, lam: f64) -> f64 {
    if lam == 0.0 {
        return p_model;
    }
    (1.0 - lam) * p_model + lam * p_tabel
}

#[cfg(test)]
mod teste {
    use super::*;

    fn hex(b: &[u8]) -> std::string::String {
        b.iter().map(|x| std::format!("{:02x}", x)).collect()
    }

    #[test]
    fn sha_vectori_publici() {
        // vectorii de probă din FIPS 180-4 (exemplele publicate)
        assert_eq!(
            hex(&sha256(b"")),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(
            hex(&sha256(b"abc")),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
        assert_eq!(
            hex(&sha256(
                b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq"
            )),
            "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
        );
    }

    fn naiv(simb: &[u16], v: usize, ctx: &[u16], y: u16, alfa: f64) -> f64 {
        let mut p = 1.0 / v as f64;
        let c0 = simb.iter().filter(|&&t| t == y).count();
        p = (c0 as f64 + alfa * p) / (simb.len() as f64 + alfa);
        for k in 1..=KMAX {
            if ctx.len() < k {
                break;
            }
            let c = &ctx[ctx.len() - k..];
            let (mut tot, mut n) = (0, 0);
            for i in k..simb.len() {
                if &simb[i - k..i] == c {
                    tot += 1;
                    if simb[i] == y {
                        n += 1;
                    }
                }
            }
            if tot == 0 {
                break;
            }
            p = (n as f64 + alfa * p) / (tot as f64 + alfa);
        }
        p
    }

    fn sir(n: usize, v: u16, s: u64) -> std::vec::Vec<u16> {
        let mut x = s;
        (0..n)
            .map(|_| {
                x ^= x << 13;
                x ^= x >> 7;
                x ^= x << 17;
                // puțin repetitiv, ca să apară contexte lungi
                ((x % 7) as u16 * (x % 3) as u16) % v
            })
            .collect()
    }

    #[test]
    fn identic_cu_numararea_naiva() {
        let v = 11;
        let s = sir(3000, v as u16, 7);
        let f = construieste(&s, v, 4).unwrap();
        let t = Tabel::deschide_verificat(&f).unwrap();
        let q = sir(400, v as u16, 99);
        let mut dist = std::vec![0.0; v as usize];
        for &alfa in &[0.25, 1.0, 3.0] {
            for i in 0..q.len() {
                let ctx = &q[i.saturating_sub(4)..i];
                t.distributie(ctx, alfa, &mut dist);
                for y in 0..v as u16 {
                    let a = t.prob(ctx, y, alfa);
                    assert_eq!(a.to_bits(), naiv(&s, v as usize, ctx, y, alfa).to_bits());
                    assert_eq!(a.to_bits(), dist[y as usize].to_bits());
                }
                let sum: f64 = dist.iter().sum();
                assert!((sum - 1.0).abs() < 1e-12);
            }
        }
    }

    #[test]
    fn lambda_zero_da_exact_modelul() {
        for &pm in &[1e-300, 0.1, 0.3333333333333333, 0.999] {
            assert_eq!(amesteca(pm, 0.5, 0.0).to_bits(), pm.to_bits());
        }
    }

    #[test]
    fn fisier_stricat_e_refuzat() {
        let s = sir(500, 9, 3);
        let f = construieste(&s, 9, 3).unwrap();
        assert!(Tabel::deschide_verificat(&f).is_ok());
        let mut g = f.clone();
        let o = g.len() - 3;
        g[o] ^= 1;
        assert!(Tabel::deschide_verificat(&g).is_err());
        assert_eq!(
            Tabel::deschide(&f[..f.len() - 8]).unwrap_err(),
            Eroare::Lungime
        );
        let mut h = f.clone();
        h[0] = b'X';
        assert_eq!(Tabel::deschide(&h).unwrap_err(), Eroare::Semnatura);
        assert_eq!(construieste(&[3, 9], 9, 2).unwrap_err(), Eroare::Parametri);
    }

    #[test]
    fn siruri_scurte_si_k_mic() {
        for n in 0..6 {
            let s: std::vec::Vec<u16> = (0..n as u16).collect();
            for k in 1..=4 {
                let f = construieste(&s, 8, k).unwrap();
                let t = Tabel::deschide_verificat(&f).unwrap();
                assert_eq!(t.n(), n as u64);
                let _ = t.prob(&[0, 1, 2, 3], 4, 1.0);
            }
        }
    }

    // ---- v2 (SIM-T) ----
    use crate::v2::*;

    #[test]
    fn v2_fara_taieri_e_identic_cu_v1() {
        let v = 13;
        for (n, sem) in [(3000usize, 5u64), (40, 2), (0, 1), (3, 1)] {
            let s = sir(n, v as u16, sem);
            let f1 = construieste(&s, v, 4).unwrap();
            let t1 = Tabel::deschide_verificat(&f1).unwrap();
            let f2 = construieste2(&s, v, 4, Taieri::NIMIC).unwrap();
            let t2 = Tabel2::deschide_verificat(&f2).unwrap();
            let q = sir(300, v as u16, 77);
            let mut d2 = std::vec![0.0; v as usize];
            for &alfa in &[0.25, 1.0, 4.0] {
                for i in 0..q.len() {
                    let ctx = &q[i.saturating_sub(4)..i];
                    assert_eq!(t1.lungime(ctx), t2.lungime(ctx));
                    t2.distributie(ctx, alfa, &mut d2);
                    for y in 0..v as u16 {
                        let a = t1.prob(ctx, y, alfa);
                        assert_eq!(a.to_bits(), t2.prob(ctx, y, alfa).to_bits());
                        assert_eq!(a.to_bits(), d2[y as usize].to_bits());
                    }
                }
            }
        }
    }

    fn toate_taierile() -> std::vec::Vec<Taieri> {
        let mut r = std::vec::Vec::new();
        for s in [0, 1, 2, 3, 4] {
            for p in [0, 1, 2, 4] {
                for t in [false, true] {
                    for m in [false, true] {
                        r.push(Taieri {
                            singur_de_la: s,
                            primele: p,
                            trepte: t,
                            masa: m,
                        });
                    }
                }
            }
        }
        r
    }

    #[test]
    fn felii_unite_dau_acelasi_fisier() {
        let v = 9;
        let s = sir(2500, v as u16, 11);
        for t in toate_taierile() {
            let f = construieste2(&s, v, 4, t).unwrap();
            let td = Tabel2::deschide_verificat(&f).unwrap();
            let q = sir(200, v as u16, 3);
            let mut dd = std::vec![0.0; v as usize];
            for i in 0..q.len() {
                let ctx = &q[i.saturating_sub(4)..i];
                td.distributie(ctx, 1.0, &mut dd);
                let sum: f64 = dd.iter().sum();
                assert!((sum - 1.0).abs() < 1e-12);
                for y in 0..v as u16 {
                    assert_eq!(td.prob(ctx, y, 1.0).to_bits(), dd[y as usize].to_bits());
                }
            }
            for taieturi in [
                std::vec![0, 2500],
                std::vec![0, 1, 2, 3, 700, 701, 2500],
                std::vec![0, 1250, 2500],
                std::vec![0, 0, 999, 2500, 2500],
            ] {
                let fl: std::vec::Vec<std::vec::Vec<u8>> = taieturi
                    .windows(2)
                    .map(|w| felie(&s, w[0], w[1], v, 4).unwrap())
                    .collect();
                let mut surse: std::vec::Vec<&[u8]> = fl.iter().map(|x| x.as_slice()).collect();
                assert_eq!(uneste(&mut surse, t).unwrap(), f);
            }
            for k in 1..4 {
                let fk = construieste2(&s, v, k, t).unwrap();
                Tabel2::deschide_verificat(&fk).unwrap();
                let fl = [
                    felie(&s, 0, 1000, v, k).unwrap(),
                    felie(&s, 1000, 2500, v, k).unwrap(),
                ];
                let mut surse: std::vec::Vec<&[u8]> = fl.iter().map(|x| x.as_slice()).collect();
                assert_eq!(uneste(&mut surse, t).unwrap(), fk);
            }
        }
    }

    #[test]
    fn masa_fara_primele_nu_schimba_nimic() {
        // „c reparat”: fără `primele`, steagul `masa` nu schimbă nicio probabilitate (la bit);
        // cu `primele`, distribuția rămâne întreagă (suma 1) și urmările păstrate nu cresc față de tabelul întreg
        let v = 11;
        let s = sir(3000, v as u16, 21);
        let q = sir(300, v as u16, 8);
        for st in [0, 3] {
            for tr in [false, true] {
                let fara = Taieri { singur_de_la: st, primele: 0, trepte: tr, masa: false };
                let cu = Taieri { masa: true, ..fara };
                let (f1, f2) = (construieste2(&s, v, 4, fara).unwrap(), construieste2(&s, v, 4, cu).unwrap());
                let (t1, t2) = (Tabel2::deschide_verificat(&f1).unwrap(), Tabel2::deschide_verificat(&f2).unwrap());
                let p2 = Taieri { primele: 2, ..cu };
                let fp = construieste2(&s, v, 4, p2).unwrap();
                let tp = Tabel2::deschide_verificat(&fp).unwrap();
                assert_eq!(tp.taieri(), p2);
                let mut d = std::vec![0.0; v as usize];
                for i in 0..q.len() {
                    let ctx = &q[i.saturating_sub(4)..i];
                    for y in 0..v as u16 {
                        assert_eq!(t1.prob(ctx, y, 2.0).to_bits(), t2.prob(ctx, y, 2.0).to_bits());
                    }
                    tp.distributie(ctx, 2.0, &mut d);
                    assert!((d.iter().sum::<f64>() - 1.0).abs() < 1e-12);
                }
            }
        }
    }

    #[test]
    fn treptele() {
        for n in 1..=16u32 {
            assert_eq!(TREPTE[cod_treapta(n) as usize], n);
        }
        for c in 1..256 {
            assert!(TREPTE[c] > TREPTE[c - 1]);
        }
        let mut prec = 0;
        for n in 1..200_000u32 {
            let c = cod_treapta(n);
            assert!(c >= prec);
            prec = c;
            let x = TREPTE[c as usize];
            let e = if x > n { x - n } else { n - x };
            assert!(e as f64 <= 0.04 * n as f64 + 0.5, "{} {}", n, x);
        }
    }

    #[test]
    fn v2_stricat_e_refuzat() {
        let s = sir(800, 9, 4);
        let f = construieste2(
            &s,
            9,
            4,
            Taieri {
                singur_de_la: 3,
                primele: 2,
                trepte: true,
                masa: true,
            },
        )
        .unwrap();
        assert!(Tabel2::deschide_verificat(&f).is_ok());
        let mut g = f.clone();
        let o = g.len() - 20;
        g[o] ^= 1;
        assert!(Tabel2::deschide_verificat(&g).is_err());
        assert_eq!(
            Tabel2::deschide(&f[..f.len() - 8]).unwrap_err(),
            Eroare::Lungime
        );
        let mut h = f.clone();
        h[3] = b'X';
        assert_eq!(Tabel2::deschide(&h).unwrap_err(), Eroare::Semnatura);
        let fl = [
            felie(&s, 0, 400, 9, 4).unwrap(),
            felie(&s, 401, 800, 9, 4).unwrap(),
        ];
        let mut surse: std::vec::Vec<&[u8]> = fl.iter().map(|x| x.as_slice()).collect();
        assert!(uneste(&mut surse, Taieri::NIMIC).is_err());
    }

    #[test]
    fn v2_urmare_unica_ca_numararea_naiva() {
        // SIM-G2: urmarea unică văzută din tabelul tăiat (s3,t) = numărarea naivă cu aceleași tăieri
        for (n, v, sam) in [(3000usize, 9u16, 7u64), (1500, 5, 11)] {
            let s = sir(n, v, sam);
            let t = Taieri { singur_de_la: 3, primele: 0, trepte: true, masa: false };
            let f = construieste2(&s, v as u32, 4, t).unwrap();
            let tab = Tabel2::deschide_verificat(&f).unwrap();
            let mut verificate = 0;
            for k in 1..=4usize {
                let mut m: std::collections::BTreeMap<std::vec::Vec<u16>, (u32, std::collections::BTreeSet<u16>)> =
                    std::collections::BTreeMap::new();
                for i in 0..s.len() - k {
                    let e = m.entry(s[i..i + k].to_vec()).or_default();
                    e.0 += 1;
                    e.1.insert(s[i + k]);
                }
                for i in 0..s.len() - k {
                    let c = &s[i..i + k];
                    let (tot, urm) = &m[c];
                    let asteptat = if (k < 3 || *tot >= 2) && urm.len() == 1 { urm.iter().next().copied() } else { None };
                    // contextul dat cu un simbol în plus în față: se iau tot ultimele k
                    let mut lung = std::vec![0u16];
                    lung.extend_from_slice(c);
                    assert_eq!(tab.urmare_unica(&lung, k), asteptat, "k={} i={}", k, i);
                    verificate += 1;
                }
            }
            assert!(verificate > 0);
            assert_eq!(tab.urmare_unica(&s[..2], 3), None);
            assert_eq!(tab.urmare_unica(&s[..4], 0), None);
        }
    }
}
