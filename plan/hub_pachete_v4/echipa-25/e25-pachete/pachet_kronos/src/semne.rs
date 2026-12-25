//! Semnele mecanice ale stricăciunilor aduse de desfacerea plină (nota centrului 25 dec 10:06; Laboratorul, M-57), ca
//! numărători pe un text: nu e judecata cititorilor, ci doar ce se poate număra fără să citești. Folosit de programul
//! `semne_stricaciuni` ca să se vadă, cu cifre, cât a rămas de la o versiune a desfacerii la alta (`../SEMNE.md`).
//!
//! - `dublari`: un cuvânt (cel puțin 2 litere, nu doar cifre) urmat imediat de el însuși („în în”, „Palestina Palestina”),
//!   fără deosebire de litere mari; numără și greșelile din sursă (constante între versiuni);
//! - `in_in`: dintre ele, „în în”;
//! - `rand_incepe_gol`: rânduri de tabel care încep cu o celulă goală (` | …`);
//! - `celula_goala`: rânduri cu o celulă goală între două pline (`… |  | …`) — multe sunt goale și în sursă;
//! - `goluri`: câte `[…]`.

use alloc::string::String;
use alloc::vec::Vec;

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Semne {
    pub dublari: u64,
    pub in_in: u64,
    pub rand_incepe_gol: u64,
    pub celula_goala: u64,
    pub goluri: u64,
}

impl Semne {
    pub fn aduna(&mut self, o: &Semne) {
        self.dublari += o.dublari;
        self.in_in += o.in_in;
        self.rand_incepe_gol += o.rand_incepe_gol;
        self.celula_goala += o.celula_goala;
        self.goluri += o.goluri;
    }
    pub fn are_vreunul(&self) -> bool {
        self.dublari + self.rand_incepe_gol + self.celula_goala > 0
    }
}

fn mic(w: &str) -> String {
    w.chars().flat_map(|c| c.to_lowercase()).collect()
}

/// Numărătorile pe un text.
pub fn semne(t: &str) -> Semne {
    let mut s = Semne::default();
    for r in t.split('\n') {
        if r.starts_with(" | ") {
            s.rand_incepe_gol += 1;
        }
        if r.contains(" |  | ") {
            s.celula_goala += 1;
        }
        // cuvintele rândului, cu ce le desparte (doar spații = „imediat după”)
        let mut cuv: Vec<(usize, usize)> = Vec::new();
        let mut a: Option<usize> = None;
        for (i, c) in r.char_indices() {
            if c.is_alphanumeric() {
                if a.is_none() {
                    a = Some(i);
                }
            } else if let Some(x) = a.take() {
                cuv.push((x, i));
            }
        }
        if let Some(x) = a {
            cuv.push((x, r.len()));
        }
        for k in 1..cuv.len() {
            let (a0, z0) = cuv[k - 1];
            let (a1, z1) = cuv[k];
            let intre = &r[z0..a1];
            if intre.is_empty() || !intre.chars().all(|c| c == ' ') {
                continue;
            }
            let (w0, w1) = (&r[a0..z0], &r[a1..z1]);
            if w0.chars().count() < 2 || w0.chars().all(|c| c.is_ascii_digit()) {
                continue;
            }
            let m0 = mic(w0);
            if m0 == mic(w1) {
                s.dublari += 1;
                if m0 == "în" {
                    s.in_in += 1;
                }
            }
        }
    }
    s.goluri = t.matches(crate::plin::GOL).count() as u64;
    s
}
