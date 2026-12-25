#![allow(dead_code)]
//! Ce folosesc împreună programele `desface` și `wiki_nou`: citirea unei arhive `.xml.bz2` de pe disc, pagină cu pagină,
//! cu suma SHA-256 a octeților citiți.

use std::fs::File;
use std::io::{BufReader, Read};

use pachet_kronos::bz2::{Decodor, Sursa};
use pachet_kronos::sha256::Sha256;
use pachet_kronos::xml_wiki::{Pagina, Pagini};

/// Un fișier citit pe bucăți, ca sursă pentru dezarhivator; ține și suma SHA-256 a octeților citiți.
pub struct SursaFisier<R: Read> {
    r: R,
    buf: Vec<u8>,
    i: usize,
    n: usize,
    pub sha: Sha256,
    pub octeti: u64,
}

impl<R: Read> SursaFisier<R> {
    pub fn noua(r: R) -> Self {
        SursaFisier { r, buf: vec![0; 1 << 20], i: 0, n: 0, sha: Sha256::new(), octeti: 0 }
    }
}

impl<R: Read> Sursa for SursaFisier<R> {
    fn octet(&mut self) -> Option<u8> {
        if self.i == self.n {
            self.n = self.r.read(&mut self.buf).ok()?;
            self.i = 0;
            if self.n == 0 {
                return None;
            }
            self.sha.actualizeaza(&self.buf[..self.n]);
            self.octeti += self.n as u64;
        }
        self.i += 1;
        Some(self.buf[self.i - 1])
    }
}

/// Ce s-a citit dintr-o arhivă.
pub struct Citita {
    pub pagini: u64,
    pub articole: u64,
    pub octeti: u64,
    pub sha256: String,
}

/// Citește arhiva `cale` pagină cu pagină și cheamă `f` pentru fiecare articol (spațiul principal, fără redirecționări).
pub fn articole_din_arhiva(cale: &str, f: impl FnMut(&Pagina) -> Result<(), String>) -> Result<Citita, String> {
    citeste_arhiva(cale, |p| p.e_articol(), f)
}

/// Ca [`articole_din_arhiva`], dar `f` primește toate paginile (orice spațiu, și redirecționările); `articole` numără
/// tot articolele.
#[allow(dead_code)]
pub fn pagini_din_arhiva(cale: &str, f: impl FnMut(&Pagina) -> Result<(), String>) -> Result<Citita, String> {
    citeste_arhiva(cale, |_| true, f)
}

fn citeste_arhiva(cale: &str, ia: impl Fn(&Pagina) -> bool, mut f: impl FnMut(&Pagina) -> Result<(), String>)
    -> Result<Citita, String> {
    let fis = File::open(cale).map_err(|e| format!("{}: {}", cale, e))?;
    let mut d = Decodor::nou(SursaFisier::noua(BufReader::new(fis)));
    let mut c = Pagini::nou();
    let mut bloc = Vec::new();
    let (mut pagini, mut articole) = (0u64, 0u64);
    loop {
        bloc.clear();
        match d.bloc_urmator(&mut bloc) {
            Ok(true) => {}
            Ok(false) => break,
            Err(e) => return Err(format!("{}: bz2 {:?}", cale, e)),
        }
        c.adauga(&bloc);
        while let Some(p) = c.urmatoarea() {
            let p = p.map_err(|e| format!("{}: xml {:?}", cale, e))?;
            pagini += 1;
            if p.e_articol() {
                articole += 1;
            }
            if ia(&p) {
                f(&p)?;
            }
        }
    }
    c.sfarsit().map_err(|e| format!("{}: xml {:?}", cale, e))?;
    // ce a rămas necitit după ultimul flux (de obicei nimic) intră și el în sumă
    let s = d.sursa();
    while s.octet().is_some() {}
    let (octeti, sha) = (s.octeti, core::mem::replace(&mut s.sha, Sha256::new()));
    Ok(Citita { pagini, articole, octeti, sha256: pachet_kronos::sha256::hex(&sha.termina()) })
}
