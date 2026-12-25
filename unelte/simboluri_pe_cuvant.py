"""S241: câte simboluri dă tokenizerul lui Kronos (`date/ws/bpe_16384.json`) pe un cuvânt românesc. Doar citire.

Regula (scrisă și în raport):
- **cuvânt** = un șir maximal de caractere pentru care `str.isalpha()` e adevărat (litere Unicode, cu diacritice);
  cifrele, semnele, spațiile și „_” despart cuvintele și nu sunt cuvinte;
- fiecare apariție a unui cuvânt se codează SINGURĂ: cu un spațiu în față dacă în text caracterul dinaintea lui e
  exact un spațiu „ ” (așa taie tokenizerul: bucata „ ?litere”), altfel fără spațiu (început de rând, după
  ghilimele, paranteză, cratimă etc.); numărul de simboluri al cuvântului = lungimea codului acestei forme;
- „simboluri pe tot textul” = `len(codifica(text))` pe felie (cu spații, semne, cifre), împărțit la numărul de cuvinte.

    python unelte/simboluri_pe_cuvant.py ruleaza --iesire lucru/cascada/S241_proba/s241.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from module.tokenizer_bpe import TokenizerBPE  # noqa: E402

# Candidații: litere ca la tokenizer (\w fără cifre și „_”); apoi se păstrează doar șirurile cu isalpha().
_CANDIDATI = re.compile(r"[^\W\d_]+")


def cuvinte(text: str):
    """Dă (forma de codat, cuvântul) pentru fiecare cuvânt din text, în ordine."""
    for m in _CANDIDATI.finditer(text):
        s, start = m.group(), m.start()
        bucati = [(s, 0)] if s.isalpha() else _desparte_alfa(s)
        for w, dep in bucati:
            poz = start + dep
            spatiu = poz > 0 and text[poz - 1] == " "
            yield (" " + w if spatiu else w), w


def _desparte_alfa(s: str) -> list[tuple[str, int]]:
    rez, cur, inc = [], [], 0
    for i, c in enumerate(s):
        if c.isalpha():
            if not cur:
                inc = i
            cur.append(c)
        elif cur:
            rez.append(("".join(cur), inc))
            cur = []
    if cur:
        rez.append(("".join(cur), inc))
    return rez


def numara(text: str, tok: TokenizerBPE, pe_tot: bool = True, prag_frecvent: int = 100, cate_lungi: int = 10) -> dict:
    forme: Counter[str] = Counter()
    for forma, _ in cuvinte(text):
        forme[forma] += 1
    lung = {f: len(tok._bucata(f)) for f in forme}
    hist: Counter[int] = Counter()
    cu_spatiu = 0
    for f, n in forme.items():
        hist[lung[f]] += n
        if f.startswith(" "):
            cu_spatiu += n
    nr = sum(hist.values())
    simb = sum(k * n for k, n in hist.items())
    # mediana pe apariții
    mediana, acc = None, 0
    for k in sorted(hist):
        acc += hist[k]
        if acc * 2 >= nr and nr:
            mediana = k
            break
    # cele mai lungi cuvinte frecvente: pe cuvânt (fără spațiu), forma cea mai deasă
    pe_cuvant: dict[str, tuple[int, str]] = {}
    total_cuvant: Counter[str] = Counter()
    for f, n in forme.items():
        w = f.lstrip(" ")
        total_cuvant[w] += n
        if w not in pe_cuvant or n > pe_cuvant[w][0]:
            pe_cuvant[w] = (n, f)
    frecvente = [(w, total_cuvant[w], pe_cuvant[w][1]) for w in total_cuvant if total_cuvant[w] >= prag_frecvent]
    frecvente.sort(key=lambda x: (-lung[x[2]], -x[1], x[0]))
    lungi = [{"cuvant": w, "aparitii": n, "forma": repr(f), "simboluri": lung[f],
              "bucati": [tok.octeti(s).decode("utf-8", "replace") for s in tok._bucata(f)]}
             for w, n, f in frecvente[:cate_lungi]]
    rez = {
        "caractere": len(text),
        "cuvinte": nr,
        "cuvinte_cu_spatiu_in_fata": cu_spatiu,
        "forme_distincte": len(forme),
        "simboluri_pe_cuvinte": simb,
        "medie_simboluri_pe_cuvant": round(simb / nr, 4) if nr else None,
        "mediana_simboluri_pe_cuvant": mediana,
        "parte_1_simbol": round(hist[1] / nr, 4) if nr else None,
        "parte_2_simboluri": round(hist[2] / nr, 4) if nr else None,
        "parte_3_sau_mai_multe": round(sum(n for k, n in hist.items() if k >= 3) / nr, 4) if nr else None,
        "histograma": {str(k): hist[k] for k in sorted(hist)},
        "cele_mai_lungi_frecvente": lungi,
    }
    if pe_tot:
        tot = sum(len(b) for b in tok.codifica_pe_bucati(text, marime=5_000_000))
        rez["simboluri_pe_tot_textul"] = tot
        rez["simboluri_tot_text_pe_cuvant"] = round(tot / nr, 4) if nr else None
    return rez


def sha256_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        while b := f.read(1 << 24):
            h.update(b)
    return h.hexdigest()


def _taie(date: bytes, maxim: int | None) -> tuple[bytes, bool]:
    """Primii `maxim` octeți, tăiați la ultimul sfârșit de rând (margine de text)."""
    if maxim is None or len(date) <= maxim:
        return date, False
    capat = date.rfind(b"\n", 0, maxim)
    return date[: capat + 1 if capat > 0 else maxim], True


def felie_wiki(a) -> tuple[str, dict]:
    with open(a.fisier, "rb") as f:
        f.seek(a.inceput)
        date = f.read(a.sfarsit - a.inceput)
    sha = hashlib.sha256(date).hexdigest()
    date, taiat = _taie(date, a.maxim_octeti)
    return date.decode("utf-8"), {"fisier": a.fisier, "octet_inceput": a.inceput, "octet_sfarsit": a.sfarsit,
                                  "sha256_bucata": sha, "taiat_la_maxim": taiat, "octeti_folositi": len(date)}


def felie_conversatie(a) -> tuple[str, dict]:
    cale = Path(a.conversatie)
    randuri = []
    for linie in cale.read_text(encoding="utf-8").splitlines():
        if linie.strip():
            d = json.loads(linie)
            randuri.append(d["prompt"] + " " + d["raspuns"])
    date = ("\n".join(randuri) + "\n").encode("utf-8")
    date, taiat = _taie(date, a.maxim_octeti)
    return date.decode("utf-8"), {"fisier": cale.as_posix(), "sha256_fisier": sha256_fisier(cale),
                                  "replici": len(randuri), "text": "prompt + ' ' + raspuns, un rând pe pereche",
                                  "taiat_la_maxim": taiat, "octeti_folositi": len(date)}


def ruleaza(a) -> int:
    iesire = Path(a.iesire)
    if iesire.exists():
        print(f"refuz: {iesire} există deja")
        return 2
    t0 = time.time()
    tok = TokenizerBPE.incarca(a.tokenizer)
    rez = {"ce_este": "S241: simboluri pe cuvânt românesc (tokenizerul ws 16384)",
           "tokenizer": a.tokenizer, "sha256_tokenizer": sha256_fisier(Path(a.tokenizer)), "reguli": tok.reguli,
           "maxim_octeti": a.maxim_octeti}
    for nume, fn in (("wiki", felie_wiki), ("conversatie", felie_conversatie)):
        t1 = time.time()
        text, meta = fn(a)
        print(f"{nume}: {meta['octeti_folositi']} octeți …", flush=True)
        meta.update(numara(text, tok))
        meta["secunde"] = round(time.time() - t1, 1)
        print(f"{nume}: medie {meta['medie_simboluri_pe_cuvant']} în {meta['secunde']} s", flush=True)
        rez[nume] = meta
        del text
    rez["secunde"] = round(time.time() - t0, 1)
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"scris {iesire} ({rez['secunde']} s)")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="comanda", required=True)
    r = sub.add_parser("ruleaza")
    r.add_argument("--tokenizer", default="date/ws/bpe_16384.json")
    r.add_argument("--fisier", default="date/ws/amestec/antrenare.txt")
    r.add_argument("--inceput", type=int, default=2_241_211_236)
    r.add_argument("--sfarsit", type=int, default=2_764_160_378)
    r.add_argument("--conversatie", default="lucru/conversatie_chat6/antrenare.jsonl")
    r.add_argument("--maxim-octeti", type=int, default=None)
    r.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    return ruleaza(a)


if __name__ == "__main__":
    raise SystemExit(main())
