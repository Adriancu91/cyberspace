"""Scurgeri R4 ↔ datele de antrenare ale lui Kronos: ce itemi și ce ani se scot din examen (regula din
`PREINREGISTRARE.md`, scrisă înainte de orice cifră). Pe workstation, unde sunt datele (subiectele aduse acolo cu
`aduce.py --compara`, aceleași sume ca pe TUF).

    python scurgeri.py --dest D:/kronos/examene_r4 --antrenare date/ws/amestec/antrenare.txt [alte .txt / .parquet]
                       [--data-surse 2024-04-30] --iesire scurgeri_r4.json

Două trepte, ca la `examene/CLAUDE.md` §2 („anii care apar în datele de antrenare se scot din examen”):
1. **Data.** Un document intră doar dacă a fost publicat **după** cea mai nouă sursă din antrenare (`--data-surse`;
   azi aprilie 2024 — FineWeb-2, ultima copie Common Crawl). Data publicării, socotită prudent: examenul din anul A →
   1 iunie A; simularea din anul A → 1 martie A; modelele pentru anul A → 1 octombrie A−1.
2. **Textul.** Bucăți de 50 de caractere la rând (text normalizat: litere mici, ș/ț cu virgulă, spațiile adunate),
   amprente de 64 de biți, ca `unelte/scurgeri_examen.py` al lui Kronos:
   - un item de alegere se scoate dacă **o singură** bucată din enunț + variante e găsită;
   - un item de alegere se scoate dacă textul dat spre citire (pasajul) e găsit în proporție de ≥ 50 %;
   - un document de biți (Bac) se scoate dacă o singură bucată din ce se notează e găsită;
   - **un an întreg** (examen + an) se scoate dacă cel puțin **2** itemi ai lui au enunțuri sau variante găsite.
   După scoatere, potrivirile rămase în ce se notează = 0 (programul o verifică și o scrie).
Cere numpy (îl are Kronos); la .parquet și pyarrow. Doar citește.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Iterator

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import SEDILA, citeste_jsonl, iesire_utf8  # noqa: E402

LUNGIME = 50
BAZA = np.uint64(1_000_003)
DATA_SURSE = "2024-04-30"
PRAG_PASAJ = 0.5
PRAG_AN = 2
_SPATII = re.compile(r"\s+")


def normal(text: str) -> str:
    return _SPATII.sub(" ", text.translate(SEDILA).lower())


def amprente(text: str, lungime: int = LUNGIME) -> np.ndarray:
    x = np.frombuffer(text.encode("utf-32-le"), dtype=np.uint32).astype(np.uint64) + np.uint64(1)
    n = len(x) - lungime + 1
    if n <= 0:
        return np.zeros(0, dtype=np.uint64)
    h = np.zeros(n, dtype=np.uint64)
    with np.errstate(over="ignore"):
        for k in range(lungime):
            h = h * BAZA + x[k: k + n]
    return h


def data_publicarii(an: int, sesiune: str) -> date:
    if sesiune == "model":
        return date(an - 1, 10, 1)
    if sesiune == "simulare":
        return date(an, 3, 1)
    return date(an, 6, 1)


def texte_examen(itemi: list[dict]) -> tuple[dict[str, str], dict[str, str], dict[str, dict]]:
    """(grup → enunț + variante sau textul notat, grup → pasaj, grup → {examen, an, sesiune})."""
    intrebari: dict[str, str] = {}
    pasaje: dict[str, str] = {}
    meta: dict[str, dict] = {}
    for r in itemi:
        g = r["grup"]
        meta[g] = {"examen": r["examen"], "an": r["an"], "sesiune": r["sesiune"]}
        if r["conditie"] == "biti":
            intrebari[g] = r["raspuns"]
            continue
        p = r["prompt"]
        if p.startswith("Text: "):
            pas, _, rest = p[len("Text: "):].partition("\nÎntrebare: ")
            pasaje[g] = pas
        else:
            rest = p[len("Întrebare: "):] if p.startswith("Întrebare: ") else p
        intrebari[g] = intrebari.get(g, rest.replace("\nRăspuns:", "")) + "\n" + r["raspuns"]
    return intrebari, pasaje, meta


def bucati_txt(cale: Path, caractere: int) -> Iterator[str]:
    rest = ""
    with cale.open(encoding="utf-8", errors="replace") as f:
        while True:
            nou = f.read(caractere)
            if not nou:
                if rest:
                    yield rest
                return
            bucata = rest + nou
            yield bucata
            rest = bucata[-(LUNGIME - 1):]


def bucati_parquet(cale: Path, caractere: int) -> Iterator[str]:
    import pyarrow.parquet as pq
    f = pq.ParquetFile(cale, memory_map=True)
    strans, marime = [], 0
    for g in range(f.num_row_groups):
        for t in f.read_row_group(g, columns=["text"], use_threads=False).column(0).to_pylist():
            strans.append(t)
            marime += len(t)
        if marime >= caractere:
            yield "\n".join(strans)
            strans, marime = [], 0
    if strans:
        yield "\n".join(strans)


def bucati_jsonl(cale: Path, caractere: int) -> Iterator[str]:
    """Rânduri JSONL (conversația): toate valorile text, lipite."""
    strans, marime = [], 0
    with cale.open(encoding="utf-8", errors="replace") as f:
        for r in f:
            try:
                o = json.loads(r)
            except json.JSONDecodeError:
                continue
            for v in (o.values() if isinstance(o, dict) else []):
                if isinstance(v, str):
                    strans.append(v)
                    marime += len(v)
            if marime >= caractere:
                yield "\n".join(strans)
                strans, marime = [], 0
    if strans:
        yield "\n".join(strans)


def gaseste(examen_amprente: np.ndarray, antrenare: list[Path], caractere: int, spune) -> np.ndarray:
    gasite = np.zeros(0, dtype=np.uint64)
    inceput, citite = time.monotonic(), 0
    for cale in antrenare:
        suf = cale.suffix.lower()
        sursa = (bucati_parquet(cale, caractere) if suf == ".parquet" else
                 bucati_jsonl(cale, caractere) if suf == ".jsonl" else bucati_txt(cale, caractere))
        for bucata in sursa:
            h = amprente(normal(bucata))
            gasite = np.union1d(gasite, h[np.isin(h, examen_amprente)])
            citite += len(bucata)
        spune(f"  {cale.name}: {citite / 1e9:.2f} miliarde de caractere, {time.monotonic() - inceput:.0f} s")
    return gasite


def judeca(itemi: list[dict], gasite: np.ndarray, data_surse: date) -> dict:
    intrebari, pasaje, meta = texte_examen(itemi)
    rez: dict = {"data_surse": data_surse.isoformat(), "pe_grup": {}, "excluse": [], "ani_scosi": [],
                 "motive": defaultdict(int), "pe_parte": {}}
    atins_intrebare: dict[str, int] = {}
    for g, t in intrebari.items():
        a = np.unique(amprente(normal(t)))
        n = int(np.isin(a, gasite).sum()) if len(a) else 0
        if n:
            atins_intrebare[g] = n
            rez["pe_grup"][g] = {"intrebare_gasite": n, "din": int(len(a))}
    acoperire: dict[str, float] = {}
    for g, t in pasaje.items():
        a = np.unique(amprente(normal(t)))
        if len(a):
            acoperire[g] = float(np.isin(a, gasite).mean())
            if acoperire[g] > 0:
                rez["pe_grup"].setdefault(g, {})["pasaj_acoperire"] = round(acoperire[g], 4)
    pe_an: dict[tuple, int] = defaultdict(int)
    for g in atins_intrebare:
        m = meta[g]
        pe_an[(m["examen"].split("-")[1], m["an"])] += 1
    ani_scosi = {k for k, v in pe_an.items() if v >= PRAG_AN}
    rez["ani_scosi"] = sorted(f"{e} {a}" for e, a in ani_scosi)
    for g, m in sorted(meta.items()):
        motiv = None
        if data_publicarii(int(m["an"]), m["sesiune"]) <= data_surse:
            motiv = "publicat înainte de cea mai nouă sursă de antrenare"
        elif (m["examen"].split("-")[1], m["an"]) in ani_scosi:
            motiv = "anul apare în datele de antrenare (≥ 2 itemi găsiți)"
        elif g in atins_intrebare:
            motiv = "enunț / variante / text notat găsit în antrenare"
        elif acoperire.get(g, 0) >= PRAG_PASAJ:
            motiv = "textul de citit găsit în antrenare (≥ 50 %)"
        s = rez["pe_parte"].setdefault(m["examen"], {"itemi": 0, "scosi": 0, "raman": 0})
        s["itemi"] += 1
        if motiv:
            rez["excluse"].append(g)
            rez["motive"][motiv] += 1
            s["scosi"] += 1
        else:
            s["raman"] += 1
    ramase = sum(1 for g in atins_intrebare if g not in set(rez["excluse"]))
    rez["potriviri_ramase_in_ce_se_noteaza"] = ramase
    rez["motive"] = dict(rez["motive"])
    rez["regula"] = (f"data publicării > {data_surse.isoformat()}; un item se scoate la o bucată de {LUNGIME} de "
                     f"caractere găsită în enunț + variante (sau în textul notat la Bac), ori la pasaj găsit ≥ "
                     f"{PRAG_PASAJ:.0%}; un an întreg se scoate la ≥ {PRAG_AN} itemi găsiți")
    return rez


def main(argv: list[str] | None = None) -> int:
    iesire_utf8()                                    # 1.11: UTF-8 și pe Windows
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--dest", type=Path, required=True)
    p.add_argument("--antrenare", type=Path, nargs="+", required=True)
    p.add_argument("--data-surse", default=DATA_SURSE, help="data celei mai noi surse din antrenare (AAAA-LL-ZZ)")
    p.add_argument("--iesire", type=Path, required=True)
    p.add_argument("--caractere", type=int, default=10_000_000)
    a = p.parse_args(argv)
    itemi = citeste_jsonl(a.dest / "itemi_r4.jsonl")
    intrebari, pasaje, _m = texte_examen(itemi)
    toate = [np.unique(amprente(normal(t))) for t in list(intrebari.values()) + list(pasaje.values())]
    ex = np.unique(np.concatenate([x for x in toate if len(x)] or [np.zeros(0, np.uint64)]))
    gasite = gaseste(ex, a.antrenare, a.caractere, lambda t: print(t, flush=True))
    rez = judeca(itemi, gasite, date.fromisoformat(a.data_surse))
    rez["antrenare"] = [str(c) for c in a.antrenare]
    rez["amprente_gasite"] = [int(x) for x in gasite]
    a.iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for parte, s in sorted(rez["pe_parte"].items()):
        print(f"{parte}: {s['itemi']} itemi, scoși {s['scosi']}, rămân {s['raman']}")
    print(f"ani scoși: {rez['ani_scosi'] or 'niciunul'}; potriviri rămase: {rez['potriviri_ramase_in_ce_se_noteaza']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
