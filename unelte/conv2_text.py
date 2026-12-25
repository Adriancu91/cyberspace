"""Din fișiere `.jsonl` (sursele `conversatie-2`, R1 ascuns, EC-1), texte simple pentru `unelte/scurgeri_examen.py` (S227).

Fiecare înregistrare devine un bloc: câmpurile de text, în ordinea de mai jos, unite cu un rând nou, fără să schimbe
vreun cuvânt. Blocurile sunt despărțite de SEPARATOR (același ca la examen), deci `scurgeri_examen.py` le vede ca
texte separate. Câmpurile care nu sunt text (numere, da/nu, liste goale) se sar.

    python unelte/conv2_text.py date/conv2/jsonl/xquad_ro.jsonl ... --dosar lucru/conv2/text

Ieșirea: `<dosar>/<nume>.txt` pentru fiecare intrare și un rând JSON cu câte blocuri s-au scris.
Doar citire din intrări; nu atinge datele, examenele sau jurnalul.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SEPARATOR = "<|endoftext|>"  # ca în unelte/examen_validari_ws.py
CAMPURI = ("prompt", "intrebare", "raspuns", "text")  # apoi „replici” (listă de texte)


def text_inregistrare(r: dict) -> str:
    parti = [r[k] for k in CAMPURI if isinstance(r.get(k), str) and r[k].strip()]
    parti += [x for x in (r.get("replici") or []) if isinstance(x, str) and x.strip()]
    return "\n".join(parti)


def converteste(intrare: Path, iesire: Path) -> int:
    blocuri = []
    with intrare.open(encoding="utf-8") as f:
        for rand in f:
            if rand.strip():
                t = text_inregistrare(json.loads(rand))
                if t:
                    blocuri.append(t)
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_bytes(("\n" + SEPARATOR + "\n").join(blocuri).encode("utf-8"))
    return len(blocuri)


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="jsonl → text simplu, un bloc pe înregistrare")
    p.add_argument("intrari", nargs="+")
    p.add_argument("--dosar", default="lucru/conv2/text")
    a = p.parse_args(argv)
    cate = {Path(i).stem: converteste(Path(i), Path(a.dosar) / (Path(i).stem + ".txt")) for i in a.intrari}
    print(json.dumps(cate, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
