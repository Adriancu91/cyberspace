"""Bucăți comune pentru sursele de conversație, valul doi (agentul `examene`, pasul 8).

Doar Python standard. Nimic de aici nu scrie text de antrenare sau de examen: programele doar aduc, despart,
curăță și numără texte scrise de oameni, din surse publice cu licența notată (`../MANIFEST_SURSE.json`).
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path
from typing import Iterable, Iterator

SEDILA = str.maketrans({"ş": "ș", "ţ": "ț", "Ş": "Ș", "Ţ": "Ț"})
CUVINTE_BUCATA = 6        # ca la EC-1 N4 (formulări): bucăți de 6 cuvinte
LITERE_BUCATA = 50        # ca `scurgeri_examen.py`: bucăți de 50 de litere


def sha256_octeti(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for bucata in iter(lambda: f.read(1 << 20), b""):
            h.update(bucata)
    return h.hexdigest()


def normalizeaza(text: str) -> str:
    """Ca la W2: ș/ț cu virgulă; capetele de rând unificate; spațiile de la capete scoase."""
    text = text.translate(SEDILA).replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(r.rstrip() for r in text.split("\n")).strip()


def pliaza(text: str) -> str:
    """Pentru comparații: fără diacritice, litere mici, doar litere și cifre despărțite de un spațiu."""
    t = unicodedata.normalize("NFKD", text.translate(SEDILA).lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return " ".join(re.findall(r"[0-9a-z]+", t))


def bucati_cuvinte(text: str, n: int = CUVINTE_BUCATA) -> set[str]:
    c = pliaza(text).split()
    return {" ".join(c[i:i + n]) for i in range(len(c) - n + 1)}


def bucati_litere(text: str, n: int = LITERE_BUCATA) -> set[str]:
    """Bucăți de n caractere din textul pliat fără spații, cu pas n/2 (ca să prindă și mutările mici)."""
    t = pliaza(text).replace(" ", "")
    pas = max(1, n // 2)
    return {t[i:i + n] for i in range(0, max(0, len(t) - n + 1), pas)}


def bucati_litere_toate(text: str, n: int = LITERE_BUCATA) -> Iterator[str]:
    """Toate bucățile de n caractere (pas 1), pentru textul sursă: orice bucată de examen care apare e prinsă."""
    t = pliaza(text).replace(" ", "")
    for i in range(0, max(0, len(t) - n + 1)):
        yield t[i:i + n]


def scrie_jsonl(cale: Path, randuri: Iterable[dict]) -> int:
    n = 0
    Path(cale).parent.mkdir(parents=True, exist_ok=True)
    with Path(cale).open("w", encoding="utf-8", newline="\n") as f:
        for r in randuri:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
            n += 1
    return n


def citeste_jsonl(cale: Path) -> list[dict]:
    with Path(cale).open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def prompt_intrebare(intrebare: str, context: str | None = None) -> str:
    """Formatul Kronos (`module/model_conversatie.intrebarea`): [Text: …⏎]Întrebare: …⏎Răspuns:"""
    if context:
        return f"Text: {context}\nÎntrebare: {intrebare}\nRăspuns:"
    return f"Întrebare: {intrebare}\nRăspuns:"
