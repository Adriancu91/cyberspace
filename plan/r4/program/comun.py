"""Bucățile comune ale programelor R4 (subiectele oficiale de Evaluare Națională și Bacalaureat). Doar Python standard.

Legea (Adrian, 23 dec 2026 10:48, `DECIZII.md`): subiectele și baremele oficiale **doar ca examen, niciodată ca text de
învățare**; **textele nu intră în hub** — în hub stau doar programele, regulile și (după prima rulare) manifestul cu
adresele și sumele. Nimic din ce fac programele de aici nu e scris de un model: itemii și răspunsurile corecte vin
întocmai din subiect și din barem; programul doar le taie și le așază.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Iterable

SEDILA = str.maketrans({"ş": "ș", "Ş": "Ș", "ţ": "ț", "Ţ": "Ț"})
GAZDA = "subiecte.edu.ro"
ANI_IMPLICITI = (2024, 2025, 2026)
TEMEI = ("text oficial al Ministerului Educației (subiecte.edu.ro); licență neverificată; folosit DOAR ca examen, "
         "niciodată ca text de învățare, și nepus în hub (Adrian, 23 dec 2026 10:48, DECIZII.md)")
DATA_REGULII = "2026-12-23"


def iesire_utf8() -> None:
    """1.11 (centrul, 25 dec 23:09): ieșirea programelor se scrie mereu în UTF-8, oricare ar fi consola. Pe Windows
    țeava scrie altfel în cp1252, iar „ț” / „ș” opresc programul (UnicodeEncodeError); `-I` ignoră PYTHONUTF8 și
    PYTHONIOENCODING, deci îndreptarea stă în program. O ieșire fără `reconfigure` (de ex. StringIO) se lasă în pace."""
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError, OSError):
            pass

# ---------------------------------------------------------------- texte
_SPATII = re.compile(r"[ \t\u00a0\u2007\u202f]+")


def normalizeaza(text: str) -> str:
    """ș/ț cu virgulă; NFC; spațiile dintr-un rând adunate într-unul; capetele de rând unificate."""
    text = unicodedata.normalize("NFC", text).translate(SEDILA)
    text = text.replace("\r\n", "\n").replace("\r", "\n").replace("\f", "\n\f\n")
    text = text.replace("\u00ad", "")
    return "\n".join(_SPATII.sub(" ", r).strip() for r in text.split("\n"))


def sha256_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with cale.open("rb") as f:
        for bucata in iter(lambda: f.read(1 << 20), b""):
            h.update(bucata)
    return h.hexdigest()


def sha256_octeti(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def citeste_jsonl(cale: Path) -> list[dict]:
    with cale.open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def scrie_jsonl(cale: Path, randuri: Iterable[dict]) -> int:
    n = 0
    with cale.open("w", encoding="utf-8", newline="\n") as f:
        for r in randuri:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
            n += 1
    return n


# ---------------------------------------------------------------- clasificarea fișierelor
_LIMBA = re.compile(r"(?:^|[_\-.])(L[A-Z]{2})(?=[_\-.]|$)")
_STRAIN = re.compile(r"(?i)maghiar|german|sarb|slovac|ucrainean|croat|ceh|turc|polon|italian|bulgar|materna|"
                     r"_lm[a-z]{1,2}[_.]|_lg[_.]|_lmg")


def alta_proba_e_c(nume: str) -> bool:
    """Bac E.c e proba „obligatorie a profilului”: matematică la real, **istorie** la uman. Un fișier E.c fără
    „matematic” în nume nu e R4 (1.6: la rularea din 24 dec, `E_c_istorie_…` intrase la R4-BAC-MAT)."""
    n = Path(nume).name.lower()
    return bool(re.match(r"e_c_", n)) and n.endswith(".pdf") and not re.search(r"matematic|_mate", n)


def clasifica(url: str, nume: str) -> dict | None:
    """Din adresă și din numele fișierului: examenul, sesiunea, proba, felul (subiect / barem). None = nu ne trebuie.

    Doar fișierele în limba română: un nume cu `_LRO` sau fără semn de limbă; cele pentru minorități (`_LMA`, `_LMG`,
    „maghiară”, „limba maternă” …) nu intră. Probele: română (EN: limba și literatura română; Bac: E.a) și matematică
    (EN; Bac: E.c, toate profilurile)."""
    cale = url.lower()
    n = nume.lower()
    seg = [s for s in re.split(r"[/]", cale) if s]
    if "evaluarenationala" in seg or re.search(r"(?i)en_?viii|envii|evaluare", n):
        examen = "EN"
    elif "bacalaureat" in seg or re.search(r"(?i)^e_[ac]_|bac", n):
        examen = "BAC"
    else:
        return None
    if any(s.startswith("evaluarenationala") and s != "evaluarenationala" for s in seg):
        return None                                       # EN clasa a II-a / a IV-a / a VI-a: nu
    limbi = set(_LIMBA.findall(Path(nume).stem.upper()))
    if _STRAIN.search(n) or (limbi and "LRO" not in limbi):
        return None
    if alta_proba_e_c(nume):
        return None                                       # Bac E.c istorie (profilul uman): nu e matematică
    if re.search(r"(?i)matematic|^e_c_|_mate", n):
        proba = "matematica"
    elif re.search(r"(?i)roman|^e_a_|limba_si_literatura", n) and "materna" not in n:
        proba = "romana"
    else:
        return None
    if "simulare" in cale:
        sesiune = "simulare"
    elif re.search(r"model", cale + "/" + n):
        sesiune = "model"
    else:
        sesiune = "examen"
    fel = "barem" if re.search(r"(?i)(?:^|[_\-\s.])bar(?:em|eme)?(?:[_\-\s.\d]|$)", n) else "subiect"
    an = None
    for s in seg + [n]:
        m = re.search(r"(?<!\d)(20[12]\d)(?!\d)", s)
        if m:
            an = int(m.group(1))
            break
    return {"examen": examen, "proba": proba, "sesiune": sesiune, "fel": fel, "an": an}


def cheie_pereche(nume: str) -> str:
    """Cheia care leagă subiectul de baremul lui: numele fără extensie, fără cuvintele bar / var / test / subiect."""
    n = Path(nume).stem.lower()
    n = re.sub(r"(?:^|[_\-\s.])(?:barem|bareme|bar|varianta|var|test|subiect|subiecte|sub)(?=[_\-\s.\d]|$)", "_", n)
    n = re.sub(r"[_\-\s.]+", "_", n).strip("_")
    return n


# ---------------------------------------------------------------- prompturi (ca la celelalte examene din `examene/`)
def prompt_alegere(pasaj: str, enunt: str) -> str:
    if pasaj:
        return f"Text: {pasaj}\nÎntrebare: {enunt}\nRăspuns:"
    return f"Întrebare: {enunt}\nRăspuns:"
