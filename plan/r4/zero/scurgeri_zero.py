"""Scurgeri R4 pentru linia NOUĂ a lui Kronos („Kronos de la zero”, pe textul lui Adrian) — regula din
`PREINREGISTRARE_ZERO.md`, scrisă 27 dec 2026 ÎNAINTE de orice cifră a liniei noi.

Nu înlocuiește `../program/scurgeri.py`: acela rămâne regula liniei de azi (modelul 513, R4 „doar scris”) și setul celor 7
programe (`../EXAMEN/SHA256SUMS_PROGRAME`) nu e atins. Aici se folosesc aceleași funcții (importate, nu copiate):
aceleași bucăți de 50 de caractere, aceeași normalizare, aceeași căutare în date. Se schimbă doar trei lucruri:

1. **Data** se ia doar de la sursele culese de pe web (`"fel": "web"` în `--surse`). Textele scrise direct pentru Kronos
   (`direct`: Adrian, testeri), cărțile (`carte`) și codul (`cod`) trec doar prin verificarea pe text.
   **zero-1.1 (30 dec 2026, propunere scrisă înaintea oricărei cifre a liniei noi, `PREINREGISTRARE_ZERO.md` §1b):**
   felul nou `wiki` = o copie datată a unui proiect Wikimedia (Wikipedia, Wikisource, Wikivoyage, Wikicitat), pagini
   scrise și îndreptate de oameni. Cere „data” (data copiei), care se scrie în ieșire, dar **nu mută data de tăiere**:
   trece doar prin verificarea pe text, la fel de strictă. Fără el, o copie din 1 dec 2026 trecută `web` ar scoate prin
   dată tot R4 2026.
2. **Formulele comune:** o amprentă care apare în întrebarea (enunț + variante, sau textul notat la Bac) a **≥ 3 grupuri
   diferite** ale examenului e „formulă comună” (rânduri de instrucțiuni). Lista lor se face **din examen singur**,
   înainte de orice căutare. O formulă comună găsită în date **nu** scoate itemul.
3. **Anul întreg** iese doar dacă **≥ 2** itemi ai lui au fost găsiți prin **bucăți proprii** (nu prin formule comune).
Restul e ca înainte: o bucată proprie găsită → itemul iese; pasajul găsit ≥ 50 % → itemul iese; după scoatere,
bucățile proprii rămase în ce se notează = 0 (`noteaza.py` refuză altfel).

    python scurgeri_zero.py --dest D:/kronos/examene_r4 --surse surse_zero.json --iesire scurgeri_zero.json

`surse_zero.json`: `{"surse": [{"cale": "…", "fel": "web" | "wiki" | "direct" | "carte" | "cod", "data": "AAAA-LL-ZZ"}, …]}`
(„data” e obligatorie la `web` = data celei mai noi copii culese, și la `wiki` = data copiei, doar scrisă). Ieșirea are aceleași chei ca `scurgeri_r4.json`
(`excluse`, `potriviri_ramase_in_ce_se_noteaza`), deci intră în `noteaza.py --excluse` fără nicio schimbare.
Cere numpy (îl are Kronos); la .parquet și pyarrow. Doar citește.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np

_PROGRAM = Path(__file__).resolve().parent.parent / "program"
sys.path.insert(0, str(_PROGRAM))
from comun import citeste_jsonl, iesire_utf8  # noqa: E402
from scurgeri import (LUNGIME, PRAG_AN, PRAG_PASAJ, amprente, data_publicarii, gaseste,  # noqa: E402
                      normal, texte_examen)

VERSIUNE = "zero-1.1"
PRAG_COMUNA = 3                      # amprentă în întrebarea a ≥ 3 grupuri = formulă comună (fixat 27 dec, înainte)
FELURI = ("web", "wiki", "direct", "carte", "cod")   # `wiki`: zero-1.1, 30 dec 2026


class SurseGresite(ValueError):
    pass


def citeste_surse(o: dict) -> tuple[list[Path], date | None, list[dict]]:
    """(căile, data celei mai noi surse web sau None, rândurile pentru ieșire). Refuză orice nelămurit."""
    surse = o.get("surse")
    if not isinstance(surse, list) or not surse:
        raise SurseGresite("lista „surse” lipsește sau e goală")
    cai, date_web, randuri = [], [], []
    for k, s in enumerate(surse):
        fel = s.get("fel")
        if fel not in FELURI:
            raise SurseGresite(f"sursa {k}: „fel” trebuie să fie unul din {FELURI}, nu {fel!r}")
        if not s.get("cale"):
            raise SurseGresite(f"sursa {k}: „cale” lipsește")
        d = None
        if fel == "web":
            if not s.get("data"):
                raise SurseGresite(f"sursa {k} e de pe web și nu are „data” (data celei mai noi copii culese)")
            d = date.fromisoformat(s["data"])
            date_web.append(d)
        elif fel == "wiki":                                         # zero-1.1: data scrisă, nu mută tăietura
            if not s.get("data"):
                raise SurseGresite(f"sursa {k} e o copie Wikimedia și nu are „data” (data copiei)")
            d = date.fromisoformat(s["data"])
        cai.append(Path(s["cale"]))
        randuri.append({"cale": s["cale"], "fel": fel, "data": d.isoformat() if d else None})
    return cai, (max(date_web) if date_web else None), randuri


def formule_comune(intrebari: dict[str, str], prag: int = PRAG_COMUNA) -> set[int]:
    """Amprentele care apar în întrebarea a ≥ `prag` grupuri diferite — doar din examen, fără nicio dată."""
    cate: dict[int, int] = defaultdict(int)
    for t in intrebari.values():
        for x in np.unique(amprente(normal(t))).tolist():
            cate[x] += 1
    return {x for x, n in cate.items() if n >= prag}


def judeca_zero(itemi: list[dict], gasite: np.ndarray, data_web: date | None) -> dict:
    intrebari, pasaje, meta = texte_examen(itemi)
    comune = formule_comune(intrebari)
    gasite = np.unique(np.asarray(gasite, dtype=np.uint64))
    gas = set(gasite.tolist())
    rez: dict = {"versiune": VERSIUNE, "data_surse_web": data_web.isoformat() if data_web else None,
                 "prag_formula_comuna_grupuri": PRAG_COMUNA, "amprente_comune_in_examen": len(comune),
                 "pe_grup": {}, "excluse": [], "ani_scosi": [], "motive": defaultdict(int), "pe_parte": {}}
    proprii_gasite: dict[str, int] = {}
    doar_comune: set[str] = set()
    for g, t in intrebari.items():
        a = np.unique(amprente(normal(t))).tolist()
        atinse = [x for x in a if x in gas]
        if not atinse:
            continue
        proprii = [x for x in atinse if x not in comune]
        rez["pe_grup"][g] = {"intrebare_gasite": len(atinse), "proprii_gasite": len(proprii), "din": len(a)}
        if proprii:
            proprii_gasite[g] = len(proprii)
        else:
            doar_comune.add(g)
    acoperire: dict[str, float] = {}
    for g, t in pasaje.items():
        a = np.unique(amprente(normal(t)))
        if len(a):
            acoperire[g] = float(np.isin(a, gasite).mean())
            if acoperire[g] > 0:
                rez["pe_grup"].setdefault(g, {})["pasaj_acoperire"] = round(acoperire[g], 4)
    pe_an: dict[tuple, int] = defaultdict(int)
    for g in proprii_gasite:
        m = meta[g]
        pe_an[(m["examen"].split("-")[1], m["an"])] += 1
    ani_scosi = {k for k, v in pe_an.items() if v >= PRAG_AN}
    rez["ani_scosi"] = sorted(f"{e} {a}" for e, a in ani_scosi)
    for g, m in sorted(meta.items()):
        motiv = None
        if data_web is not None and data_publicarii(int(m["an"]), m["sesiune"]) <= data_web:
            motiv = "publicat înainte de cea mai nouă sursă culeasă de pe web"
        elif (m["examen"].split("-")[1], m["an"]) in ani_scosi:
            motiv = "anul apare în date (≥ 2 itemi găsiți prin bucăți proprii)"
        elif g in proprii_gasite:
            motiv = "bucată proprie a enunțului / variantelor / textului notat găsită în date"
        elif acoperire.get(g, 0) >= PRAG_PASAJ:
            motiv = "textul de citit găsit în date (≥ 50 %)"
        s = rez["pe_parte"].setdefault(m["examen"], {"itemi": 0, "scosi": 0, "raman": 0,
                                                    "atinse_doar_prin_formule_comune": 0})
        s["itemi"] += 1
        if g in doar_comune:
            s["atinse_doar_prin_formule_comune"] += 1
        if motiv:
            rez["excluse"].append(g)
            rez["motive"][motiv] += 1
            s["scosi"] += 1
        else:
            s["raman"] += 1
    excl = set(rez["excluse"])
    rez["potriviri_ramase_in_ce_se_noteaza"] = sum(1 for g in proprii_gasite if g not in excl)
    rez["atinse_doar_prin_formule_comune_ramase"] = sum(1 for g in doar_comune if g not in excl)
    rez["motive"] = dict(rez["motive"])
    rez["regula"] = (f"[linia de la zero] data publicării > cea mai nouă sursă web ({rez['data_surse_web']}); "
                     f"formulă comună = amprentă în întrebarea a ≥ {PRAG_COMUNA} grupuri, nu scoate itemul; un item "
                     f"iese la o bucată proprie de {LUNGIME} de caractere găsită, ori la pasaj găsit ≥ {PRAG_PASAJ:.0%}; "
                     f"un an întreg iese la ≥ {PRAG_AN} itemi găsiți prin bucăți proprii")
    return rez


def main(argv: list[str] | None = None) -> int:
    iesire_utf8()
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True, help="dosarul cu itemi_r4.jsonl")
    p.add_argument("--surse", type=Path, required=True, help="surse_zero.json (cale, fel, data)")
    p.add_argument("--iesire", type=Path, required=True)
    p.add_argument("--caractere", type=int, default=10_000_000)
    a = p.parse_args(argv)
    try:
        cai, data_web, randuri = citeste_surse(json.loads(a.surse.read_text(encoding="utf-8")))
    except (SurseGresite, ValueError) as e:
        print(f"OPRIT: {e}", flush=True)
        return 2
    lipsa = [str(c) for c in cai if not c.exists()]
    if lipsa:
        print(f"OPRIT: lipsesc {len(lipsa)} surse: {lipsa}", flush=True)
        return 2
    itemi = citeste_jsonl(a.dest / "itemi_r4.jsonl")
    intrebari, pasaje, _m = texte_examen(itemi)
    toate = [np.unique(amprente(normal(t))) for t in list(intrebari.values()) + list(pasaje.values())]
    ex = np.unique(np.concatenate([x for x in toate if len(x)] or [np.zeros(0, np.uint64)]))
    gasite = gaseste(ex, cai, a.caractere, lambda t: print(t, flush=True))
    rez = judeca_zero(itemi, gasite, data_web)
    rez["surse"] = randuri
    copii_wiki = [r["data"] for r in randuri if r["fel"] == "wiki"]
    rez["data_copii_wiki"] = max(copii_wiki) if copii_wiki else None   # doar scrisă (zero-1.1)
    rez["amprente_gasite"] = [int(x) for x in gasite]
    a.iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for parte, s in sorted(rez["pe_parte"].items()):
        print(f"{parte}: {s['itemi']} itemi, scoși {s['scosi']}, rămân {s['raman']} "
              f"(atinse doar prin formule comune: {s['atinse_doar_prin_formule_comune']})")
    print(f"ani scoși: {rez['ani_scosi'] or 'niciunul'}; bucăți proprii rămase: "
          f"{rez['potriviri_ramase_in_ce_se_noteaza']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
