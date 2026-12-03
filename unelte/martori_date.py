"""S155 (C-175 pasul D0): martorii laboratorului DATELOR — doar măsurare (ca „felia” din `unelte/laborator_reteta.py`).

Patru felii fixe de câte 100.000 de caractere (tăiate la text întreg, ca `unelte/validari_text.inceput_de_text`), fiecare
cu SHA-256 scris:
- `cod`      — începutul validării `date/ws/curat/cod_stack/validare.txt`;
- `fabule`   — începutul validării `date/ws/curat/fabule_ro/validare.txt`;
- `europarl` — începutul validării `date/ws/curat/europarl_en_ro/validare.txt`;
- `numere`   — text de numere generat de `unelte/numere_ws.text_numere` cu sămânța 1 (antrenarea W2 a folosit 0).
Nota unui martor = biți totali ÷ octeți (UTF-8) ai feliei, ca `romana_bpb`. Validările nu sunt în antrenare (W2 a fost
scris doar din fișierele `antrenare.txt`).

    # referințele (media a două modele) și zgomotul lor (diferența), pe procesor:
    python -X utf8 unelte/martori_date.py --model lucru/laborator/S154_comb42/model.pt \\
        --model lucru/laborator/S154_conf/model.pt --iesire lucru/laborator/martori_ref_S154.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

CARACTERE = 100_000
SAMANTA_NUMERE = 1  # antrenarea W2: text_numere(…, samanta=0)
VALIDARI: dict[str, str] = {
    "cod": "date/ws/curat/cod_stack/validare.txt",
    "fabule": "date/ws/curat/fabule_ro/validare.txt",
    "europarl": "date/ws/curat/europarl_en_ro/validare.txt",
}
PRAG_MINIM = 0.03
FACTOR_ZGOMOT = 3.0


def taie_la_text_intreg(text: str, caractere: int) -> str:
    """Aceeași regulă ca `inceput_de_text`, pe un șir: până la ultimul „<|endoftext|>” dinainte de `caractere` (dacă e
    după jumătate), altfel la ultimul sfârșit de rând."""
    from unelte.validari_text import SEPARATOR

    if len(text) <= caractere:
        return text
    capat = text.rfind(SEPARATOR, 0, caractere)
    if capat > caractere // 2:
        return text[:capat]
    return text[: text.rfind("\n", 0, caractere) + 1] or text[:caractere]


def felii(caractere: int = CARACTERE, validari: dict[str, str] | None = None,
          samanta_numere: int = SAMANTA_NUMERE, radacina: Path = RADACINA) -> dict[str, dict[str, Any]]:
    """{nume: {text, sursa, caractere, octeti, sha256}} — mereu același text pentru aceleași argumente."""
    from unelte.numere_ws import text_numere
    from unelte.validari_text import inceput_de_text

    rez: dict[str, dict[str, Any]] = {}
    for nume, cale in (validari or VALIDARI).items():
        p = Path(cale)
        p = p if p.is_absolute() else radacina / p
        rez[nume] = {"text": inceput_de_text(p, caractere), "sursa": str(cale)}
    rez["numere"] = {"text": taie_la_text_intreg(text_numere(caractere * 3, samanta=samanta_numere), caractere),
                     "sursa": f"unelte/numere_ws.text_numere(samanta={samanta_numere})"}
    for x in rez.values():
        b = x["text"].encode("utf-8")
        x.update({"caractere": len(x["text"]), "octeti": len(b), "sha256": hashlib.sha256(b).hexdigest()})
    return rez


def masoara_model(model: Any, caractere: int = CARACTERE, validari: dict[str, str] | None = None) -> dict[str, Any]:
    """Nota fiecărui martor pe un model deja încărcat (biti_pentru)."""
    import torch

    rez: dict[str, Any] = {}
    t0 = time.perf_counter()
    with torch.no_grad():
        for nume, f in felii(caractere, validari).items():
            t = time.perf_counter()
            biti = float(model.biti_pentru(f["text"]))
            rez[nume] = {"biti_pe_octet": biti / f["octeti"] if f["octeti"] else float("inf"),
                         "biti": biti, "octeti": f["octeti"], "caractere": f["caractere"], "sha256": f["sha256"],
                         "sursa": f["sursa"], "secunde": round(time.perf_counter() - t, 1)}
    return {"martori": rez, "secunde": round(time.perf_counter() - t0, 1)}


def incarca(cale: str | Path, dispozitiv: str = "cpu") -> Any:
    """Un model al laboratorului (`<iesire>/model.pt`, ModelTrepte) — doar citit."""
    from module.model_trepte import ModelTrepte

    m = ModelTrepte(dispozitiv=dispozitiv, tokenizer="bpe")
    m.incarca(str(cale))
    return m


def referinte(masurari: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Media modelelor (referința), zgomotul (cea mai mare diferență între ele) și pragul max(0,03; 3 × zgomotul)."""
    modele = list(masurari)
    nume = list(masurari[modele[0]]["martori"])
    rez: dict[str, Any] = {}
    for n in nume:
        valori = [masurari[m]["martori"][n]["biti_pe_octet"] for m in modele]
        zgomot = max(valori) - min(valori)
        rez[n] = {"pe_modele": dict(zip(modele, valori)), "referinta": sum(valori) / len(valori),
                  "zgomot": zgomot, "prag": max(PRAG_MINIM, FACTOR_ZGOMOT * zgomot)}
    return rez


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--model", action="append", required=True, help="model.pt (se poate da de mai multe ori)")
    p.add_argument("--iesire", required=True)
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cpu")
    p.add_argument("--caractere", type=int, default=CARACTERE)
    a = p.parse_args(argv)
    iesire = Path(a.iesire)
    iesire = iesire if iesire.is_absolute() else RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    lipsa = [m for m in a.model if not (Path(m) if Path(m).is_absolute() else RADACINA / m).exists()]
    if lipsa:
        raise SystemExit(f"modelele nu mai sunt pe disc: {lipsa}")
    masurari: dict[str, Any] = {}
    for m in a.model:
        cale = Path(m) if Path(m).is_absolute() else RADACINA / m
        print(f"măsor {m} …", flush=True)
        model = incarca(cale, a.dispozitiv)
        masurari[m] = {**masoara_model(model, a.caractere), "sha256_model": _sha(cale)}
        print(json.dumps({k: round(v["biti_pe_octet"], 5) for k, v in masurari[m]["martori"].items()}), flush=True)
        del model
    rezultat: dict[str, Any] = {"ce_este": "S155 (C-175 D0): martorii laboratorului datelor — referințe",
                                "caractere": a.caractere, "samanta_numere": SAMANTA_NUMERE, "masurari": masurari,
                                "referinte": referinte(masurari) if len(masurari) > 1 else None,
                                "regula_prag": f"max({PRAG_MINIM}; {FACTOR_ZGOMOT:g} × zgomotul)"}
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_text(json.dumps(rezultat, ensure_ascii=False, indent=1), encoding="utf-8")
    if rezultat["referinte"]:
        for n, x in rezultat["referinte"].items():
            print(f"{n:9s} referința {x['referinta']:.4f}  zgomot {x['zgomot']:.4f}  prag {x['prag']:.4f}")
    print(f"Scris în {iesire}.")
    return 0


def _sha(cale: Path) -> str:
    h = hashlib.sha256()
    with cale.open("rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


if __name__ == "__main__":
    raise SystemExit(main())
