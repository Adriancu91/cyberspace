"""CM-1 — notarea examenului mic de conversație (determinist, fără alt AI; regula din `../PROPUNERE.md` §5).

Doar Python standard. Notează un fișier de biți scos de unealta lui Kronos (JSONL: `id`, `biti`, `octeti` — biții și
octeții **doar pe răspuns**, ca la EC-1 N1), nu atinge codul Kronos.

    python noteaza_cm.py --dosar <ieșirea lui construieste_cm.py> --biti biti_cm.jsonl
                         --excluse scurgeri_cm_martor.json scurgeri_cm_linia_noua.json --iesire nota_cm.json

- Refuză dacă o sumă din `SHA256SUMS` nu se potrivește, dacă un fișier de scurgeri nu are bucățile proprii rămase = 0,
  dacă lipsește un id rămas sau dacă un rând are `octeti` ≠ octeții UTF-8 ai răspunsului.
- Scoate **reuniunea** itemilor excluși din toate fișierele de scurgeri (aceiași itemi pentru toate liniile comparate).
- Note: `bpb` (biți pe octet, adunați pe octeți) pe CM-O, CM-C, CM-X și **CM-D = CM-O + CM-C** (principala);
  mai mic = mai bine. Valabil doar dacă CM-D are ≥ 150 de itemi rămași și CM-X ≥ 150 (altfel „doar scris”).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

VERSIUNE = "cm-1.0"
ITEMI = "itemi_cm.jsonl"
MIN_D, MIN_X = 150, 150
PARTI = {"CM-O": ("cm_oracol",), "CM-C": ("cm_cafenea",), "CM-X": ("cm_xquad",), "CM-D": ("cm_oracol", "cm_cafenea")}


class Refuz(Exception):
    pass


def sha256(cale: Path) -> str:
    return hashlib.sha256(cale.read_bytes()).hexdigest()


def verifica_sume(dosar: Path) -> None:
    for r in (dosar / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not r.strip():
            continue
        s, nume = r.split("  ", 1)
        if sha256(dosar / nume) != s:
            raise Refuz(f"suma lui {nume} nu se potrivește")


def citeste_jsonl(cale: Path) -> list[dict]:
    with cale.open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def noteaza(itemi: list[dict], biti: dict[str, dict], excluse: set[str]) -> dict:
    ramasi = [it for it in itemi if it["id"] not in excluse]
    for it in ramasi:
        b = biti.get(it["id"])
        if b is None:
            raise Refuz(f"lipsește rândul de biți pentru {it['id']}")
        if int(b["octeti"]) != len(it["raspuns"].encode("utf-8")):
            raise Refuz(f"octeții lui {it['id']} nu sunt cei ai răspunsului")
    rez: dict = {"versiune": VERSIUNE, "excluse": len(excluse & {it["id"] for it in itemi}), "parti": {}}
    for parte, feluri in PARTI.items():
        sel = [it for it in ramasi if it["fel"] in feluri]
        o = sum(int(biti[it["id"]]["octeti"]) for it in sel)
        b = sum(float(biti[it["id"]]["biti"]) for it in sel)
        rez["parti"][parte] = {"itemi": len(sel), "octeti": o, "bpb": round(b / o, 6) if o else None}
    d, x = rez["parti"]["CM-D"]["itemi"], rez["parti"]["CM-X"]["itemi"]
    rez["valabil"] = bool(d >= MIN_D and x >= MIN_X)
    rez["principala"] = "CM-D bpb" if rez["valabil"] else f"doar scris (CM-D {d} / CM-X {x}, pragul {MIN_D} / {MIN_X})"
    return rez


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dosar", type=Path, required=True)
    p.add_argument("--biti", type=Path, required=True)
    p.add_argument("--excluse", type=Path, nargs="+", required=True)
    p.add_argument("--iesire", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        verifica_sume(a.dosar)
        excl: set[str] = set()
        for c in a.excluse:
            sc = json.loads(c.read_text(encoding="utf-8"))
            if sc.get("potriviri_ramase_in_ce_se_noteaza", 1) != 0:
                raise Refuz(f"{c.name}: scurgerile nu sunt la zero după scoatere")
            excl |= set(sc["excluse"])
        biti = {r["id"]: r for r in citeste_jsonl(a.biti)}
        rez = noteaza(citeste_jsonl(a.dosar / ITEMI), biti, excl)
    except Refuz as e:
        print(f"REFUZ: {e}", flush=True)
        return 2
    rez["sha256_itemi"] = sha256(a.dosar / ITEMI)
    a.iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for parte, s in rez["parti"].items():
        print(f"{parte}: {s['itemi']} itemi, bpb {s['bpb']}")
    print(rez["principala"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
