"""Aduce sursele de conversație, valul doi, și scrie manifestul (agentul `examene`, pasul 8).

    python aduna.py --dest D:/date/conv2 [--doar xquad_ro,tatoeba_ron] [--accepta-schimbate] [--pauza 2]

Doar Python standard. Ia doar adresele din `surse_lista.json`, doar de pe gazdele de acolo, fără redirecționări spre
altă gazdă. Scrie doar în `--dest`: fișierul (întâi `.part`, apoi redenumit dacă suma e cea bună) și
`MANIFEST_DESCARCAT.json` (adresa, licența, octeții, SHA-256, data). Nu șterge nimic: un fișier cu altă sumă rămâne
`<nume>.respins`. Surse care se schimbă des (Tatoeba, o dată pe săptămână): cu `--accepta-schimbate` se păstrează și
cu altă sumă, iar manifestul scrie suma nouă și „alta_decat_lista”.
Descărcarea pe workstation, pentru antrenare, cere „da”-ul lui Adrian (`REGULI.md` §7) — programul nu-l înlocuiește.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

AICI = Path(__file__).resolve().parent
LISTA = AICI / "surse_lista.json"
UA = "KronosExamene/1.0 (https://github.com/Adriancu91/Cyber-hub)"
PLAFON_FISIER = 1_200_000_000     # cel mai mare fișier din listă are ~0,8 GB
PLAFON_TOTAL = 2_000_000_000


class Refuz(Exception):
    pass


class _DoarAceeasiGazda(urllib.request.HTTPRedirectHandler):
    def __init__(self, gazde: set[str]):
        self.gazde = gazde

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        g = urllib.parse.urlsplit(newurl).hostname
        if g not in self.gazde:
            raise Refuz(f"redirecționare refuzată spre altă gazdă: {g}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def citeste_lista(cale: Path = LISTA) -> dict:
    return json.loads(Path(cale).read_text(encoding="utf-8"))


def verifica_adresa(url: str, gazde: set[str]) -> None:
    p = urllib.parse.urlsplit(url)
    if p.scheme != "https" or p.hostname not in gazde:
        raise Refuz(f"adresă refuzată (nu e https pe o gazdă din listă): {url}")


def descarca(url: str, tinta: Path, gazde: set[str], plafon: int, deschide=None) -> tuple[int, str, str]:
    """Scrie în `tinta`; întoarce (octeți, sha256, sha1). Se oprește peste plafon."""
    verifica_adresa(url, gazde)
    deschide = deschide or urllib.request.build_opener(_DoarAceeasiGazda(gazde)).open
    cerere = urllib.request.Request(url, headers={"User-Agent": UA})
    h256, h1, n = hashlib.sha256(), hashlib.sha1(), 0
    with deschide(cerere, timeout=60) as r, tinta.open("wb") as f:
        final = r.geturl() if hasattr(r, "geturl") else url
        verifica_adresa(final, gazde)
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            n += len(b)
            if n > plafon:
                raise Refuz(f"peste plafonul de {plafon} octeți: {url}")
            h256.update(b)
            h1.update(b)
            f.write(b)
    return n, h256.hexdigest(), h1.hexdigest()


def judeca(sursa: dict, octeti: int, sha256: str, sha1: str, accepta_schimbate: bool) -> str:
    """'bun' / 'alta_decat_lista' (păstrat) / 'respins'."""
    asteptat = sursa.get("sha256")
    if asteptat:
        if sha256 == asteptat and octeti == sursa.get("octeti", octeti):
            return "bun"
    elif sursa.get("sha1_publicat"):
        if sha1 == sursa["sha1_publicat"]:
            return "bun"
    else:
        return "respins"
    if sursa.get("se_schimba") and accepta_schimbate:
        return "alta_decat_lista"
    return "respins"


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--dest", type=Path, required=True)
    p.add_argument("--doar", default="")
    p.add_argument("--accepta-schimbate", action="store_true")
    p.add_argument("--pauza", type=float, default=2.0)
    p.add_argument("--lista", type=Path, default=LISTA)
    a = p.parse_args(argv)
    lista = citeste_lista(a.lista)
    gazde = set(lista["gazde_permise"])
    alese = [s for s in lista["surse"] if not a.doar or s["id"] in a.doar.split(",")]
    a.dest.mkdir(parents=True, exist_ok=True)
    manifest = {"scris": dt.datetime.now().isoformat(timespec="seconds"), "lista": str(a.lista.name), "fisiere": []}
    total, cod = 0, 0
    for i, s in enumerate(alese):
        if i:
            time.sleep(max(2.0, a.pauza))
        part = a.dest / (s["fisier"] + ".part")
        try:
            n, h256, h1 = descarca(s["url"], part, gazde, min(PLAFON_FISIER, PLAFON_TOTAL - total))
        except (Refuz, OSError) as e:
            print(f"OPRIT la {s['id']}: {e}", file=sys.stderr)
            manifest["fisiere"].append({"id": s["id"], "url": s["url"], "stare": "eroare", "motiv": str(e)})
            cod = 2
            break
        total += n
        verdict = judeca(s, n, h256, h1, a.accepta_schimbate)
        final = a.dest / (s["fisier"] if verdict != "respins" else s["fisier"] + ".respins")
        part.replace(final)
        manifest["fisiere"].append({"id": s["id"], "fisier": final.name, "url": s["url"], "octeti": n,
                                    "sha256": h256, "sha1": h1, "licenta": s["licenta"],
                                    "licenta_la_sursa": s["licenta_la_sursa"], "stare": verdict,
                                    "data_accesarii": dt.date.today().isoformat()})
        print(f"{s['id']}: {n} o, {h256[:12]}…, {verdict}")
        if verdict == "respins":
            cod = 1
    (a.dest / "MANIFEST_DESCARCAT.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), "utf-8")
    return cod


if __name__ == "__main__":
    sys.exit(main())
