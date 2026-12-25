//! Proba de 40 de felii din textul W2 (runda 18, partea a doua, `../RAMASE.md` §7): textele, în ordine, se taie în felii
//! de cel puțin `tinta` cuvinte (texte întregi, niciodată rupte, ca feliile Laboratorului din `biblioteca/CITITOR.md`), apoi
//! se trag `k` felii cu generatorul lui Python (`random.Random(samanta).sample(range(n), k)`), ca oricine să poată
//! verifica tragerea și cu Python.
//!
//! Fără `std`, fără dependențe.

use alloc::vec::Vec;

use crate::pyrandom::PyRandom;

/// Ce scrie programul `proba_w2` în manifest.
pub const REGULI: &str = "pachet_kronos::proba_felii v1 (RAMASE.md §7, reguli scrise de e25-pachete)";

/// Felia `i` = textele `[inceput, sfarsit)`. O felie se închide la primul text cu care ajunge la `tinta` cuvinte; ultima
/// felie poate fi mai mică. Fără texte: nicio felie.
pub fn taie(cuvinte: &[usize], tinta: usize) -> Vec<(usize, usize)> {
    let mut v = Vec::new();
    let (mut st, mut s) = (0usize, 0usize);
    for (i, &c) in cuvinte.iter().enumerate() {
        s += c;
        if s >= tinta.max(1) {
            v.push((st, i + 1));
            st = i + 1;
            s = 0;
        }
    }
    if st < cuvinte.len() {
        v.push((st, cuvinte.len()));
    }
    v
}

/// Numerele (de la 0) ale feliilor trase, **în ordinea tragerii** (ca `random.Random(samanta).sample(range(n), k)`).
pub fn trage(n: u64, k: u64, samanta: i128) -> Result<Vec<u64>, alloc::string::String> {
    PyRandom::new(samanta).sample(n, k)
}

/// Tăietura „cât a văzut Kronos” (nota centrului 25 dec 07:12): textele de antrenare vin pe rând, fiecare cu lungimea lui
/// în octeți (cu tot cu `\n<|endoftext|>\n`), numărată în două feluri: `\n` = 1 octet (fișierul scris cu `newline="\n"`) și
/// `\n` = 2 octeți (scris pe Windows fără `newline=`). Un text intră dacă se termină în primii `n` octeți (amestecul W2 ia
/// începutul sursei, tăiat după ultimul `<|endoftext|>\n` întreg). `n` e bun doar dacă **cade exact** pe sfârșitul unui text.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Taietura {
    /// suma octeților (`\n` = 1) până la textul curent inclusiv
    pub suma_lf: u64,
    /// suma octeților (`\n` = 2)
    pub suma_crlf: u64,
    /// `n` atins exact de o sumă `\n` = 1 / `\n` = 2
    pub exact_lf: bool,
    pub exact_crlf: bool,
    /// texte care se termină în primii `n` octeți (după felul ales) și octeții lor
    pub texte: u64,
    pub octeti: u64,
    /// sfârșitul primului text care trece de `n` (după felul ales), dacă a venit
    pub granita_urmatoare: Option<u64>,
}

impl Taietura {
    /// Un text nou, cu `lung` octeți și `randuri` caractere `\n`; `crlf` = felul ales. Întoarce dacă textul intră.
    pub fn adauga(&mut self, n: u64, lung: u64, randuri: u64, crlf: bool) -> bool {
        self.suma_lf += lung;
        self.suma_crlf += lung + randuri;
        if self.suma_lf == n {
            self.exact_lf = true;
        }
        if self.suma_crlf == n {
            self.exact_crlf = true;
        }
        let s = if crlf { self.suma_crlf } else { self.suma_lf };
        if s <= n {
            self.texte += 1;
            self.octeti = s;
            true
        } else {
            if self.granita_urmatoare.is_none() {
                self.granita_urmatoare = Some(s);
            }
            false
        }
    }

    /// `n` cade exact pe sfârșitul unui text, în felul ales.
    pub fn exacta(&self, n: u64, crlf: bool) -> bool {
        let e = if crlf { self.exact_crlf } else { self.exact_lf };
        e && self.octeti == n
    }

    /// Ar fi tăiat amestecul cu `octeti_doriti` tot la `n`? (`n ≤ doriti` și următorul text trece de `doriti`.)
    pub fn la_fel_cu_doriti(&self, n: u64, doriti: u64) -> bool {
        n <= doriti && self.granita_urmatoare.map_or(false, |g| g > doriti)
    }
}
