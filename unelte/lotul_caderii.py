"""S236 (C-205 nota 15:49; Echipa 25 `PAZA-NAN.md` §3a): lotul pasului la care A2 a căzut cu NaN, citit din
`ferestre.bin`, și un martor de aceeași mărime ales la întâmplare din același fișier.

Doar citește (pachetul, șirul de simboluri, harta surselor, tokenizerul); nu scrie nimic în afară de `--iesire`.

Pentru fiecare fereastră: începutul, grupa, sursa (din hartă), cel mai lung șir din același simbol, câte simboluri
diferite, câte simboluri rare (frecvența într-o probă de referință < `PRAG_RAR` pe milion), câte octeți bruți (simbol
< 256), câte `<|endoftext|>` (= trece peste o graniță de document) și dacă trece peste o graniță de sursă. Plus cele mai
dese 5 simboluri în toate ferestrele la un loc.

    python -X utf8 unelte/lotul_caderii.py --pachet lucru/pachet_os/S230_A2_v1_t304 --pas 90290 \\
        --sir lucru/bucati/w2conv_kc1_be12 --harta lucru/laborator/harta_surse_w2.json \\
        --tokenizer date/ws/bpe_16384.json --iesire lucru/S236/lotul_caderii.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

from unelte.pachet_os import citeste_ferestre  # noqa: E402

LUNGIME = 513  # faza pe simboluri (context 512 + 1)
SAMANTA_MARTOR = 2236
SAMANTA_REFERINTA = 22360
FERESTRE_REFERINTA = 4000
PRAG_RAR = 2.0  # pe milion de simboluri, în proba de referință


def pozitii_pas(pas: int, adunare: int, lot: int) -> list[int]:
    """Pașii se numără de la 1: pasul p folosește ferestrele (p − 1) × adunare × lot … p × adunare × lot − 1."""
    n = adunare * lot
    return list(range((pas - 1) * n, pas * n))


def cel_mai_lung_sir(x: np.ndarray) -> tuple[int, int]:
    """(lungimea, simbolul) celui mai lung șir de simboluri identice consecutive."""
    if len(x) == 0:
        return 0, -1
    schimb = np.flatnonzero(np.diff(x) != 0)
    capete = np.concatenate(([-1], schimb, [len(x) - 1]))
    lung = np.diff(capete)
    k = int(np.argmax(lung))
    return int(lung[k]), int(x[capete[k] + 1])


class Sir:
    """Șirul unic de simboluri (int16 little-endian), citit pe bucăți după `index.json`."""

    def __init__(self, dosar: str | Path):
        dosar = Path(dosar)
        index = json.loads((dosar / "index.json").read_text(encoding="utf-8"))
        self.bucati = [(int(b["inceput"]), int(b["simboluri"]),
                        np.memmap(dosar / b["fisier"], dtype="<i2", mode="r")) for b in index["bucati"]]
        self.total = int(index["simboluri_total"])

    def citeste(self, inceput: int, lung: int) -> np.ndarray:
        rez = []
        poz, ramas = inceput, lung
        for b0, n, m in self.bucati:
            if ramas == 0:
                break
            if b0 <= poz < b0 + n:
                cat = min(ramas, b0 + n - poz)
                rez.append(np.asarray(m[poz - b0 : poz - b0 + cat], dtype=np.int64))
                poz += cat
                ramas -= cat
        if ramas:
            raise ValueError(f"fereastra {inceput}+{lung} iese din șir")
        return np.concatenate(rez)


def surse_din_harta(harta: dict[str, Any], total_sir: int) -> list[tuple[str, int, int]]:
    s = [(x["sursa"], int(x["simbol_inceput"]), int(x["simbol_sfarsit"])) for x in harta["surse"]]
    s.append(("conversatie", int(harta["simboluri_total"]), total_sir))
    return s


def sursa_la(surse: list[tuple[str, int, int]], poz: int) -> str:
    for nume, lo, hi in surse:
        if lo <= poz < hi:
            return nume
    return "?"


def masuri(x: np.ndarray, rare: set[int], eot: int) -> dict[str, Any]:
    lung, simbol = cel_mai_lung_sir(x)
    return {"sir_lung": lung, "sir_simbol": simbol, "diferite": int(len(np.unique(x))),
            "rare": int(sum(1 for t in x.tolist() if t in rare)), "octeti_bruti": int((x < 256).sum()),
            "endoftext": int((x == eot).sum())}


def analizeaza(pozitii: list[int], f: dict[str, Any], sir: Sir, surse, rare: set[int], eot: int,
               decodeaza, lung: int = LUNGIME) -> dict[str, Any]:
    ferestre, toate = [], Counter()
    for i in pozitii:
        inc = int(f["inceputuri"][i])
        x = sir.citeste(inc, lung)
        toate.update(x.tolist())
        s0, s1 = sursa_la(surse, inc), sursa_la(surse, inc + lung - 1)
        m = masuri(x, rare, eot)
        m.update({"pozitie": i, "inceput": inc, "grupa": f["grupe"][int(f["grupa"][i])], "sursa": s0,
                  "peste_granita_sursa": s0 != s1,
                  "text": decodeaza(x[:200].tolist()).replace("\n", "⏎")[:120]})
        ferestre.append(m)
    top = [{"simbol": t, "de_cate_ori": c, "text": decodeaza([t])} for t, c in toate.most_common(5)]
    return {"ferestre": ferestre, "top5": top, "simboluri": sum(toate.values())}


def frecvente_referinta(f: dict[str, Any], sir: Sir, n: int, samanta: int, lung: int = LUNGIME) -> Counter:
    rng = random.Random(samanta)
    c: Counter = Counter()
    for i in rng.sample(range(len(f["inceputuri"])), n):
        c.update(sir.citeste(int(f["inceputuri"][i]), lung).tolist())
    return c


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as fi:
        for b in iter(lambda: fi.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--pachet", required=True)
    p.add_argument("--pas", type=int, required=True)
    p.add_argument("--sir", required=True)
    p.add_argument("--harta", required=True)
    p.add_argument("--tokenizer", required=True)
    p.add_argument("--suma", default="a9e175fd0adb64c392e4a0b3ef410bbb319cb0787a9ba3fdaa07fddef8192cb1")
    p.add_argument("--iesire", required=True)
    a = p.parse_args(argv)

    from module.tokenizer_bpe import TokenizerBPE

    cale = Path(a.pachet) / "ferestre.bin"
    suma = sha256(cale)
    if suma != a.suma:
        print(f"suma ferestre.bin {suma} ≠ {a.suma}: mă opresc")
        return 2
    f = citeste_ferestre(cale)
    tok = TokenizerBPE.incarca(a.tokenizer)
    eot = tok.speciale["<|endoftext|>"]
    sir = Sir(a.sir)
    harta = json.loads(Path(a.harta).read_text(encoding="utf-8"))
    surse = surse_din_harta(harta, sir.total)

    ref = frecvente_referinta(f, sir, FERESTRE_REFERINTA, SAMANTA_REFERINTA)
    n_ref = sum(ref.values())
    rare = {t for t in range(tok.marime) if ref.get(t, 0) / n_ref * 1e6 < PRAG_RAR}

    lot = pozitii_pas(a.pas, f["adunare"], f["lot"])
    martor = sorted(random.Random(SAMANTA_MARTOR).sample(range(len(f["inceputuri"])), len(lot)))
    rez = {
        "pachet": str(a.pachet), "ferestre_bin_sha256": suma, "pas": a.pas, "adunare": f["adunare"], "lot": f["lot"],
        "lungime_fereastra": LUNGIME, "endoftext": eot,
        "rare": {"prag_pe_milion": PRAG_RAR, "referinta_ferestre": FERESTRE_REFERINTA,
                 "referinta_samanta": SAMANTA_REFERINTA, "referinta_simboluri": n_ref, "simboluri_rare": len(rare)},
        "lotul": analizeaza(lot, f, sir, surse, rare, eot, tok.decodeaza),
        # pozițiile cerute de Echipa 25 (PAZA-NAN.md §3a): ultimele 6 ale pasului
        "ultimul_micro_lot": lot[-6:],
        "martor": {"samanta": SAMANTA_MARTOR, **analizeaza(martor, f, sir, surse, rare, eot, tok.decodeaza)},
    }
    Path(a.iesire).parent.mkdir(parents=True, exist_ok=True)
    Path(a.iesire).write_text(json.dumps(rez, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: rez[k] for k in ("ferestre_bin_sha256", "pas", "rare")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
