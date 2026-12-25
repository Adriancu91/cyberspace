//! „Ce verdicte rămân” (runda 18, `../RAMASE.md`): după o desfacere nouă (`desface --plin`), care texte deja citite de
//! cititorii Laboratorului au rămas **la octet aceleași** (verdictul lor rămâne) și care s-au schimbat (intră din nou la
//! citit). Se compară după `id`: amprenta SHA-256 a textului vechi cu a celui nou. Pentru texte trecute deja prin
//! curățarea lui `wiki_nou` (`strip` + `normalizeaza`: NFC, sedilele, rândurile goale) se mai compară și forma curățată
//! a amândurora, ca o felie făcută din textul curățat să nu iasă „schimbată” doar din pricina curățării.
//!
//! Fără `std`, fără dependențe. Nu ține textele în memorie: doar amprentele (32 + 32 de octeți pe text).

use alloc::string::String;
use alloc::vec::Vec;

use crate::curatare::normalizeaza;
use crate::plin::GOL;
use crate::sha256::sha256;
use crate::text_py::strip;

/// Cele două amprente ale unui text: a octeților lui și a formei curățate ca la `wiki_nou`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Amprente {
    pub octeti: [u8; 32],
    pub curat: [u8; 32],
}

pub fn amprente(text: &str) -> Amprente {
    let (c, _) = normalizeaza(strip(text));
    Amprente { octeti: sha256(text.as_bytes()), curat: sha256(c.as_bytes()) }
}

/// Soarta unui text citit, față de desfacerea nouă.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub enum Soarta {
    /// la octet același: verdictul rămâne
    Acelasi,
    /// același după curățarea lui `wiki_nou` (felia era din textul curățat): verdictul rămâne
    AcelasiCurat,
    /// schimbat: intră din nou la citit
    Schimbat,
    /// id-ul nu e în desfacerea nouă (articol șters sau alt fișier): de văzut de om
    Lipsa,
}

impl Soarta {
    pub fn nume(self) -> &'static str {
        match self {
            Soarta::Acelasi => "ACELASI",
            Soarta::AcelasiCurat => "ACELASI-CURAT",
            Soarta::Schimbat => "SCHIMBAT",
            Soarta::Lipsa => "LIPSA",
        }
    }
    /// Verdictul vechi mai e bun?
    pub fn ramane(self) -> bool {
        matches!(self, Soarta::Acelasi | Soarta::AcelasiCurat)
    }
}

pub fn compara(vechi: &Amprente, nou: &Amprente) -> Soarta {
    if vechi.octeti == nou.octeti {
        Soarta::Acelasi
    } else if vechi.octeti == nou.curat || vechi.curat == nou.curat {
        Soarta::AcelasiCurat
    } else {
        Soarta::Schimbat
    }
}

/// Câte `[…]` are un text.
pub fn goluri(text: &str) -> usize {
    text.matches(GOL).count()
}

/// Un rând din fișierul `verdicte` al cititorilor (`biblioteca/CITITOR.md`):
/// `id · cuvinte · VERDICT · cod · îndreptări`. Despărțitorul poate fi ` · `, tab sau `|`. Rândurile goale, cele care
/// încep cu `#` și rândul de rezumat (fără verdict cunoscut) dau `None`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Verdict {
    pub id: String,
    pub verdict: String,
    pub cod: String,
}

pub const VERDICTE: &[&str] = &["PĂSTREZ", "PASTREZ", "SCOT", "SEMN"];

pub fn rand_verdict(r: &str) -> Option<Verdict> {
    let r = r.trim();
    if r.is_empty() || r.starts_with('#') {
        return None;
    }
    let p: Vec<&str> = if r.contains('·') {
        r.split('·').map(|x| x.trim()).collect()
    } else if r.contains('\t') {
        r.split('\t').map(|x| x.trim()).collect()
    } else {
        r.split('|').map(|x| x.trim()).collect()
    };
    if p.len() < 3 {
        return None;
    }
    // verdictul e al treilea câmp; dacă lipsește cuvintele, al doilea
    let (k, v) = p.iter().enumerate().skip(1).find(|(_, x)| VERDICTE.contains(&x.to_uppercase().as_str()))?;
    let id = p[0].trim_matches('`');
    if id.is_empty() {
        return None;
    }
    let mut verdict = v.to_uppercase();
    if verdict == "PASTREZ" {
        verdict = String::from("PĂSTREZ");
    }
    let cod = p.get(k + 1).map(|x| String::from(x.split_whitespace().next().unwrap_or(""))).unwrap_or_default();
    Some(Verdict { id: String::from(id), verdict, cod })
}
