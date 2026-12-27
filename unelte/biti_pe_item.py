"""Biții pe item (S254, PLAN-5-IANUARIE B6 punctul 1): un rând `{id, biti, octeti}` pe item, aceeași unealtă pentru R4
și CM-1 (`itemi_r4.jsonl`, `itemi_cm.jsonl` sau orice fișier cu câmpurile `id`, `prompt`, `raspuns`).

Regula (scrisă și în `<iesire>.meta.json`, la „reguli”):

(a) Se notează biții modelului **doar pe simbolurile câmpului `raspuns`, exact cum e scris** (fără `strip`, fără spațiu
    adăugat: itemii au deja spațiul din față acolo unde trebuie), după simbolurile câmpului `prompt`. Promptul și
    răspunsul se codifică **separat** și se lipesc (ca la `examen_ec1.simboluri_notate`).
(b) Dacă răspunsul are cel mult `context` simboluri: fereastra = ultimele `context + 1` simboluri din prompt + răspuns
    (se taie din stânga promptului); un singur pas al rețelei, exact ca `examen_ec1.biti_raspuns` (fără autocast,
    logits în float32, `cross_entropy` adunat, împărțit la ln 2).
(c) Dacă **răspunsul singur** are mai multe simboluri decât contextul: fereastră glisantă pe `ultimele context simboluri
    ale promptului + răspuns`. Ferestrele încep la 0, h, 2h, … (h = context // 2), fiecare cu cel mult `context`
    simboluri date. Fiecare simbol al răspunsului se notează o singură dată, în fereastra care îi dă cel mai mult
    context din stânga (prompt + răspunsul de dinainte), cel mult `context`. Dacă modelul are poziții
    (`_are_pozitii()`): refuz.
(d) `octeti` = octeții UTF-8 ai lui `raspuns`. `biti` cu 6 zecimale. Nimic din text în ieșire.

Refuz (cod 1, nicio ieșire): ieșirea sau `.meta.json` există deja; id dublat; item fără `id` / `prompt` / `raspuns`;
`raspuns` gol; promptul nu dă niciun simbol (primul simbol al răspunsului n-ar avea context); răspuns mai lung decât
contextul la un model cu poziții.

    python -X utf8 unelte/biti_pe_item.py --model lucru/stocare/modele/experiment_513.pt \\
        --clasa module.model_conversatie:ModelGPTConversatie --itemi itemi_cm.jsonl --iesire biti_cm.jsonl \\
        --dispozitiv cpu --fire 4
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte.masura_deoparte import incarca, sha_fisier  # noqa: E402  (încărcarea modelului, neschimbată)

REGULI = {
    "notat": "doar simbolurile câmpului „raspuns” exact cum e scris (fără strip, fără spațiu adăugat), după "
             "simbolurile câmpului „prompt”; prompt și răspuns codificate separat și lipite",
    "incape": "răspuns ≤ context simboluri: fereastra = ultimele context + 1 simboluri (tăiat din stânga promptului), "
              "un pas, ca examen_ec1.biti_raspuns (float32, cross_entropy adunat / ln 2)",
    "lung": "răspuns > context: fereastră glisantă pe (ultimele context simboluri ale promptului + răspuns), ferestre "
            "la 0, h, 2h, … (h = context // 2), fiecare simbol al răspunsului notat o dată, în fereastra cu cel mai "
            "mult context din stânga (≤ context); model cu poziții → refuz",
    "octeti": "octeții UTF-8 ai lui „raspuns”",
    "iesire": "un rând JSON pe item, în ordinea din --itemi: {id, biti (6 zecimale), octeti}; nimic din text",
    "refuz": "ieșire existentă, id dublat, item fără id / prompt / raspuns, raspuns gol, prompt fără niciun simbol, "
             "răspuns lung la model cu poziții",
}


class Refuz(Exception):
    """Intrări pe care unealta nu le notează (cod 1, nicio ieșire)."""


def citeste_itemi(cale: str | Path) -> list[dict[str, Any]]:
    """Itemii, în ordine; refuză id dublat, câmpuri lipsă și răspuns gol."""
    cale = Path(cale)
    if not cale.exists():
        raise Refuz(f"„{cale}” nu există")
    itemi: list[dict[str, Any]] = []
    vazute: set[str] = set()
    for nr, rand in enumerate(cale.read_text(encoding="utf-8").splitlines(), 1):
        if not rand.strip():
            continue
        try:
            it = json.loads(rand)
        except json.JSONDecodeError as e:
            raise Refuz(f"„{cale}”, rândul {nr}: nu e JSON ({e.msg})") from e
        if not isinstance(it, dict):
            raise Refuz(f"„{cale}”, rândul {nr}: nu e un obiect JSON")
        verifica_item(it, nr)
        if it["id"] in vazute:
            raise Refuz(f"rândul {nr}: id dublat „{it['id']}”")
        vazute.add(it["id"])
        itemi.append(it)
    if not itemi:
        raise Refuz(f"„{cale}” nu are niciun item")
    return itemi


def verifica_item(it: dict[str, Any], nr: int | str = "?") -> None:
    for camp in ("id", "prompt", "raspuns"):
        if camp not in it or not isinstance(it[camp], str):
            raise Refuz(f"rândul {nr}: itemul nu are câmpul „{camp}” (text)")
    if it["raspuns"] == "":
        raise Refuz(f"rândul {nr} („{it['id']}”): „raspuns” e gol")


def simboluri(tok: Any, it: dict[str, Any]) -> tuple[list[int], list[int]]:
    """(simbolurile promptului, simbolurile răspunsului), codificate separat, răspunsul exact cum e scris."""
    return list(tok.codifica(it["prompt"])), list(tok.codifica(it["raspuns"]))


def ferestre(lungime: int, baza: int, context: int) -> list[tuple[int, list[int]]]:
    """Fereastra glisantă pe un șir de `lungime` simboluri, unde răspunsul începe la `baza`: lista de
    (început s, ținte j notate în fereastra s). Fereastra s primește simbolurile [s, s + context) și prezice
    [s + 1, s + context]. Ferestrele încep la multipli de h = context // 2; ținta j merge în fereastra cu cel mai mic
    s ≥ j − context (cel mai mult context: j − s ≤ context)."""
    h = max(1, context // 2)
    pe_fereastra: dict[int, list[int]] = {}
    for j in range(max(1, baza), lungime):
        s = max(0, -(-(j - context) // h) * h)  # ceil((j − context) / h) · h, nu mai puțin de 0
        pe_fereastra.setdefault(s, []).append(j)
    return sorted(pe_fereastra.items())


def biti_item(model: Any, it: dict[str, Any]) -> tuple[float, int, bool]:
    """(biți pe răspuns, octeți UTF-8 ai răspunsului, a mers pe fereastră glisantă?)."""
    import torch
    import torch.nn.functional as F

    context = int(model.setari["context"])
    q, a = simboluri(model.tok, it)
    if not q:
        raise Refuz(f"„{it['id']}”: promptul nu dă niciun simbol (primul simbol al răspunsului n-ar avea context)")
    octeti = len(it["raspuns"].encode("utf-8"))
    pozitii = bool(getattr(model, "_are_pozitii", lambda: False)())
    model.retea.eval()
    if len(a) <= context:  # (b): ca examen_ec1.biti_raspuns
        ids = (q + a)[-(context + 1):]
        n = len(a)
        x = torch.tensor([ids[:-1]], dtype=torch.long, device=model.dispozitiv)
        y = torch.tensor(ids[1:], dtype=torch.long, device=model.dispozitiv)
        m = model._pozitii("", ids)[:-1].unsqueeze(0).to(model.dispozitiv) if pozitii else None
        with torch.no_grad():
            logits = model.retea(x, m)[0].float()
        nats = F.cross_entropy(logits[-n:], y[-n:], reduction="sum").item()
        return nats / math.log(2), octeti, False
    if pozitii:
        raise Refuz(f"„{it['id']}”: răspunsul are {len(a)} simboluri, peste context ({context}), iar modelul are "
                    "poziții: fereastra glisantă nu e tratată pentru el")
    sir = q[-context:] + a
    baza = len(sir) - len(a)
    nats = 0.0
    with torch.no_grad():
        for s, tinte in ferestre(len(sir), baza, context):
            x = torch.tensor([sir[s: s + context]], dtype=torch.long, device=model.dispozitiv)
            logits = model.retea(x, None)[0].float()
            rand = [j - s - 1 for j in tinte]  # logits[k] prezice sir[s + k + 1]
            y = torch.tensor([sir[j] for j in tinte], dtype=torch.long, device=model.dispozitiv)
            nats += F.cross_entropy(logits[rand], y, reduction="sum").item()
    return nats / math.log(2), octeti, True


def noteaza(model: Any, itemi: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], int]:
    """Rândurile ieșirii, în ordinea itemilor, și câți itemi au mers pe fereastră glisantă."""
    randuri, lungi = [], 0
    for it in itemi:
        b, o, glisanta = biti_item(model, it)
        lungi += glisanta
        randuri.append({"id": it["id"], "biti": round(b, 6), "octeti": o})
    return randuri, lungi


def text_iesire(randuri: list[dict[str, Any]]) -> bytes:
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in randuri).encode("utf-8")


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Biții pe item: {id, biti, octeti} doar pe răspuns (R4, CM-1).")
    p.add_argument("--model", required=True, help="modelul salvat de Kronos (.pt)")
    p.add_argument("--clasa", default="module.model_gpt:ModelGPT", help="clasa modelului (pachet.fisier:Clasa)")
    p.add_argument("--itemi", required=True, help="fișier .jsonl cu câmpurile id, prompt, raspuns")
    p.add_argument("--iesire", required=True, help="fișierul .jsonl scris (lângă el: <iesire>.meta.json)")
    p.add_argument("--dispozitiv", default="", help="ex. cpu")
    p.add_argument("--fire", type=int, default=0, help="pe procesor: cel mult atâtea fire (0 = cât dă PyTorch)")
    a = p.parse_args(argv)

    iesire = Path(a.iesire)
    meta = iesire.with_name(iesire.name + ".meta.json")
    try:
        for f in (iesire, meta):
            if f.exists():
                raise Refuz(f"„{f}” există deja: nu scriu peste")
        itemi = citeste_itemi(a.itemi)  # înainte de a încărca modelul
        import torch

        if a.fire > 0:
            torch.set_num_threads(a.fire)
        sha_model = sha_fisier(Path(a.model))
        model = incarca(Path(a.model), a.clasa, a.dispozitiv)
        randuri, lungi = noteaza(model, itemi)
    except Refuz as e:
        print(f"REFUZ: {e}", file=sys.stderr)
        return 1
    date = text_iesire(randuri)
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_bytes(date)
    biti = sum(r["biti"] for r in randuri)
    octeti = sum(r["octeti"] for r in randuri)
    informatii = {
        "unealta": "biti_pe_item", "versiune": 1, "reguli": REGULI,
        "setari": {"clasa": a.clasa, "context": int(model.setari["context"]), "dispozitiv": a.dispozitiv},
        "model": {"sha256": sha_model, "octeti": Path(a.model).stat().st_size},
        "itemi": {"sha256": sha_fisier(Path(a.itemi)), "cate": len(itemi), "pe_fereastra_glisanta": lungi},
        "iesire": {"sha256": sha_fisier(iesire), "octeti": len(date)},
        "total": {"biti": round(biti, 6), "octeti": octeti, "bpb": round(biti / octeti, 6)},
    }
    meta.write_bytes((json.dumps(informatii, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    print(f"{len(itemi)} itemi ({lungi} pe fereastră glisantă) · bpb pe tot {biti / octeti:.4f}")
    print(f"Rândurile: {iesire} · sumele: {meta}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
