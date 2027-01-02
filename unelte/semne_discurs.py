"""S274 — semnele de discurs de parlament: câte apar în rafturile nopții 2 și în răspunsurile modelului. DOAR INFORMATIV.

Un „semn” e una din frazele din `SEMNE` (listă fixă, scrisă în raport înainte de numărătoare). Căutarea:
- fără diacritice (ă â → a, î → i, ș ş → s, ț ţ → t) și fără să conteze literele mari / mici, pe ambele părți;
- spațiul dintr-un semn prinde orice spații / rânduri noi;
- semnul începe la început de cuvânt, dar se poate continua („consiliul” prinde și „consiliului”, „raportorul” și
  „raportorului”); „parlamentul european” NU prinde „parlamentului european” (de asta e al doilea semn, adăugat după
  citirea răspunsurilor din chat).

Comenzi (toate doar citesc; scriu doar fișierul dat la `--iesire`):
  rafturi    --pachet P --pasi N [--lungime 513]   tabelul pe rafturi (surse) al pachetului, pentru primii N pași
  raspunsuri --model M --intrebari J               întrebările din J pe model, pe procesor, câte încep cu un semn
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import sys
import time
from pathlib import Path
from typing import Any, Iterable

import numpy as np

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

SEMNE_FIXE = ("domnule președinte", "doamnă președintă", "doamnelor și domnilor", "stimați colegi", "dragi colegi",
              "în numele grupului", "parlamentul european", "comisia europeană", "consiliul", "raportorul",
              "raportoarea", "statele membre")
ADAUGATE_DUPA_CITIRE = ("parlamentului european",)  # S274 pasul 1: începutul „… strategie a Parlamentului European”
SEMNE = SEMNE_FIXE + ADAUGATE_DUPA_CITIRE
INCEPUT = 80          # „începe cu un semn” = un semn începe în primele 80 de litere
LUNGIME = 513         # context + 1 (faza pe simboluri a nopții 2)
PESTE = 64            # simboluri citite peste capătul unei bucăți, ca să nu scape un semn tăiat în două

_FARA_DIACRITICE = str.maketrans("ăâîșşțţĂÂÎȘŞȚŢ", "aaisstt" "AAISSTT")


def fara_diacritice(text: str) -> str:
    """Aceeași lungime (literă cu literă), deci pozițiile rămân aceleași."""
    return text.translate(_FARA_DIACRITICE)


def _tipar(semne: Iterable[str] = SEMNE) -> re.Pattern[str]:
    parti = [r"\s+".join(re.escape(cuv) for cuv in fara_diacritice(s).split()) for s in semne]
    return re.compile(r"(?<!\w)(?:" + "|".join(f"({p})" for p in parti) + ")", re.IGNORECASE)


TIPAR = _tipar()


def potriviri(text: str, tipar: re.Pattern[str] = TIPAR) -> list[tuple[int, int]]:
    """(poziția în litere, indicele semnului) pentru fiecare apariție, fără suprapuneri."""
    return [(m.start(), m.lastindex - 1) for m in tipar.finditer(fara_diacritice(text))]


def numara_text(text: str, semne: tuple[str, ...] = SEMNE) -> dict[str, int]:
    rez = {s: 0 for s in semne}
    for _, i in potriviri(text, _tipar(semne) if semne != SEMNE else TIPAR):
        rez[semne[i]] += 1
    return rez


def incepe_cu_semn(text: str, litere: int = INCEPUT) -> bool:
    return any(p < litere for p, _ in potriviri(text))


def are_semn(text: str) -> bool:
    return bool(potriviri(text))


def numara_raspunsuri(texte: list[str]) -> dict[str, int]:
    return {"raspunsuri": len(texte), "incep_cu_semn": sum(incepe_cu_semn(t) for t in texte),
            "au_semn_oriunde": sum(are_semn(t) for t in texte)}


# --- rafturile ------------------------------------------------------------------------------------------------------

class Decodor:
    """Simboluri → text cu numpy, plus câte litere are fiecare simbol (octeții care nu sunt continuare UTF-8)."""

    def __init__(self, octeti: list[bytes]) -> None:
        self.lungimi = np.array([len(b) for b in octeti], dtype=np.int64)
        self.inceputuri = np.concatenate([[0], np.cumsum(self.lungimi)[:-1]])
        self.blob = np.frombuffer(b"".join(octeti), dtype=np.uint8)
        self.litere = np.array([sum(1 for x in b if (x & 0xC0) != 0x80) for b in octeti], dtype=np.int64)
        self.continuare = np.array([bool(b) and (b[0] & 0xC0) == 0x80 for b in octeti])

    def text(self, simboluri: np.ndarray) -> str:
        l = self.lungimi[simboluri]
        capete = np.cumsum(l)
        idx = np.arange(int(capete[-1]) if len(capete) else 0, dtype=np.int64) - np.repeat(capete - l, l) + \
            np.repeat(self.inceputuri[simboluri], l)
        return self.blob[idx].tobytes().decode("utf-8", errors="replace")


def _sir(dosar: Path, bucati: list[dict[str, Any]], a: int, z: int) -> np.ndarray:
    out = []
    for b in bucati:
        ba, bz = int(b["inceput"]), int(b["inceput"]) + int(b["simboluri"])
        if bz <= a or ba >= z:
            continue
        m = np.memmap(dosar / b["fisier"], dtype="<i2", mode="r")
        out.append(np.array(m[max(a, ba) - ba:min(z, bz) - ba], dtype=np.int64))
        del m
    return np.concatenate(out) if out else np.zeros(0, dtype=np.int64)


def semne_in_sursa(dosar: Path, bucati: list[dict[str, Any]], a: int, z: int, dec: Decodor,
                   pas: int = 4_000_000) -> tuple[np.ndarray, np.ndarray]:
    """Pozițiile (în simboluri, în șirul lipit) și indicele semnului, pentru fiecare apariție din [a, z)."""
    poz: list[np.ndarray] = []
    fel: list[np.ndarray] = []
    start = a
    while start < z:
        capat = min(z, start + pas)
        sim = _sir(dosar, bucati, start, min(z, capat + PESTE))
        # nu tăiem în mijlocul unei litere: capătul bucății trece peste simbolurile-continuare
        n = capat - start
        while n < len(sim) and dec.continuare[sim[n]]:
            n += 1
        capat = start + n
        text = dec.text(sim)
        gasite = potriviri(text)
        if gasite:
            cum = np.cumsum(dec.litere[sim])  # câte litere s-au scris până la simbolul i inclusiv
            litere = np.array([p for p, _ in gasite], dtype=np.int64)
            s = np.searchsorted(cum, litere, side="right")  # simbolul în care începe semnul
            tine = s < n
            poz.append(start + s[tine])
            fel.append(np.array([i for _, i in gasite], dtype=np.int64)[tine])
        start = capat
    if not poz:
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    return np.concatenate(poz), np.concatenate(fel)


def citeste_ferestre(cale: Path) -> tuple[dict[str, Any], np.memmap, np.memmap]:
    with open(cale, "rb") as f:
        cap = f.read(36)
        if cap[:4] != b"KFE1":
            raise ValueError("ferestre.bin: nu e KFE1")
        _, pasi, adunare, lot, context, k, g = struct.unpack("<IQIIIII", cap[4:36])
        nume = []
        for _ in range(g):
            (n,) = struct.unpack("<I", f.read(4))
            nume.append(f.read(n).decode("utf-8"))
        loc = f.tell()
    N = pasi * adunare * lot
    inceput = np.memmap(cale, dtype="<i8", mode="r", offset=loc, shape=(N,))
    grupe = np.memmap(cale, dtype=np.uint8, mode="r", offset=loc + 8 * N, shape=(N,))
    return {"pasi": pasi, "adunare": adunare, "lot": lot, "context": context, "k": k, "grupe": nume}, inceput, grupe


def rafturi(pachet: str | Path, pasi: int, lungime: int = LUNGIME, tokenizer: str | Path | None = None,
            jurnal: Any = print) -> dict[str, Any]:
    from module.tokenizer_bpe import TokenizerBPE

    pachet = Path(pachet)
    index = json.loads((pachet / "index.json").read_text(encoding="utf-8"))
    reteta = json.loads((pachet / "reteta.json").read_text(encoding="utf-8"))
    tok = TokenizerBPE.incarca(tokenizer or RADACINA / reteta["setari_model"]["cale_tokenizer"])
    dec = Decodor(tok._octeti)
    cap, inceput, grupe = citeste_ferestre(pachet / "ferestre.bin")
    if pasi > cap["pasi"]:
        raise ValueError(f"pasi {pasi} > {cap['pasi']} din ferestre.bin")
    vazute = pasi * cap["adunare"] * cap["lot"]
    inc = np.asarray(inceput[:vazute])
    grp = np.asarray(grupe[:vazute])
    randuri = []
    for gi, s in enumerate(reteta["surse"]):
        if cap["grupe"][gi] != s["nume"]:
            raise ValueError(f"grupa {gi}: {cap['grupe'][gi]} ≠ {s['nume']}")
        t0 = time.time()
        a, z = int(s["inceput"]), int(s["sfarsit"])
        poz, fel = semne_in_sursa(pachet, index["bucati"], a, z, dec)
        ordine = np.argsort(poz, kind="stable")
        poz, fel = poz[ordine], fel[ordine]
        fer = inc[grp == gi]
        if len(fer) and (fer.min() < a or fer.max() + lungime > z):
            raise ValueError(f"{s['nume']}: o fereastră iese din sursă")
        cate = np.searchsorted(poz, fer + lungime) - np.searchsorted(poz, fer)
        pe_semn = {SEMNE[i]: int(c) for i, c in enumerate(np.bincount(fel, minlength=len(SEMNE)))}
        r = {"raft": s["nume"], "simboluri": z - a, "ferestre_vazute": int(len(fer)),
             "semne": int(len(poz)), "semne_la_1_mil": round(len(poz) / (z - a) * 1e6, 2) if z > a else 0.0,
             "ferestre_cu_semn": int((cate > 0).sum()), "semne_vazute": int(cate.sum()), "pe_semn": pe_semn,
             "secunde": round(time.time() - t0, 1)}
        jurnal(json.dumps({k: v for k, v in r.items() if k != "pe_semn"}, ensure_ascii=False))
        randuri.append(r)
    total_fer = sum(r["ferestre_vazute"] for r in randuri)
    for r in randuri:
        r["procent_ferestre"] = round(100 * r["ferestre_vazute"] / total_fer, 3) if total_fer else 0.0
        r["procent_ferestre_cu_semn"] = round(100 * r["ferestre_cu_semn"] / r["ferestre_vazute"], 3) \
            if r["ferestre_vazute"] else 0.0
    sim = sum(r["simboluri"] for r in randuri)
    semne = sum(r["semne"] for r in randuri)
    suma = {"simboluri": sim, "ferestre_vazute": total_fer, "semne": semne,
            "semne_la_1_mil": round(semne / sim * 1e6, 2), "ferestre_cu_semn": sum(r["ferestre_cu_semn"] for r in randuri),
            "semne_vazute": sum(r["semne_vazute"] for r in randuri),
            "pe_semn": {s: sum(r["pe_semn"][s] for r in randuri) for s in SEMNE}}
    return {"pachet": pachet.as_posix(), "pasi": pasi, "ferestre_in_pachet": len(inceput), "lungime": lungime,
            "semne": list(SEMNE), "rafturi": randuri, "suma": suma}


# --- răspunsurile modelului -----------------------------------------------------------------------------------------

def raspunsuri_model(model: str | Path, intrebari: list[str], lungime: int = 900) -> list[dict[str, Any]]:
    from unelte.chat_statie import forma_intrebarii, incarca_model, taie_raspuns

    m = incarca_model(model, "cpu")
    rez = []
    for q in intrebari:
        t0 = time.time()
        r = taie_raspuns(str(m.genereaza(forma_intrebarii(q), lungime)))
        rez.append({"intrebare": q, "raspuns": r, "incepe_cu_semn": incepe_cu_semn(r), "are_semn": are_semn(r),
                    "secunde": round(time.time() - t0, 1)})
    return rez


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="comanda", required=True)
    r = sub.add_parser("rafturi")
    r.add_argument("--pachet", required=True)
    r.add_argument("--pasi", type=int, required=True)
    r.add_argument("--lungime", type=int, default=LUNGIME)
    r.add_argument("--iesire", required=True)
    q = sub.add_parser("raspunsuri")
    q.add_argument("--model", required=True)
    q.add_argument("--intrebari", required=True, help="JSON: listă de întrebări")
    q.add_argument("--lungime", type=int, default=900)
    q.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    if a.comanda == "rafturi":
        rez: Any = rafturi(a.pachet, a.pasi, a.lungime)
    else:
        intrebari = json.loads(Path(a.intrebari).read_text(encoding="utf-8"))
        rez = {"model": a.model, "lungime": a.lungime, "raspunsuri": raspunsuri_model(a.model, intrebari, a.lungime)}
        rez["suma"] = numara_raspunsuri([x["raspuns"] for x in rez["raspunsuri"]])
    Path(a.iesire).parent.mkdir(parents=True, exist_ok=True)
    Path(a.iesire).write_text(json.dumps(rez, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(rez.get("suma"), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
