"""R4 — diagnosticul scurgerilor după S245: DOAR NUMERE, nu judecă nimic și nu schimbă nicio regulă.

Scris de agentul `examene`, 27 dec 2026, DUPĂ ce S245 a arătat „ani scoși: EN 2026” (57 de itemi scoși). De aceea nu
poate „salva” R4 pentru modelele de azi: regula din `../PREINREGISTRARE.md` rămâne cum e (`DECIZII.md`, principiul 27).
Răspunde doar la o întrebare: bucățile de 50 de caractere găsite în antrenare sunt **formule comune** (rânduri de
instrucțiuni care se repetă în multe itemi ai examenului) sau **conținutul itemilor**? Cifra ajută la o eventuală
pre-înregistrare nouă, pentru o linie nouă de model (de ex. Kronos de la zero), scrisă înainte de orice cifră a ei.

Pe workstation, după `scurgeri.py` (nu mai citește datele de antrenare; ține câteva secunde):

    python diagnostic_scurgeri.py --dest D:/kronos/examene_r4 --scurgeri D:/kronos/examene_r4/scurgeri_r4.json
                                  --iesire D:/kronos/examene_r4/diagnostic_scurgeri.json

Ieșirea are doar numere și numele părților (R4-EN-MAT …): niciun text, niciun nume de grup, nicio amprentă.
Folosește aceleași funcții ca `../program/scurgeri.py` (importate, nu copiate). Cere numpy. Doar citește.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

_PROGRAM = Path(__file__).resolve().parent.parent / "program"
sys.path.insert(0, str(_PROGRAM))
from comun import citeste_jsonl, iesire_utf8  # noqa: E402
from scurgeri import amprente, normal, texte_examen  # noqa: E402

VERSIUNE = "1.0"
PRAG_COMUNA = 3          # o amprentă e „formulă comună” dacă apare în întrebarea a ≥ 3 grupuri diferite ale examenului
TREPTE_N = ((1, 1, "1"), (2, 3, "2-3"), (4, 10, "4-10"), (11, 10**9, "11+"))
TREPTE_PARTE = ((0.0, 0.05, "sub 5%"), (0.05, 0.25, "5-25%"), (0.25, 0.5, "25-50%"), (0.5, 1.01, "50% sau mai mult"))
TREPTE_PASAJ = ((0.0, 0.0, "0"), (1e-12, 0.10, "sub 10%"), (0.10, 0.5, "10-50%"), (0.5, 1.01, "50% sau mai mult"))


def _treapta(x: float, trepte) -> str:
    """Treptele de numere întregi (TREPTE_N) sunt închise la ambele capete; cele de părți, [jos, sus), afară de „0”."""
    for jos, sus, nume in trepte:
        if trepte is TREPTE_N:
            if jos <= x <= sus:
                return nume
        elif (x == jos) if jos == sus else (jos <= x < sus):
            return nume
    return trepte[-1][2]


def diagnostic(itemi: list[dict], gasite: np.ndarray) -> dict:
    intrebari, pasaje, meta = texte_examen(itemi)
    amp_grup = {g: np.unique(amprente(normal(t))) for g, t in intrebari.items()}
    # în câte grupuri diferite apare fiecare amprentă (în întrebare + variante)
    cate_grupuri: dict[int, int] = defaultdict(int)
    for a in amp_grup.values():
        for x in a.tolist():
            cate_grupuri[x] += 1
    gasite = np.unique(np.asarray(gasite, dtype=np.uint64))
    rez: dict = {"versiune": VERSIUNE, "prag_formula_comuna_grupuri": PRAG_COMUNA, "pe_parte": {}, "pe_an": {}}
    pe_an: dict[str, dict] = {}
    for g in sorted(meta):
        m = meta[g]
        parte = m["examen"]
        s = rez["pe_parte"].setdefault(parte, {
            "grupuri": 0, "atinse": 0, "atinse_doar_prin_formule_comune": 0,
            "amprente_gasite_pe_grup": {n: 0 for _a, _b, n in TREPTE_N},
            "parte_gasita_din_intrebare": {n: 0 for _a, _b, n in TREPTE_PARTE},
            "cu_pasaj": 0, "acoperire_pasaj": {n: 0 for _a, _b, n in TREPTE_PASAJ},
            "maxim_amprente_gasite": 0})
        an = pe_an.setdefault(f"{parte.split('-')[1]} {m['an']}", {"grupuri": 0, "atinse": 0,
                                                                   "atinse_doar_prin_formule_comune": 0})
        s["grupuri"] += 1
        an["grupuri"] += 1
        a = amp_grup.get(g, np.zeros(0, np.uint64))
        gas = a[np.isin(a, gasite)] if len(a) else a
        n = int(len(gas))
        if n:
            s["atinse"] += 1
            an["atinse"] += 1
            s["amprente_gasite_pe_grup"][_treapta(n, TREPTE_N)] += 1
            s["parte_gasita_din_intrebare"][_treapta(n / len(a), TREPTE_PARTE)] += 1
            s["maxim_amprente_gasite"] = max(s["maxim_amprente_gasite"], n)
            if all(cate_grupuri[x] >= PRAG_COMUNA for x in gas.tolist()):
                s["atinse_doar_prin_formule_comune"] += 1
                an["atinse_doar_prin_formule_comune"] += 1
        if g in pasaje:
            p = np.unique(amprente(normal(pasaje[g])))
            if len(p):
                s["cu_pasaj"] += 1
                s["acoperire_pasaj"][_treapta(float(np.isin(p, gasite).mean()), TREPTE_PASAJ)] += 1
    rez["pe_an"] = dict(sorted(pe_an.items()))
    total_g = int(len(gasite))
    rez["amprente_gasite_total"] = total_g
    rez["amprente_gasite_comune"] = int(sum(1 for x in gasite.tolist() if cate_grupuri.get(x, 0) >= PRAG_COMUNA))
    return rez


def doar_numere(o, cale: str = "") -> None:
    """Paza: ieșirea are voie să conțină doar numere, iar textul doar în chei fixe (nume de părți, trepte, ani)."""
    if isinstance(o, dict):
        for k, v in o.items():
            if not isinstance(k, str) or len(k) > 40:
                raise ValueError(f"cheie nepermisă la {cale}")
            doar_numere(v, f"{cale}/{k}")
    elif isinstance(o, bool) or not isinstance(o, (int, float)):
        if not (cale.endswith("/versiune") and isinstance(o, str)):
            raise ValueError(f"valoare care nu e număr la {cale}")


def verifica_cu_scurgeri(rez: dict, scurgeri_json: dict) -> int:
    """Câte grupuri atinse numără `scurgeri.py` (pe_grup cu intrebare_gasite) — trebuie să fie la fel ca aici."""
    return sum(1 for v in scurgeri_json.get("pe_grup", {}).values() if v.get("intrebare_gasite", 0) > 0)


def main(argv: list[str] | None = None) -> int:
    iesire_utf8()
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True, help="dosarul cu itemi_r4.jsonl")
    p.add_argument("--scurgeri", type=Path, required=True, help="scurgeri_r4.json scris de scurgeri.py")
    p.add_argument("--iesire", type=Path, required=True)
    a = p.parse_args(argv)
    itemi = citeste_jsonl(a.dest / "itemi_r4.jsonl")
    sj = json.loads(a.scurgeri.read_text(encoding="utf-8"))
    rez = diagnostic(itemi, np.asarray(sj.get("amprente_gasite", []), dtype=np.uint64))
    atinse = sum(s["atinse"] for s in rez["pe_parte"].values())
    din_scurgeri = verifica_cu_scurgeri(rez, sj)
    rez["atinse_la_fel_ca_scurgeri"] = int(atinse == din_scurgeri)
    doar_numere(rez)
    a.iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for parte, s in sorted(rez["pe_parte"].items()):
        print(f"{parte}: {s['grupuri']} grupuri, atinse {s['atinse']}, "
              f"doar prin formule comune {s['atinse_doar_prin_formule_comune']}")
    print(f"atinse aici {atinse}, în scurgeri_r4.json {din_scurgeri}: "
          f"{'la fel' if atinse == din_scurgeri else 'DIFERIT — stop, nu se folosește'}")
    return 0 if atinse == din_scurgeri else 1


if __name__ == "__main__":
    sys.exit(main())
