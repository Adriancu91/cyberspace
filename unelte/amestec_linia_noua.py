"""S251 (PLAN-5-IANUARIE B2): amestecul LINIEI NOI — ferestrele se trag după numărul de TRECERI al fiecărei surse și după
PROFILUL ei, nu după mărimea surselor. Fișier nou: nu schimbă `pachet_os*.py` și nici pachetele vechi. Scrie aceleași
fișiere ca `pachet_os_v1.py` (`ferestre.bin` KFE1 + `reteta.json` + `SHA256SUMS`, plus `FORMAT.md`), cu aceleași câmpuri
`pasi`, `adunare`, `lot`, `context`, `k`, `grupe`.

Rețeta (JSON):
    {"pasi": 1000, "adunare": 4, "lot": 8, "context": 512, "k": 4, "samanta": 2251,
     "surse": [{"nume": "adrian", "sir": "<dosar de bucăți>", "treceri": 16, "profil": "apasat"},
               {"nume": "wikipedia", "sir": "<dosar de bucăți>", "treceri": 3, "profil": "uniform"}]}
`sir` = un dosar de bucăți cu `index.json` (ca `unelte/date_bucati.py`); o cale relativă e față de rădăcina repo-ului.
Unealta citește DOAR `index.json` (numărul de simboluri, suma), nu bucățile.

Regulile (scrise și în `reteta.json` → `reguli`):
  (a) Totalul ferestrelor = pasi × adunare × lot. O sursă cu `treceri` = t și S simboluri primește
      round(t × S / (context + K)) ferestre (rotunjire „jumătatea în sus”). Fiecare fereastră (context + K simboluri)
      stă ÎNTREAGĂ înăuntrul sursei ei: începutul e `randint(început, sfârșit − (context + K))`.
  (b) Dacă suma ferestrelor cerute ≠ totalul: REFUZ, cu cât lipsește / cât e în plus. Nu se umple și nu se taie pe
      tăcute. `--umple <nume>` pune diferența (în plus sau în minus) DOAR pe sursa numită și o scrie în `reteta.json`.
  (c) `uniform`: ferestrele sursei se împrăștie pe toți pașii (permutare cu `random.Random(samanta)`).
  (d) `apasat`: 25 % din ferestrele sursei în primii 10 % din pași, 25 % uniform pe tot drumul (ca la `uniform`),
      50 % în ultimii 10 % din pași. „Primii / ultimii 10 %” = primii / ultimii floor(pasi / 10) pași (cere pasi ≥ 10).
      Partea „pe tot drumul” cade și ea, la întâmplare, uneori în primii / ultimii 10 %: de aceea în `verifica` procentul
      măsurat în primii 10 % e ≈ 25 % + 25 % × (locurile rămase acolo / toate locurile rămase), nu exact 25 %.
  (e) Același `samanta` → același `ferestre.bin`, la octet (un singur `random.Random(samanta)`, folosit în ordinea:
      locurile din primii 10 %, locurile din ultimii 10 %, locurile rămase, apoi începuturile, fereastră cu fereastră).
  (f) `grupe` = câte una pe sursă, în ordinea din rețetă (grupa i = sursa i).
Pozițiile din `ferestre.bin` sunt în ȘIRUL LIPIT al surselor, în ordinea din rețetă: sursa 0 = [0, S0), sursa 1 =
[S0, S0 + S1) etc. (intervalele sunt în `reteta.json` → `surse[].inceput` / `sfarsit`).

Comenzi:
  planifica --reteta r.json --iesire <dosar> [--umple <nume>]
  verifica  --pachet <dosar> --reteta r.json      (JSON pe ecran; cod 1 dacă pică ceva)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

from unelte import pachet_os as po  # noqa: E402

PROFILURI = ("uniform", "apasat")
PARTE_INCEPUT, PARTE_SFARSIT = 0.25, 0.50  # profilul `apasat`; restul (0,25) pe tot drumul
FAZA = 0.10  # primii / ultimii 10 % din pași
MAX_SURSE = 254  # grupa e uint8, iar 255 = „fără grupă” în KFE1

REGULI = {
    "a": "ferestre pe sursă = round_jumatate_in_sus(treceri × simboluri / (context + K)); fereastra întreagă înăuntrul "
         "sursei: început = randint(început_sursă, sfârșit_sursă − (context + K))",
    "b": "suma cerută ≠ pasi × adunare × lot → refuz; --umple <nume> pune diferența doar pe sursa numită",
    "c": "uniform: împrăștiate pe toți pașii (permutare cu random.Random(samanta))",
    "d": "apasat: 25 % în primii floor(pasi/10) pași, 25 % pe tot drumul (ca uniform), 50 % în ultimii floor(pasi/10) "
         "pași; 25 % și 50 % = round_jumatate_in_sus(n × 0,25), round_jumatate_in_sus(n × 0,5), restul pe drum",
    "e": "un singur random.Random(samanta), în ordinea: shuffle locuri primii 10 %, shuffle locuri ultimii 10 %, "
         "shuffle locuri rămase, apoi randint pentru fiecare fereastră în ordinea indicelui",
    "f": "grupe = câte una pe sursă, în ordinea din rețetă",
    "pozitii": "în șirul lipit al surselor, în ordinea din rețetă",
}

FORMAT_MD = po.FORMAT_MD + (
    "\n**Linia nouă (S251, `unelte/amestec_linia_noua.py`):** începuturile sunt în ȘIRUL LIPIT al surselor din\n"
    "`reteta.json` → `surse` (în ordinea de acolo; `inceput` / `sfarsit` în simboluri), NU în șirul W2. Grupa i = sursa i.\n"
    "Fiecare fereastră are context + K simboluri înăuntrul sursei ei.\n")


class RetetaGresita(SystemExit):
    """Refuzul uneltei (mesaj clar, cod ≠ 0)."""


def _jumatate_sus(x: float) -> int:
    return int(math.floor(x + 0.5))


def _sha(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def _cale(text: str) -> Path:
    p = Path(text)
    return p if p.is_absolute() else RADACINA / p


# --- rețeta -----------------------------------------------------------------------------------------------------------

def citeste_reteta(cale: Path) -> dict[str, Any]:
    r = json.loads(Path(cale).read_text(encoding="utf-8"))
    for camp in ("pasi", "adunare", "lot", "context", "k", "samanta", "surse"):
        if camp not in r:
            raise RetetaGresita(f"rețeta n-are câmpul „{camp}”")
    for camp in ("pasi", "adunare", "lot", "context", "k"):
        if not isinstance(r[camp], int) or r[camp] <= 0:
            raise RetetaGresita(f"„{camp}” trebuie să fie un număr întreg pozitiv")
    if r["pasi"] < 10:
        raise RetetaGresita("„pasi” trebuie să fie cel puțin 10 (fazele de 10 % trebuie să aibă măcar un pas)")
    surse = r["surse"]
    if not surse:
        raise RetetaGresita("rețeta n-are nicio sursă")
    if len(surse) > MAX_SURSE:
        raise RetetaGresita(f"cel mult {MAX_SURSE} surse (grupa e un octet)")
    nume = [s.get("nume") for s in surse]
    if len(set(nume)) != len(nume) or not all(isinstance(n, str) and n for n in nume):
        raise RetetaGresita("fiecare sursă are nevoie de un „nume” nevid, unic")
    for s in surse:
        if s.get("profil") not in PROFILURI:
            raise RetetaGresita(f"sursa {s['nume']}: profilul trebuie să fie unul din {PROFILURI}")
        if not isinstance(s.get("treceri"), (int, float)) or s["treceri"] < 0:
            raise RetetaGresita(f"sursa {s['nume']}: „treceri” trebuie să fie un număr ≥ 0")
        if not s.get("sir"):
            raise RetetaGresita(f"sursa {s['nume']}: lipsește „sir” (dosarul de bucăți)")
    return r


def surse_din_index(reteta: dict[str, Any]) -> list[dict[str, Any]]:
    """Pentru fiecare sursă: numărul de simboluri și sumele din `index.json`, plus intervalul în șirul lipit."""
    lung = reteta["context"] + reteta["k"]
    rez, pozitie = [], 0
    for s in reteta["surse"]:
        idx_cale = _cale(s["sir"]) / "index.json"
        if not idx_cale.is_file():
            raise RetetaGresita(f"sursa {s['nume']}: nu există {idx_cale}")
        index = json.loads(idx_cale.read_text(encoding="utf-8"))
        if index.get("partial"):
            raise RetetaGresita(f"sursa {s['nume']}: dosarul de bucăți e parțial")
        n = int(index["simboluri_total"])
        if n < lung:
            raise RetetaGresita(f"sursa {s['nume']}: are {n} simboluri, mai puțin decât o fereastră ({lung})")
        rez.append({"nume": s["nume"], "sir": Path(s["sir"]).as_posix(), "treceri": s["treceri"], "profil": s["profil"],
                    "simboluri": n, "inceput": pozitie, "sfarsit": pozitie + n,
                    "sha256_tot": index.get("sha256_tot"), "index_sha256": _sha(idx_cale)})
        pozitie += n
    return rez


def tinte(reteta: dict[str, Any], surse: list[dict[str, Any]], umple: str | None) -> tuple[list[int], dict[str, Any]]:
    """Ferestrele pe sursă după regula (a), cu refuzul (b) sau umplerea pe o singură sursă."""
    lung = reteta["context"] + reteta["k"]
    total = reteta["pasi"] * reteta["adunare"] * reteta["lot"]
    cerute = [_jumatate_sus(s["treceri"] * s["simboluri"] / lung) for s in surse]
    diferenta = total - sum(cerute)
    umplere = {"sursa": None, "diferenta": 0}
    if diferenta and umple is None:
        cum = f"lipsesc {diferenta}" if diferenta > 0 else f"sunt {-diferenta} în plus"
        detaliu = ", ".join(f"{s['nume']} {c}" for s, c in zip(surse, cerute))
        raise RetetaGresita(f"suma ferestrelor cerute = {sum(cerute)} ≠ totalul pasi × adunare × lot = {total}: "
                            f"{cum} ({detaliu}). Schimbă trecerile / pașii sau dă --umple <nume>.")
    finale = list(cerute)
    if umple is not None:
        nume = [s["nume"] for s in surse]
        if umple not in nume:
            raise RetetaGresita(f"--umple {umple}: nu e o sursă din rețetă ({', '.join(nume)})")
        i = nume.index(umple)
        finale[i] += diferenta
        if finale[i] < 0:
            raise RetetaGresita(f"--umple {umple}: ar rămâne {finale[i]} ferestre (diferența {diferenta} e prea mare)")
        umplere = {"sursa": umple, "diferenta": diferenta}
    return finale, {"cerute": cerute, "umplere": umplere}


def parti_apasat(n: int) -> tuple[int, int, int]:
    """(primii 10 %, pe tot drumul, ultimii 10 %) pentru n ferestre ale unei surse `apasat`."""
    inceput = _jumatate_sus(n * PARTE_INCEPUT)
    sfarsit = _jumatate_sus(n * PARTE_SFARSIT)
    return inceput, n - inceput - sfarsit, sfarsit


def pasi_faza(pasi: int) -> int:
    return int(pasi * FAZA)


# --- planul -----------------------------------------------------------------------------------------------------------

def planifica_ferestre(reteta: dict[str, Any], surse: list[dict[str, Any]], numar: list[int]) -> dict[str, Any]:
    pasi, pe_pas = reteta["pasi"], reteta["adunare"] * reteta["lot"]
    total = pasi * pe_pas
    lung = reteta["context"] + reteta["k"]
    p10 = pasi_faza(pasi)
    rng = random.Random(reteta["samanta"])

    fixe_inceput: list[int] = []
    fixe_sfarsit: list[int] = []
    libere: list[int] = []
    parti = {}
    for i, (s, n) in enumerate(zip(surse, numar)):
        if s["profil"] == "apasat":
            a, b, c = parti_apasat(n)
            fixe_inceput += [i] * a
            libere += [i] * b
            fixe_sfarsit += [i] * c
            parti[s["nume"]] = {"primii_10": a, "pe_drum": b, "ultimii_10": c}
        else:
            libere += [i] * n
    loc_inceput = p10 * pe_pas
    if len(fixe_inceput) > loc_inceput or len(fixe_sfarsit) > loc_inceput:
        raise RetetaGresita(
            f"profilul apasat nu încape: primii 10 % din pași au {loc_inceput} locuri (cerute {len(fixe_inceput)}), "
            f"ultimii 10 % au {loc_inceput} (cerute {len(fixe_sfarsit)}). Mai puține treceri sau mai mulți pași.")

    sursa = np.full(total, -1, dtype=np.int64)
    locuri_a = list(range(0, loc_inceput))
    locuri_c = list(range(total - loc_inceput, total))
    rng.shuffle(locuri_a)
    rng.shuffle(locuri_c)
    sursa[locuri_a[:len(fixe_inceput)]] = fixe_inceput
    sursa[locuri_c[:len(fixe_sfarsit)]] = fixe_sfarsit
    ramase = [int(x) for x in np.flatnonzero(sursa < 0)]
    if len(ramase) != len(libere):
        raise RetetaGresita(f"intern: {len(ramase)} locuri rămase pentru {len(libere)} ferestre")
    rng.shuffle(ramase)
    sursa[ramase] = libere

    inceputuri = np.empty(total, dtype=np.int64)
    margini = [(s["inceput"], s["sfarsit"] - lung) for s in surse]
    for j in range(total):
        lo, hi = margini[int(sursa[j])]
        inceputuri[j] = rng.randint(lo, hi)
    return {"inceputuri": inceputuri, "grupa": sursa.astype(np.uint8), "parti_apasat": parti,
            "pasi_faza": p10, "locuri_faza": loc_inceput}


def planifica(reteta_cale: Path, iesire: Path, umple: str | None = None) -> dict[str, Any]:
    if iesire.exists():
        raise RetetaGresita(f"{iesire} există deja: nu scriu peste el")
    reteta = citeste_reteta(reteta_cale)
    surse = surse_din_index(reteta)
    numar, despre = tinte(reteta, surse, umple)
    plan = planifica_ferestre(reteta, surse, numar)
    nume_grupe = [s["nume"] for s in surse]

    iesire.mkdir(parents=True)
    po.scrie_ferestre(iesire / "ferestre.bin", plan["inceputuri"], plan["grupa"], reteta["pasi"], reteta["adunare"],
                      reteta["lot"], reteta["context"], reteta["k"], nume_grupe)
    (iesire / "FORMAT.md").write_text(FORMAT_MD, encoding="utf-8")
    for s, n, c in zip(surse, numar, despre["cerute"]):
        s["ferestre_cerute"] = c
        s["ferestre"] = n
    total = len(plan["inceputuri"])
    out = {
        "ce_este": "S251: amestecul liniei noi (treceri + profil pe sursă), unelte/amestec_linia_noua.py",
        "reteta_intrare": {"cale": Path(reteta_cale).as_posix(), "sha256": _sha(reteta_cale)},
        "pasi": reteta["pasi"], "adunare": reteta["adunare"], "lot": reteta["lot"],
        "context": reteta["context"], "k": reteta["k"], "samanta": reteta["samanta"], "grupe": nume_grupe,
        "surse": surse, "umplere": despre["umplere"], "reguli": REGULI,
        "faze": {"pasi_primii_10": plan["pasi_faza"], "pasi_ultimii_10": plan["pasi_faza"],
                 "locuri_pe_faza": plan["locuri_faza"], "parti_apasat": plan["parti_apasat"]},
        "ferestre": {"total": total, "pe_grupe": {g: int((plan["grupa"] == i).sum()) for i, g in enumerate(nume_grupe)}},
    }
    fisiere = sorted(p.name for p in iesire.iterdir() if p.is_file())
    out["sha256"] = {f: _sha(iesire / f) for f in fisiere}
    (iesire / "reteta.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    toate = sorted(p.name for p in iesire.iterdir() if p.is_file())
    (iesire / "SHA256SUMS").write_text("".join(f"{_sha(iesire / f)}  {f}\n" for f in toate), encoding="utf-8")
    return {"iesire": iesire.as_posix(), "ferestre": total, "pe_grupe": out["ferestre"]["pe_grupe"],
            "umplere": despre["umplere"], "parti_apasat": plan["parti_apasat"],
            "sha256_ferestre": out["sha256"]["ferestre.bin"]}


# --- verificarea ------------------------------------------------------------------------------------------------------

def verifica(pachet: Path, reteta_cale: Path) -> dict[str, Any]:
    probleme: list[str] = []
    sume: dict[str, bool] = {}
    for rand in (pachet / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        s, f = rand.split("  ", 1)
        sume[f] = (pachet / f).is_file() and s == _sha(pachet / f)
        if not sume[f]:
            probleme.append(f"suma {f}")
    scrisa = json.loads((pachet / "reteta.json").read_text(encoding="utf-8"))
    reteta = citeste_reteta(reteta_cale)
    surse = surse_din_index(reteta)
    umple = scrisa.get("umplere", {}).get("sursa")
    numar, _ = tinte(reteta, surse, umple)
    nume = [s["nume"] for s in surse]

    f = po.citeste_ferestre(pachet / "ferestre.bin")
    antet = {k: f[k] == reteta[k] for k in ("pasi", "adunare", "lot", "context", "k")}
    antet["grupe"] = f["grupe"] == nume
    for k, ok in antet.items():
        if not ok:
            probleme.append(f"antetul: {k} diferă de rețetă")
    lung = f["context"] + f["k"]
    poz, gr = f["inceputuri"], f["grupa"]
    pe_pas = f["adunare"] * f["lot"]
    pas = np.arange(len(poz)) // pe_pas
    p10 = pasi_faza(f["pasi"])

    grupa_buna = gr < len(surse)
    if not grupa_buna.all():
        probleme.append(f"{int((~grupa_buna).sum())} ferestre au o grupă care nu e sursă")
    lo = np.array([s["inceput"] for s in surse] + [0], dtype=np.int64)[np.minimum(gr, len(surse))]
    hi = np.array([s["sfarsit"] for s in surse] + [0], dtype=np.int64)[np.minimum(gr, len(surse))]
    peste = ~((poz >= lo) & (poz + lung <= hi)) & grupa_buna
    if int(peste.sum()):
        probleme.append(f"{int(peste.sum())} ferestre trec granița sursei lor")

    pe_sursa = {}
    for i, s in enumerate(surse):
        al_ei = gr == i
        n = int(al_ei.sum())
        rand = {"ferestre": n, "tinta": numar[i], "profil": s["profil"]}
        if n != numar[i]:
            probleme.append(f"sursa {s['nume']}: {n} ferestre față de ținta {numar[i]}")
        if s["profil"] == "apasat":
            a = int((al_ei & (pas < p10)).sum())
            c = int((al_ei & (pas >= f["pasi"] - p10)).sum())
            b = n - a - c
            fa, fb, fc = parti_apasat(numar[i])
            rand["procente"] = {"primii_10": round(100.0 * a / max(n, 1), 3), "mijloc": round(100.0 * b / max(n, 1), 3),
                                "ultimii_10": round(100.0 * c / max(n, 1), 3)}
            rand["ferestre_pe_faza"] = {"primii_10": a, "mijloc": b, "ultimii_10": c}
            rand["fixate_de_regula"] = {"primii_10": fa, "pe_drum": fb, "ultimii_10": fc}
            if a < fa or c < fc:
                probleme.append(f"sursa {s['nume']}: în primii 10 % {a} (cel puțin {fa}), în ultimii 10 % {c} "
                                f"(cel puțin {fc})")
        pe_sursa[s["nume"]] = rand

    identic = None
    if not probleme:
        plan = planifica_ferestre(reteta, surse, numar)
        identic = bool(np.array_equal(plan["inceputuri"], poz) and np.array_equal(plan["grupa"], gr))
        if not identic:
            probleme.append("ferestre.bin ≠ planul refăcut din rețetă și sămânță")
    return {"sume": sume, "ferestre": int(len(poz)), "antet": antet, "pe_sursa": pe_sursa,
            "peste_o_granita": int(peste.sum()), "pasi_faza": p10, "umplere": scrisa.get("umplere"),
            "identic_cu_planul": identic, "probleme": probleme, "ok": not probleme}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("planifica")
    s.add_argument("--reteta", required=True, type=Path)
    s.add_argument("--iesire", required=True, type=Path)
    s.add_argument("--umple", default=None)
    s = sub.add_parser("verifica")
    s.add_argument("--pachet", required=True, type=Path)
    s.add_argument("--reteta", required=True, type=Path)
    a = p.parse_args(argv)
    if a.cmd == "planifica":
        rez = planifica(a.reteta, a.iesire, a.umple)
        print(json.dumps(rez, ensure_ascii=False, indent=1))
        return 0
    rez = verifica(a.pachet, a.reteta)
    print(json.dumps(rez, ensure_ascii=False, indent=1))
    return 0 if rez["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
