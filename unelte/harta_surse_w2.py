"""S155 (C-175 pasul D0): harta surselor din W2 — unde începe și unde se termină fiecare sursă, ÎN SIMBOLURI.

Amestecul W2 (`date/ws/amestec/antrenare.txt`) e scris de `unelte/pregateste_amestec_ws.py` sursă după sursă, în
ordinea din `AMESTEC` (`unelte/antreneaza_tokenizer_ws.py`), iar `date/ws/amestec/info.json` are octeții fiecărei
surse în aceeași ordine. Simbolurile lui (`lucru/bucati/w2_amestec_be12`, int16) sunt textul întreg tokenizat. Pentru
fiecare simbol luăm lungimea lui în octeți (din tokenizer), adunăm cumulat și căutăm simbolul la care suma atinge
EXACT granița fiecărei surse.

Amestecul a fost tokenizat după `read_text` (mod text), care face „\r\n” → „\n”; de aceea (regula (a), aprobată de
supraveghetor 3 dec 2026 23:15) granițele se socotesc în textul TRADUS: octeții fiecărei surse minus „\r\n”-urile ei.

Verificări obligatorii (o verificare picată = harta nu se scrie, codul de ieșire 1; nu se „repară” prin aproximări):
1. totalul de octeți ai simbolurilor = mărimea lui `antrenare.txt` MINUS numărul de „\r\n” din el, exact (mărimea =
   `octeti` din info.json); pentru fiecare sursă, octeții ei (info.json) minus „\r\n”-urile ei = octeții simbolurilor
   ei, exact; niciun „\r” singur (traducerea l-ar schimba fără să scadă octeți);
2. fiecare graniță cade exact între două simboluri, iar primele 200 de caractere decodate de la ea = începutul
   fișierului sursei după aceeași traducere (și = textul din `antrenare.txt` de la acel octet, tradus);
3. suma părților (în simboluri) = 1.

    python -X utf8 unelte/harta_surse_w2.py                  # → lucru/laborator/harta_surse_w2.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte.antreneaza_tokenizer_ws import AMESTEC, cale_sursa  # noqa: E402

BUCATI = "lucru/bucati/w2_amestec_be12"
AMESTEC_TXT = "date/ws/amestec/antrenare.txt"
INFO = "date/ws/amestec/info.json"
TOKENIZER = "date/ws/bpe_16384.json"
IESIRE = "lucru/laborator/harta_surse_w2.json"
CARACTERE_VERIFICARE = 200

# grupele laboratorului de date (C-175): grupa → sursele ei (numele din info.json)
GRUPE: dict[str, list[str]] = {
    "en": ["date/tinystories_tot/antrenare.txt"],
    "wiki": ["wikipedia_ro"],
    "web": ["fineweb2_ro"],
    "carti": ["wikisource_ro"],
    "ro_alt": ["fabule_ro", "europarl_en_ro", "tatoeba_en_ro"],
    "cod": ["cod_stack", "cod_instruct"],
    "numere": ["numere"],
}


def ordinea_surselor() -> list[str]:
    """Sursele în ordinea în care au fost scrise în amestec (ordinea din AMESTEC)."""
    return [s for _, (_, surse) in AMESTEC.items() for s in surse]


def lungimi_simboluri(cale_tokenizer: str | Path) -> np.ndarray:
    """Lungimea în octeți a fiecărui simbol al tokenizer-ului (speciale incluse, ca text)."""
    from module.tokenizer_bpe import TokenizerBPE

    tok = TokenizerBPE.incarca(cale_tokenizer)
    return np.array([len(tok.octeti(i)) for i in range(tok.marime)], dtype=np.int64)


def fisierele_bucatilor(director: Path) -> list[tuple[Path, int, int]]:
    """(fișier, început, simboluri) pentru fiecare bucată, din index.json."""
    index = json.loads((director / "index.json").read_text(encoding="utf-8"))
    if index.get("tip") != "int16" or index.get("ordine_octeti") != "little":
        raise ValueError("bucățile trebuie să fie int16 little-endian")
    return [(director / b["fisier"], int(b["inceput"]), int(b["simboluri"])) for b in index["bucati"]]


def cauta_granitele(bucati: list[tuple[Path, int, int]], lungimi: np.ndarray,
                    granite_octeti: list[int]) -> tuple[list[int | None], int, int]:
    """Pentru fiecare graniță (în octeți, crescător) indexul simbolului la care suma cumulată de dinainte e EXACT
    granița (None dacă nicio graniță de simbol nu cade acolo). Întoarce și totalul de octeți și de simboluri."""
    rezultat: list[int | None] = [None] * len(granite_octeti)
    tinte = np.asarray(granite_octeti, dtype=np.int64)
    baza_octeti = 0
    total_simboluri = 0
    for fisier, inceput, n in bucati:
        if inceput != total_simboluri:
            raise ValueError(f"{fisier.name}: începe la {inceput}, așteptam {total_simboluri}")
        sim = np.memmap(fisier, dtype="<i2", mode="r", shape=(n,))
        lung = lungimi[np.asarray(sim, dtype=np.int64)]
        # inceputuri[i] = octeții dinaintea simbolului i (global)
        cumul = np.cumsum(lung)
        inceputuri = baza_octeti + np.concatenate(([0], cumul[:-1]))
        sfarsit = baza_octeti + int(cumul[-1])
        for k, t in enumerate(tinte):
            if rezultat[k] is None and baza_octeti <= t < sfarsit:
                j = int(np.searchsorted(inceputuri, t))
                if j < n and int(inceputuri[j]) == int(t):
                    rezultat[k] = inceput + j
        baza_octeti = sfarsit
        total_simboluri += n
        del sim
    for k, t in enumerate(tinte):  # o graniță chiar la capăt (după ultimul simbol)
        if rezultat[k] is None and int(t) == baza_octeti:
            rezultat[k] = total_simboluri
    return rezultat, baza_octeti, total_simboluri


def simbolurile_de_la(bucati: list[tuple[Path, int, int]], pozitie: int, cate: int) -> list[int]:
    """`cate` simboluri de la poziția globală dată (pot trece dintr-o bucată în alta)."""
    rez: list[int] = []
    for fisier, inceput, n in bucati:
        if inceput + n <= pozitie or len(rez) >= cate:
            continue
        sim = np.memmap(fisier, dtype="<i2", mode="r", shape=(n,))
        de_la = max(0, pozitie - inceput)
        rez.extend(int(x) for x in sim[de_la: de_la + cate - len(rez)])
        del sim
    return rez


def tradu(text: str) -> str:
    """Traducerea capetelor de rând din `read_text` (mod text): „\r\n” → „\n”, „\r” → „\n”."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def numara_crlf(cale: Path, lungimi_surse: list[int], felie: int = 1 << 26) -> list[dict[str, int]]:
    """Pentru fiecare sursă (octeți consecutivi în fișier, în ordine) câte „\r\n” și câte „\r” singure are.
    Un „\r\n” rupt între două felii se numără o dată; unul rupt între două surse NU se numără (ar fi pe graniță)."""
    rez: list[dict[str, int]] = []
    with Path(cale).open("rb") as f:
        for n in lungimi_surse:
            ramas, cr, crlf, ultim = int(n), 0, 0, b""
            while ramas:
                b = f.read(min(ramas, felie))
                if not b:
                    raise ValueError(f"{cale}: fișierul se termină înainte de capătul surselor")
                ramas -= len(b)
                cr += b.count(b"\r")
                crlf += b.count(b"\r\n") + (1 if ultim == b"\r" and b[:1] == b"\n" else 0)
                ultim = b[-1:]
            rez.append({"octeti": int(n), "crlf": crlf, "cr_singur": cr - crlf})
    return rez


def inceput_fisier(cale: Path, caractere: int) -> str:
    """Primele `caractere` caractere ale fișierului, după traducerea capetelor de rând."""
    with Path(cale).open(encoding="utf-8", newline="") as f:
        return tradu(f.read(caractere * 2 + 2))[:caractere]


def text_din_amestec(cale: Path, octet: int, caractere: int) -> str:
    """Textul din amestec de la octetul dat (în fișierul brut), tradus, primele `caractere` caractere."""
    with Path(cale).open("rb") as f:
        f.seek(octet)
        date = f.read(caractere * 8 + 8)
    return tradu(date.decode("utf-8", errors="replace"))[:caractere]


def sha256_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def construieste(radacina: Path = RADACINA, bucati_dir: str = BUCATI, amestec: str = AMESTEC_TXT, info: str = INFO,
                 tokenizer: str = TOKENIZER, grupe: dict[str, list[str]] | None = None,
                 caractere: int = CARACTERE_VERIFICARE, cale_surse: Any = None) -> dict[str, Any]:
    """Harta + verificările. `cale_surse(nume) → Path` (implicit `cale_sursa` din tokenizer_ws, relativ la rădăcină)."""
    from module.tokenizer_bpe import TokenizerBPE

    grupe = grupe or GRUPE
    cale_surse = cale_surse or (lambda s: radacina / cale_sursa(s))
    fisa = json.loads((radacina / info).read_text(encoding="utf-8"))
    surse_info: dict[str, Any] = fisa["surse"]
    # info.json e scris în ordinea scrierii; trebuie să fie și ordinea din AMESTEC (altfel verificarea pică)
    ordine = list(surse_info)
    ordine_amestec = [s for s in ordinea_surselor() if s in surse_info]
    lungimi = lungimi_simboluri(radacina / tokenizer)
    bucati = fisierele_bucatilor(radacina / bucati_dir)
    # granițele în fișierul brut (octeți din info.json) și în textul tradus (minus „\r\n”-urile fiecărei surse)
    lungimi_surse = [int(surse_info[s]["octeti"]) for s in ordine]
    cr_surse = numara_crlf(radacina / amestec, lungimi_surse)
    granite, granite_traduse, acum, acum_t = [0], [0], 0, 0
    for n, c in zip(lungimi_surse, cr_surse):
        acum += n
        acum_t += n - c["crlf"]
        granite.append(acum)
        granite_traduse.append(acum_t)
    total_crlf = sum(c["crlf"] for c in cr_surse)
    poz, total_octeti, total_simboluri = cauta_granitele(bucati, lungimi, granite_traduse)
    marime_fisier = (radacina / amestec).stat().st_size
    verificari: dict[str, Any] = {
        "total_octeti_simboluri": total_octeti, "marime_antrenare_txt": marime_fisier,
        "crlf_total": total_crlf, "marime_minus_crlf": marime_fisier - total_crlf,
        "octeti_info_json": int(fisa["octeti"]),
        "total_octeti_ok": (total_octeti == marime_fisier - total_crlf == acum_t
                            and marime_fisier == int(fisa["octeti"]) == acum),
        "fara_cr_singur": all(c["cr_singur"] == 0 for c in cr_surse),
        "ordinea_ca_in_AMESTEC": ordine == ordine_amestec,
    }
    tok = TokenizerBPE.incarca(radacina / tokenizer)
    surse: list[dict[str, Any]] = []
    granite_ok = all(p is not None for p in poz)
    for k, s in enumerate(ordine):
        start, stop = poz[k], poz[k + 1]
        intrare: dict[str, Any] = {"sursa": s, "categorie": surse_info[s].get("categorie"),
                                   "octet_inceput": granite[k], "octet_sfarsit": granite[k + 1],
                                   "crlf": cr_surse[k]["crlf"], "cr_singur": cr_surse[k]["cr_singur"],
                                   "octet_tradus_inceput": granite_traduse[k],
                                   "octet_tradus_sfarsit": granite_traduse[k + 1],
                                   "simbol_inceput": start, "simbol_sfarsit": stop}
        # octeții simbolurilor sursei = diferența granițelor traduse, DOAR dacă ambele cad exact pe simboluri
        intrare["octeti_minus_crlf_ok"] = (
            start is not None and stop is not None
            and lungimi_surse[k] - cr_surse[k]["crlf"] == granite_traduse[k + 1] - granite_traduse[k])
        if start is not None:
            decodat = tok.decodeaza(simbolurile_de_la(bucati, start, caractere * 2 + 16))[:caractere]
            din_sursa = inceput_fisier(cale_surse(s), caractere)
            din_amestec = text_din_amestec(radacina / amestec, granite[k], caractere)
            intrare["inceput_ok"] = decodat == din_sursa == din_amestec
            intrare["inceput_decodat"] = decodat[:80]
            if not intrare["inceput_ok"]:
                intrare["inceput_sursa"] = din_sursa[:80]
                intrare["inceput_amestec"] = din_amestec[:80]
        else:
            intrare["inceput_ok"] = False
        surse.append(intrare)
    verificari["granite_exacte"] = granite_ok
    verificari["octeti_pe_surse_ok"] = all(x["octeti_minus_crlf_ok"] for x in surse)
    verificari["inceputuri_ok"] = all(x["inceput_ok"] for x in surse)
    if granite_ok:
        for x in surse:
            x["simboluri"] = x["simbol_sfarsit"] - x["simbol_inceput"]
            x["parte_reala"] = x["simboluri"] / total_simboluri
            x["parte_octeti"] = (x["octet_sfarsit"] - x["octet_inceput"]) / marime_fisier
        suma = sum(x["parte_reala"] for x in surse)
        verificari["suma_partilor"] = suma
        verificari["suma_partilor_ok"] = abs(suma - 1.0) < 1e-12 and \
            sum(x["simboluri"] for x in surse) == total_simboluri
    else:
        verificari["suma_partilor_ok"] = False
    pe_grupe: dict[str, Any] = {}
    if granite_ok:
        dupa_nume = {x["sursa"]: x for x in surse}
        neacoperite = [s for s in ordine if not any(s in v for v in grupe.values())]
        verificari["toate_sursele_in_grupe"] = not neacoperite
        for g, membri in grupe.items():
            xs = [dupa_nume[m] for m in membri if m in dupa_nume]
            pe_grupe[g] = {"surse": [x["sursa"] for x in xs],
                           "intervale": [[x["simbol_inceput"], x["simbol_sfarsit"]] for x in xs],
                           "simboluri": sum(x["simboluri"] for x in xs),
                           "parte_reala": sum(x["simboluri"] for x in xs) / total_simboluri}
    verificari["toate_ok"] = bool(verificari["total_octeti_ok"] and verificari["ordinea_ca_in_AMESTEC"]
                                  and verificari["fara_cr_singur"] and verificari["octeti_pe_surse_ok"]
                                  and verificari["granite_exacte"]
                                  and verificari["inceputuri_ok"] and verificari["suma_partilor_ok"]
                                  and verificari.get("toate_sursele_in_grupe", False))
    index = json.loads((radacina / bucati_dir / "index.json").read_text(encoding="utf-8"))
    return {"ce_este": "S155 (C-175 D0): harta surselor din W2 în simboluri (lucru/bucati/w2_amestec_be12)",
            "regula": "(a) granițele în textul tradus: octeții sursei minus „\\r\\n”-urile ei (supraveghetor, 3 dec 23:15)",
            "simboluri_total": total_simboluri, "octeti_total": total_octeti, "crlf_total": total_crlf,
            "bucati": {"director": bucati_dir, "sha256_tot": index.get("sha256_tot")},
            "amestec": {"fisier": amestec, "info": info}, "tokenizer": tokenizer,
            "ordinea_surselor": ordine, "surse": surse, "grupe": pe_grupe, "verificari": verificari}


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--iesire", default=IESIRE)
    a = p.parse_args(argv)
    iesire = Path(a.iesire)
    if not iesire.is_absolute():
        iesire = RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    t0 = time.perf_counter()
    harta = construieste()
    harta["secunde"] = round(time.perf_counter() - t0, 1)
    v = harta["verificari"]
    print(json.dumps(v, ensure_ascii=False, indent=1))
    if not v["toate_ok"]:
        gresit, n = iesire.with_name(iesire.stem + "_PICAT.json"), 2
        while gresit.exists():  # dovezile vechi rămân cum sunt
            gresit, n = iesire.with_name(f"{iesire.stem}_PICAT_{n}.json"), n + 1
        gresit.parent.mkdir(parents=True, exist_ok=True)
        gresit.write_text(json.dumps(harta, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"VERIFICARE PICATĂ: harta NU se scrie; detaliile în {gresit}", file=sys.stderr)
        return 1
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(harta, ensure_ascii=False, indent=1), encoding="utf-8")
    for g, x in harta["grupe"].items():
        print(f"{g:8s} {x['simboluri']:>13,} simboluri  {x['parte_reala']:.4%}")
    print(f"Harta scrisă în {iesire} ({harta['secunde']} s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
