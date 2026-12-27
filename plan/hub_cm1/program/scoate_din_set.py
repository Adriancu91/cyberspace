"""CM-1 — ce trebuie scos dintr-un set de antrenare ca examenul mic de conversație să rămână ținut deoparte.

Doar Python standard (merge și pe TUF, lângă `aduna_set`). Pentru seturile care au **aceleași pagini** scoase cu alt
program (discuțiile Wikipediei de pe TUF au alte id-uri decât `extrage.py`), lista de id-uri a lui `construieste_cm.py`
nu ajunge: aici se caută **pe text**. O înregistrare a setului se scoate dacă are **o bucată proprie** de 50 de caractere
(normalizate ca la R4: ș/ț cu virgulă, litere mici, spațiile adunate) din întrebarea sau răspunsul unui item CM.
Bucățile care apar în ≥ 3 itemi CM sunt formule comune și nu se numără (ca la `scurgeri_cm.py`).

    python scoate_din_set.py --itemi itemi_cm.jsonl --set set.jsonl --ids-scoase cm_ids.txt --numaratori cm_num.json

`--ids-scoase`: un id pe rând, în forma pe care o citește `aduna_set --examene` (rândurile cu `#` se sar);
`--numaratori`: doar numere (pentru hub). Refuză (cod 2, nimic scris) o înregistrare scoasă fără id, cu id dublat
sau cu id care conține tab, `·`, `|` ori capăt de rând. Doar citește setul.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

LUNGIME = 50
PRAG_COMUNA = 3
SEDILA = str.maketrans({"ş": "ș", "Ş": "Ș", "ţ": "ț", "Ţ": "Ț"})
_SPATII = re.compile(r"\s+")
_ID_RAU = re.compile(r"[\t\n\r·|]")


def normal(t: str) -> str:
    """La fel ca `examene/r4/program/scurgeri.normal`."""
    return _SPATII.sub(" ", t.translate(SEDILA).lower())


def bucati(t: str) -> set[str]:
    t = normal(t)
    return {t[i:i + LUNGIME] for i in range(len(t) - LUNGIME + 1)}


def text_propriu(it: dict) -> str:
    p = it["prompt"]
    q = p.rsplit("\nÎntrebare: ", 1)[-1] if "\nÎntrebare: " in p else p.removeprefix("Întrebare: ")
    return q.removesuffix("\nRăspuns:") + "\n" + it["raspuns"].strip()


def bucati_examen(itemi: list[dict]) -> tuple[set[str], int]:
    cate: dict[str, int] = defaultdict(int)
    for it in itemi:
        for b in bucati(text_propriu(it)):
            cate[b] += 1
    proprii = {b for b, n in cate.items() if n < PRAG_COMUNA}
    return proprii, len(cate) - len(proprii)


def texte_inregistrare(o) -> list[str]:
    if isinstance(o, str):
        return [o]
    if isinstance(o, list):
        return [t for x in o for t in texte_inregistrare(x)]
    if isinstance(o, dict):
        return [t for k, v in o.items() if k != "id" for t in texte_inregistrare(v)]
    return []


def are_bucata(texte: list[str], proprii: set[str]) -> bool:
    for t in texte:
        t = normal(t)
        for i in range(len(t) - LUNGIME + 1):
            if t[i:i + LUNGIME] in proprii:
                return True
    return False


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--itemi", type=Path, required=True)
    p.add_argument("--set", type=Path, required=True)
    p.add_argument("--ids-scoase", type=Path, required=True)
    p.add_argument("--numaratori", type=Path, required=True)
    a = p.parse_args(argv)
    with a.itemi.open(encoding="utf-8") as f:
        itemi = [json.loads(r) for r in f if r.strip()]
    proprii, comune = bucati_examen(itemi)
    scoase, vazute, total = [], set(), 0
    with a.set.open(encoding="utf-8") as f:
        for r in f:
            if not r.strip():
                continue
            o = json.loads(r)
            total += 1
            if not are_bucata(texte_inregistrare(o), proprii):
                continue
            i = o.get("id") if isinstance(o, dict) else None
            if not isinstance(i, str) or not i or i.startswith("#") or _ID_RAU.search(i) or i in vazute:
                print(f"REFUZ: înregistrarea {total} are un id nepotrivit pentru `aduna_set` (lipsă, dublat sau semne)")
                return 2
            vazute.add(i)
            scoase.append(i)
    a.ids_scoase.write_text("# CM-1: înregistrări scoase din set (bucăți proprii ale examenului)\n"
                            + "".join(x + "\n" for x in scoase), encoding="utf-8", newline="\n")
    num = {"itemi_cm": len(itemi), "bucati_proprii": len(proprii), "bucati_comune": comune,
           "inregistrari": total, "scoase": len(scoase), "raman": total - len(scoase)}
    a.numaratori.write_text(json.dumps(num, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(num, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
