"""Notează R4 din biții dați de unealta Kronos. Determinist, fără alt AI, doar Python standard.

    python noteaza.py --dest D:/kronos/examene_r4 --raspunsuri biti.jsonl --excluse scurgeri_r4.json
                      --iesire nota_r4.json

`biti.jsonl`: un rând pe fiecare rând din `itemi_r4.jsonl`: {"id": …, "biti": <biți pe tot răspunsul>, "octeti": …}
(biții doar pe `raspuns`, cu `prompt` în față, tăiat din stânga dacă nu încape). Refuză dacă suma lui `itemi_r4.jsonl`
nu e cea din `MANIFEST.json`, dacă lipsește sau prisosește un id, dacă `octeti` nu e lungimea UTF-8 a răspunsului, sau
dacă lipsește `--excluse` (R4 nu se notează fără verificarea scurgerilor).
Alegerea: varianta cu cei mai puțini biți pe octet („norm”, principala) sau în total („brut”); la egalitate creditul
se împarte. Biții (Bac): biți pe octet pe tot textul notat. Principala fiecărei părți: `PRINCIPALA` (fixată înainte).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import citeste_jsonl, iesire_utf8, sha256_fisier  # noqa: E402

ITEMI = "itemi_r4.jsonl"
PRINCIPALA = {"R4-EN": "acc_norm", "R4-EN-MAT": "acc_norm", "R4-EN-RO": "acc_norm",
              "R4-BAC-MAT": "bpb", "R4-BAC-RO": "bpb"}


def wilson(k: float, n: int, z: float = 1.96) -> list[float]:
    if n == 0:
        return [0.0, 0.0]
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    d = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - d, 4), round(c + d, 4)]


def credit(valori: list[float], corect: int) -> float:
    m = min(valori)
    castig = [i for i, v in enumerate(valori) if v <= m + 1e-12]
    return 1.0 / len(castig) if corect in castig else 0.0


def noteaza(itemi: list[dict], biti: dict[str, dict], excluse: set[str]) -> dict:
    ids = {r["id"] for r in itemi}
    if set(biti) != ids:
        lipsa, prisos = sorted(ids - set(biti))[:5], sorted(set(biti) - ids)[:5]
        raise SystemExit(f"REFUZ: id-urile nu se potrivesc (lipsă {lipsa}, în plus {prisos})")
    alegeri: dict[tuple[str, str], list[dict]] = defaultdict(list)
    bpb: dict[str, list] = defaultdict(lambda: [0.0, 0, 0])
    for r in itemi:
        b = biti[r["id"]]
        if int(b["octeti"]) != len(r["raspuns"].encode("utf-8")):
            raise SystemExit(f"REFUZ: {r['id']} are {b['octeti']} octeți, aștept {len(r['raspuns'].encode())}")
        if not (math.isfinite(float(b["biti"])) and float(b["biti"]) >= 0):
            raise SystemExit(f"REFUZ: {r['id']} are biți nevalizi: {b['biti']!r}")
        if r["grup"] in excluse:
            continue
        if r["conditie"] == "biti":
            s = bpb[r["examen"]]
            s[0] += float(b["biti"])
            s[1] += int(b["octeti"])
            s[2] += 1
        else:
            alegeri[(r["examen"], r["grup"])].append({**r, "biti": float(b["biti"]), "octeti": int(b["octeti"])})
    pe: dict[str, dict] = defaultdict(lambda: {"n": 0, "acc_norm": 0.0, "acc_brut": 0.0, "sansa": 0.0})
    for (parte, g), var in sorted(alegeri.items()):
        var.sort(key=lambda v: int(v["id"].rsplit("-v", 1)[1]))
        corect = [i for i, v in enumerate(var) if v["corect"]]
        if len(corect) != 1 or len(var) != 4:
            raise SystemExit(f"REFUZ: grupul {g} are {len(var)} variante și {len(corect)} corecte")
        for p in (parte, "R4-EN"):
            s = pe[p]
            s["n"] += 1
            s["acc_norm"] += credit([v["biti"] / v["octeti"] for v in var], corect[0])
            s["acc_brut"] += credit([v["biti"] for v in var], corect[0])
            s["sansa"] += 0.25
    nota: dict = {}
    for parte, s in sorted(pe.items()):
        n = s["n"]
        nota[parte] = {"n": n, "acc_norm": round(s["acc_norm"] / n, 4), "acc_brut": round(s["acc_brut"] / n, 4),
                       "sansa": round(s["sansa"] / n, 4), "interval_95_principala": wilson(s["acc_norm"], n),
                       "principala": PRINCIPALA[parte]}
    for parte, (bt, oc, n) in sorted(bpb.items()):
        nota[parte] = {"n": n, "bpb": round(bt / oc, 6) if oc else None, "octeti": int(oc), "principala": "bpb"}
    return nota


def main() -> None:
    iesire_utf8()                                    # 1.11: UTF-8 și pe Windows
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True)
    p.add_argument("--raspunsuri", type=Path, required=True)
    p.add_argument("--excluse", type=Path, required=True)
    p.add_argument("--iesire", type=Path, required=True)
    a = p.parse_args()
    man = json.loads((a.dest / "MANIFEST.json").read_text(encoding="utf-8"))
    if sha256_fisier(a.dest / ITEMI) != man["desfacute"][ITEMI]["sha256"]:
        raise SystemExit(f"REFUZ: {ITEMI} nu are suma din MANIFEST.json")
    sc = json.loads(a.excluse.read_text(encoding="utf-8"))
    if sc.get("potriviri_ramase_in_ce_se_noteaza", 1) != 0:
        raise SystemExit("REFUZ: scurgerile nu sunt la zero după scoatere")
    itemi = citeste_jsonl(a.dest / ITEMI)
    biti: dict[str, dict] = {}
    for r in citeste_jsonl(a.raspunsuri):
        if r["id"] in biti:
            raise SystemExit(f"REFUZ: id dublu în răspunsuri: {r['id']}")
        biti[r["id"]] = r
    nota = noteaza(itemi, biti, set(sc["excluse"]))
    nota["_"] = {"examen": "R4", "sha256_itemi": man["desfacute"][ITEMI]["sha256"], "excluse": len(sc["excluse"]),
                 "ani_scosi": sc.get("ani_scosi", []), "data_surse": sc.get("data_surse"),
                 "raspunsuri": a.raspunsuri.name}
    a.iesire.write_text(json.dumps(nota, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(nota, ensure_ascii=False, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
