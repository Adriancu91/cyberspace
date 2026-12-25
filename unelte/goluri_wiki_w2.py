"""S238: golurile din Wikipedia pe care a văzut-o Kronos (doar citire, doar procesor).

Numără șapte tipare de „valori pierdute la desfacere” pe EXACT octeții unei surse din
`date/ws/amestec/antrenare.txt` (granițele din `lucru/laborator/harta_surse_w2.json`),
pe fiecare rând al fiecărui text (textele sunt despărțite de `<|endoftext|>`).

    python -X utf8 unelte/goluri_wiki_w2.py ruleaza --iesire lucru/goluri_wiki/s238.json

Nu scrie nimic în `date/`; refuză să scrie peste un rezultat existent.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
import time
from pathlib import Path

DESPARTITOR = "<|endoftext|>"

# Tiparele, exact cum le scrie sarcina S238 (Python `re`, pe fiecare rând).
TIPARE_TEXT = {
    "T1": r"\S {2,}\S",
    "T2": r"\(\s*%\s*\)",
    "T3": r"\(\s*[,;]?\s*\)",
    "T4": r"suprafață de\s*[,.;)]",
    "T5": r"\b(?:de|cu|din|la|în|aproximativ|circa) [,.;:)]",
    # T6: „de/cu locuitori|km|…” fără cifră înainte (verificat separat în `_t6_bun`).
    "T6": r"\b(?:de|cu) (?:locuitori|km²|km|hectare|metri|%)(?!\w)",
    "T7": r",\s*,",
}
TIPARE = {k: re.compile(v) for k, v in TIPARE_TEXT.items()}
NUME = list(TIPARE)


def _t6_bun(rand: str, m: re.Match) -> bool:
    """T6 se socotește doar dacă înainte de „de ”/„cu ” nu e un număr."""
    inainte = rand[: m.start()].rstrip()
    return not (inainte and inainte[-1].isdigit())


def potriviri_rand(rand: str) -> dict[str, int]:
    """Câte potriviri are fiecare tipar într-un rând."""
    rez = {}
    for k, r in TIPARE.items():
        if k == "T6":
            n = sum(1 for m in r.finditer(rand) if _t6_bun(rand, m))
        else:
            n = sum(1 for _ in r.finditer(rand))
        if n:
            rez[k] = n
    return rez


def numara(text: str, samanta: int | None = None, cate_exemple: int = 40,
           litere_exemplu: int = 200) -> dict:
    """Numărătorile pe un șir întreg (cu despărțitori `<|endoftext|>`)."""
    potriviri = {k: 0 for k in NUME}
    texte_cu = {k: 0 for k in NUME}
    texte_cu_oricare = 0
    cuvinte = 0
    texte = 0
    bucati = 0
    rnd = random.Random(samanta) if samanta is not None else None
    rezervor: list[dict] = []
    randuri_cu_tipar = 0
    for bucata in text.split(DESPARTITOR):
        bucati += 1
        if not bucata.strip():
            continue
        texte += 1
        cuvinte += len(bucata.split())
        vazute: set[str] = set()
        for rand in bucata.split("\n"):
            if not rand:
                continue
            p = potriviri_rand(rand)
            if not p:
                continue
            for k, n in p.items():
                potriviri[k] += n
            vazute.update(p)
            if rnd is not None:
                randuri_cu_tipar += 1
                ex = {"text": texte, "tipare": sorted(p), "rand": rand[:litere_exemplu]}
                if len(rezervor) < cate_exemple:
                    rezervor.append(ex)
                else:
                    j = rnd.randrange(randuri_cu_tipar)
                    if j < cate_exemple:
                        rezervor[j] = ex
        for k in vazute:
            texte_cu[k] += 1
        if vazute:
            texte_cu_oricare += 1
    tabel = {}
    for k in NUME:
        tabel[k] = {
            "tipar": TIPARE_TEXT[k],
            "potriviri": potriviri[k],
            "la_1000_cuvinte": round(potriviri[k] * 1000 / cuvinte, 4) if cuvinte else 0.0,
            "texte": texte_cu[k],
            "procent_texte": round(100 * texte_cu[k] / texte, 3) if texte else 0.0,
        }
    rez = {
        "bucati_intre_despartitori": bucati,
        "texte": texte,
        "cuvinte": cuvinte,
        "tipare": tabel,
        "texte_cu_oricare": texte_cu_oricare,
        "procent_texte_cu_oricare": round(100 * texte_cu_oricare / texte, 3) if texte else 0.0,
    }
    if rnd is not None:
        rez["randuri_cu_tipar"] = randuri_cu_tipar
        rez["exemple"] = rezervor
    return rez


def sha256_fisier(cale: Path, bloc: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        while True:
            b = f.read(bloc)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def citeste_bucata(cale: Path, inceput: int, sfarsit: int) -> bytes:
    with open(cale, "rb") as f:
        f.seek(inceput)
        date = f.read(sfarsit - inceput)
    if len(date) != sfarsit - inceput:
        raise ValueError(f"am citit {len(date)} octeți, nu {sfarsit - inceput}")
    return date


def masoara_sursa(cale: Path, sursa: dict, samanta: int | None) -> dict:
    t0 = time.time()
    date = citeste_bucata(cale, sursa["octet_inceput"], sursa["octet_sfarsit"])
    text = date.decode("utf-8")
    rez = {
        "sursa": sursa["sursa"],
        "octet_inceput": sursa["octet_inceput"],
        "octet_sfarsit": sursa["octet_sfarsit"],
        "octeti": len(date),
        "sha256_bucata": hashlib.sha256(date).hexdigest(),
        "primele_80": text[:80],
        "ultimele_80": text[-80:],
        "inceput_ca_in_harta": text.startswith(sursa.get("inceput_decodat", "")),
        "crlf_in_bucata": date.count(b"\r\n"),
    }
    del date
    rez.update(numara(text, samanta=samanta))
    rez["secunde"] = round(time.time() - t0, 1)
    return rez


def ruleaza(a) -> int:
    iesire = Path(a.iesire)
    if iesire.exists():
        print(f"refuz: {iesire} există deja (numărătoarea se face o singură dată)")
        return 2
    t0 = time.time()
    info = json.loads(Path(a.info).read_text(encoding="utf-8"))
    harta = json.loads(Path(a.harta).read_text(encoding="utf-8"))
    cale = Path(harta["amestec"]["fisier"])
    if cale.as_posix() != Path(a.fisier).as_posix():
        print(f"refuz: harta e pentru {cale}, nu pentru {a.fisier}")
        return 2
    marime = cale.stat().st_size
    if marime != info["octeti"]:
        print(f"refuz: {cale} are {marime} octeți, info.json zice {info['octeti']}")
        return 2
    print("SHA-256 al fișierului întreg …", flush=True)
    sha_tot = sha256_fisier(cale)
    print(sha_tot, flush=True)
    surse = harta["surse"]
    wiki = next(s for s in surse if s["sursa"] == a.wiki)
    web = next(s for s in surse if s["sursa"] == a.web)
    if (wiki["octet_inceput"], wiki["octet_sfarsit"]) != (a.inceput, a.sfarsit):
        print(f"refuz: în hartă wiki e {wiki['octet_inceput']}…{wiki['octet_sfarsit']}")
        return 2
    print("wiki …", flush=True)
    r_wiki = masoara_sursa(cale, wiki, a.samanta)
    print(f"wiki gata în {r_wiki['secunde']} s", flush=True)
    print("web …", flush=True)
    r_web = masoara_sursa(cale, web, None)
    print(f"web gata în {r_web['secunde']} s", flush=True)
    rez = {
        "ce_este": "S238: golurile din Wikipedia văzută de Kronos (T1–T7), martor web",
        "fisier": cale.as_posix(),
        "marime": marime,
        "marime_ca_info_json": marime == info["octeti"],
        "sha256_fisier": sha_tot,
        "sha256_info_json": hashlib.sha256(Path(a.info).read_bytes()).hexdigest(),
        "sha256_harta": hashlib.sha256(Path(a.harta).read_bytes()).hexdigest(),
        "samanta_exemple": a.samanta,
        "wiki": r_wiki,
        "web": r_web,
        "secunde": round(time.time() - t0, 1),
    }
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(rez, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"scris {iesire} ({rez['secunde']} s)")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="comanda", required=True)
    r = sub.add_parser("ruleaza")
    r.add_argument("--fisier", default="date/ws/amestec/antrenare.txt")
    r.add_argument("--info", default="date/ws/amestec/info.json")
    r.add_argument("--harta", default="lucru/laborator/harta_surse_w2.json")
    r.add_argument("--wiki", default="wikipedia_ro")
    r.add_argument("--web", default="fineweb2_ro")
    r.add_argument("--inceput", type=int, default=2_241_211_236)
    r.add_argument("--sfarsit", type=int, default=2_764_160_378)
    r.add_argument("--samanta", type=int, default=2238)
    r.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    if a.comanda == "ruleaza":
        return ruleaza(a)
    return 1


if __name__ == "__main__":
    sys.exit(main())
