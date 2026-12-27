"""CM-1 — scurgerile examenului mic de conversație față de un amestec de antrenare (regula din `../PROPUNERE.md` §4,
scrisă înainte de orice cifră). Pe workstation, unde sunt datele; doar citește. Cere numpy (ca R4).

    python scurgeri_cm.py --itemi itemi_cm.jsonl --surse surse_zero.json --iesire scurgeri_cm_<linia>.json

Aceleași bucăți de 50 de caractere și aceeași căutare ca R4 (`examene/r4/program/scurgeri.py`, importate, nu copiate);
același `surse_zero.json` ca R4 la linia de la zero (`examene/r4/zero/`, felul sursei nu contează aici: nu e regulă de
dată, doar verificarea pe text). Regula:
1. **formula comună** = amprentă care apare în textul propriu (întrebare + răspuns) a ≥ 3 itemi CM; nu scoate itemul;
2. un item iese dacă e găsită o singură bucată proprie din întrebare + răspuns;
3. la CM-X, un paragraf găsit în proporție de ≥ 50 % scoate toate întrebările lui;
4. după scoatere, bucățile proprii rămase = 0.
Se rulează pentru **fiecare** linie comparată (martorul și linia nouă); se notează doar itemii rămași în **toate**
(`noteaza_cm.py` primește toate fișierele de scurgeri și scoate reuniunea).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

_R4 = Path(__file__).resolve().parents[2] / "r4"
sys.path.insert(0, str(_R4 / "zero"))
from scurgeri_zero import SurseGresite, citeste_surse  # noqa: E402  (pune și calea spre r4/program)
from scurgeri import amprente, gaseste, normal  # noqa: E402

VERSIUNE = "cm-1.0"
PRAG_COMUNA = 3
PRAG_PARAGRAF = 0.5


def citeste_jsonl(cale: Path) -> list[dict]:
    with cale.open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def texte(itemi: list[dict]) -> tuple[dict[str, str], dict[str, str], dict[str, list[str]]]:
    """(id → întrebare + răspuns, paragraf → textul lui, paragraf → id-urile lui)."""
    proprii, paragrafe, ai_par = {}, {}, defaultdict(list)
    for it in itemi:
        p = it["prompt"]
        intreb = p.rsplit("\nÎntrebare: ", 1)[-1] if "\nÎntrebare: " in p else p.removeprefix("Întrebare: ")
        proprii[it["id"]] = intreb.removesuffix("\nRăspuns:") + "\n" + it["raspuns"].strip()
        if p.startswith("Text: ") and it.get("paragraf"):
            paragrafe[it["paragraf"]] = p[len("Text: "):].split("\nÎntrebare: ", 1)[0]
            ai_par[it["paragraf"]].append(it["id"])
    return proprii, paragrafe, dict(ai_par)


def judeca_cm(itemi: list[dict], gasite: np.ndarray) -> dict:
    proprii, paragrafe, ai_par = texte(itemi)
    amp = {i: np.unique(amprente(normal(t))).tolist() for i, t in proprii.items()}
    cate: dict[int, int] = defaultdict(int)
    for a in amp.values():
        for x in a:
            cate[x] += 1
    comune = {x for x, n in cate.items() if n >= PRAG_COMUNA}
    g_arr = np.unique(np.asarray(gasite, dtype=np.uint64))
    gas = set(g_arr.tolist())
    fel = {it["id"]: it["fel"] for it in itemi}
    excl: dict[str, str] = {}
    doar_comune = 0
    for i, a in amp.items():
        atinse = [x for x in a if x in gas]
        if any(x not in comune for x in atinse):
            excl[i] = "bucată proprie a întrebării / răspunsului găsită"
        elif atinse:
            doar_comune += 1
    par_scoase = 0
    for par, t in paragrafe.items():
        a = np.unique(amprente(normal(t)))
        if len(a) and float(np.isin(a, g_arr).mean()) >= PRAG_PARAGRAF:
            par_scoase += 1
            for i in ai_par[par]:
                excl.setdefault(i, "paragraful găsit (≥ 50 %)")
    pe_fel: dict[str, dict] = {}
    for i in proprii:
        s = pe_fel.setdefault(fel[i], {"itemi": 0, "scosi": 0, "raman": 0})
        s["itemi"] += 1
        s["scosi" if i in excl else "raman"] += 1
    motive: dict[str, int] = defaultdict(int)
    for m in excl.values():
        motive[m] += 1
    ramase = sum(1 for i, a in amp.items() if i not in excl and any(x in gas and x not in comune for x in a))
    return {"versiune": VERSIUNE, "prag_formula_comuna_itemi": PRAG_COMUNA, "amprente_comune": len(comune),
            "excluse": sorted(excl), "motive": dict(motive), "pe_fel": pe_fel, "paragrafe_scoase": par_scoase,
            "atinse_doar_prin_formule_comune": doar_comune, "potriviri_ramase_in_ce_se_noteaza": ramase}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--itemi", type=Path, required=True)
    p.add_argument("--surse", type=Path, required=True)
    p.add_argument("--iesire", type=Path, required=True)
    p.add_argument("--caractere", type=int, default=10_000_000)
    a = p.parse_args(argv)
    try:
        cai, _d, randuri = citeste_surse(json.loads(a.surse.read_text(encoding="utf-8")))
    except (SurseGresite, ValueError) as e:
        print(f"OPRIT: {e}", flush=True)
        return 2
    lipsa = [str(c) for c in cai if not c.exists()]
    if lipsa:
        print(f"OPRIT: lipsesc {len(lipsa)} surse: {lipsa}", flush=True)
        return 2
    itemi = citeste_jsonl(a.itemi)
    proprii, paragrafe, _ap = texte(itemi)
    toate = [np.unique(amprente(normal(t))) for t in list(proprii.values()) + list(paragrafe.values())]
    ex = np.unique(np.concatenate([x for x in toate if len(x)] or [np.zeros(0, np.uint64)]))
    gasite = gaseste(ex, cai, a.caractere, lambda t: print(t, flush=True))
    rez = judeca_cm(itemi, gasite)
    rez["surse"] = randuri
    a.iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f, s in sorted(rez["pe_fel"].items()):
        print(f"{f}: {s['itemi']} itemi, scoși {s['scosi']}, rămân {s['raman']}")
    print(f"bucăți proprii rămase: {rez['potriviri_ramase_in_ce_se_noteaza']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
