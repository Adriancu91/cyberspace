"""A-1 (S223, C-210, 24 dec 2026): „fotografia dinainte” — același Kronos cu lista scurtă de pasaje din rezerva de date
pusă înaintea întrebării, fără ea și cu pasaje la întâmplare. Pre-înregistrarea: docs/preinregistrari/2026-12-24_a1_lista_scurta.md.

    python -X utf8 unelte/a1_lista_scurta.py noteaza --model lucru/os/S218_kc1/model.pt --iesire lucru/a1/kc1.json

Trei variante pe întrebările din lucru/a1/intrebari.jsonl (SHA-256 fixată mai jos): (0) fără text (exact EC-1),
(1) cu `lista`, (2) cu `control_intamplare`. Pe fiecare: (a) bpb pe răspuns (`examen_ec1.biti_raspuns`, ca N1) și
(b) cheia în răspunsul generat (`examen_ec1.completeaza_rand`, 80 de simboluri, `examen_chat.taie`,
`romana_raspunsuri.contine`). Forma textului: pasajele în ordine, legate cu „⏎⏎”, întregi cât timp promptul are cel mult
context − 80 de simboluri; primul e obligatoriu (tăiat din dreapta dacă nu încape). Refuză să scrie peste o ieșire.
Materialul de examen nu intră niciodată în antrenare.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

INTREBARI = "lucru/a1/intrebari.jsonl"
SUMA_INTREBARI = "a8fa3addba25ffbebcda499f5a14a3276e52a8bbd57ab4627828bd49fb915780"
REZERVA = 80  # = examen_ec1.SIMBOLURI_CHAT: cât poate genera răspunsul
LEGATURA = "\n\n"
VARIANTE = {"0": None, "1": "lista", "2": "control_intamplare"}
PRAG_BPB = 0.10   # A-1a: scade cu ≥ 10 % față de (0) și de (2)
PRAG_CHEIE = 10.0  # A-1b: ≥ 10 puncte procentuale față de (0) și de (2)
PAZA_N = 20


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def prompt_cu_pasaje(tok: Any, intrebare: str, pasaje: list[str] | None, context: int,
                     rezerva: int = REZERVA) -> tuple[str, dict[str, int]]:
    """Promptul variantei și câte pasaje au încăput / dacă primul a fost tăiat. Fără pasaje: exact EC-1."""
    from module.model_conversatie import intrebarea

    if not pasaje:
        return intrebarea(intrebare), {"pasaje": 0, "taiat": 0}
    limita = context - rezerva

    def lung(text: str) -> int:
        return len(tok.codifica(intrebarea(intrebare, text)))

    luate: list[str] = []
    for p in pasaje:
        incercare = LEGATURA.join(luate + [p.strip()])
        if lung(incercare) <= limita:
            luate.append(p.strip())
        else:
            break
    if luate:
        return intrebarea(intrebare, LEGATURA.join(luate)), {"pasaje": len(luate), "taiat": 0}
    simb = tok.codifica(pasaje[0].strip())  # primul e obligatoriu: îl tai din dreapta
    k = len(simb)
    while k > 0:
        k -= 1
        text = tok.decodeaza(simb[:k]).strip()
        if text and lung(text) <= limita:
            return intrebarea(intrebare, text), {"pasaje": 1, "taiat": 1}
    raise ValueError(f"întrebarea „{intrebare}” nu încape nici fără pasaj în {limita} simboluri")


def are_cheia(raspuns: str, cheie: list[str]) -> bool:
    from unelte.romana_raspunsuri import contine

    return any(contine(raspuns, c) for c in cheie)


def agrega(randuri: list[dict[str, Any]]) -> dict[str, Any]:
    biti = sum(r["biti"] for r in randuri)
    octeti = sum(r["octeti"] for r in randuri)
    chei = sum(1 for r in randuri if r["cheie_gasita"])
    return {"n": len(randuri), "bpb": biti / octeti if octeti else None, "biti": biti, "octeti": octeti,
            "cheie": chei, "cheie_procent": 100.0 * chei / len(randuri) if randuri else None}


def verdict(v: dict[str, dict[str, Any]], paza_ok: bool) -> dict[str, Any]:
    """Pragurile centrului (PROBE-1.md, copiate în coadă la S223), pe un model."""
    b0, b1, b2 = (v[k]["bpb"] for k in "012")
    c0, c1, c2 = (v[k]["cheie_procent"] for k in "012")
    sc0, sc2 = (b0 - b1) / b0, (b2 - b1) / b2
    a = sc0 >= PRAG_BPB and sc2 >= PRAG_BPB
    b = (c1 - c0) >= PRAG_CHEIE and (c1 - c2) >= PRAG_CHEIE
    return {"scadere_bpb_fata_de_0": sc0, "scadere_bpb_fata_de_2": sc2,
            "puncte_cheie_fata_de_0": c1 - c0, "puncte_cheie_fata_de_2": c1 - c2, "paza": paza_ok,
            "A-1a": ("TRECE" if a else "NU TRECE") if paza_ok else "nevalid",
            "A-1b": ("TRECE" if b else "NU TRECE") if paza_ok else "nevalid"}


def citeste_intrebari(rad: Path = RADACINA) -> list[dict[str, Any]]:
    cale = rad / INTREBARI
    if sha256(cale) != SUMA_INTREBARI:
        raise SystemExit(f"{INTREBARI}: suma SHA-256 nu e cea fixată ({SUMA_INTREBARI})")
    with cale.open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


def paza_ec1(intrebari: list[dict[str, Any]], rad: Path = RADACINA) -> dict[str, Any]:
    """Promptul (0) și răspunsul sunt cele din setul EC-1 ținut deoparte, la caracter."""
    from module.model_conversatie import intrebarea
    from unelte import examen_ec1

    ec1 = {p["id"]: p for p in examen_ec1.citeste_jsonl(rad / examen_ec1.SET)}
    lipsa = [q["id"] for q in intrebari if q["id"] not in ec1]
    dif = [q["id"] for q in intrebari if q["id"] in ec1 and (
        ec1[q["id"]]["prompt"] != intrebarea(q["intrebare"]) or ec1[q["id"]]["raspuns"] != q["raspuns"])]
    return {"lipsa_din_ec1": lipsa, "diferite_de_ec1": dif, "ok": not lipsa and not dif}


def noteaza(args: argparse.Namespace) -> dict[str, Any]:
    from unelte import examen_chat, examen_ec1

    iesire = Path(args.iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: A-1 nu se rulează a doua oară pe același fișier.")
    manifest = json.loads((RADACINA / examen_ec1.MANIFEST).read_text(encoding="utf-8"))
    examen_ec1.verifica_manifest(manifest)
    intrebari = citeste_intrebari()
    if args.primele:
        intrebari = intrebari[:args.primele]
    paza = paza_ec1(intrebari)
    t0 = time.time()
    model, nume, fisier = examen_ec1.incarca(args.model, args.dispozitiv)
    sha_inainte = sha256(fisier)
    ctx = model.setari["context"]
    model.retea.eval()
    randuri: dict[str, list[dict[str, Any]]] = {k: [] for k in VARIANTE}
    for i, q in enumerate(intrebari, 1):
        for k, camp in VARIANTE.items():
            prompt, info = prompt_cu_pasaje(model.tok, q["intrebare"], q[camp] if camp else None, ctx)
            biti, octeti = examen_ec1.biti_raspuns(model, {"id": q["id"], "prompt": prompt, "raspuns": q["raspuns"]})
            r = examen_chat.taie(examen_ec1.completeaza_rand(model, prompt, examen_ec1.SIMBOLURI_CHAT))
            randuri[k].append({"id": q["id"], "biti": biti, "octeti": octeti, "raspuns_model": r,
                               "cheie_gasita": are_cheia(r, q["cheie"]), **info,
                               "lista_are_pasajul_bun": q["lista_are_pasajul_bun"]})
        if i % 25 == 0 or i == len(intrebari):
            print(f"{time.strftime('%H:%M:%S')} {i}/{len(intrebari)}", flush=True)
    # paza: (0) refăcut pe primele PAZA_N dă aceiași biți
    refacut = []
    for q, r in zip(intrebari[:PAZA_N], randuri["0"][:PAZA_N]):
        prompt, _ = prompt_cu_pasaje(model.tok, q["intrebare"], None, ctx)
        b, _ = examen_ec1.biti_raspuns(model, {"id": q["id"], "prompt": prompt, "raspuns": q["raspuns"]})
        refacut.append(b == r["biti"])
    sha_dupa = sha256(fisier)
    examen_ec1.verifica_manifest(manifest)
    paza.update({"refacut_0_identic": all(refacut), "refacut_n": len(refacut),
                 "sha256_model_inainte": sha_inainte, "sha256_model_dupa": sha_dupa})
    paza_ok = paza["ok"] and all(refacut) and sha_inainte == sha_dupa
    v = {k: agrega(rs) for k, rs in randuri.items()}
    rez = {
        "model": nume, "fisier_model": str(fisier), "dispozitiv": args.dispozitiv, "context": ctx,
        "intrebari": INTREBARI, "sha256_intrebari": SUMA_INTREBARI, "n": len(intrebari),
        "variante": v,
        "cu_pasajul_bun": {k: agrega([r for r in rs if r["lista_are_pasajul_bun"]]) for k, rs in randuri.items()},
        "fara_pasajul_bun": {k: agrega([r for r in rs if not r["lista_are_pasajul_bun"]]) for k, rs in randuri.items()},
        "pasaje_incapute": {k: {str(n): sum(1 for r in rs if r["pasaje"] == n) for n in range(4)}
                            for k, rs in randuri.items()},
        "primul_taiat": {k: sum(r["taiat"] for r in rs) for k, rs in randuri.items()},
        "paza": paza, "verdict": verdict(v, paza_ok),
        "secunde": round(time.time() - t0, 1), "raspunsuri": randuri,
    }
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_bytes(json.dumps(rez, ensure_ascii=False, indent=1, default=str).encode("utf-8"))
    return rez


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = p.add_subparsers(dest="comanda", required=True)
    n = sub.add_parser("noteaza", help="cele trei variante pe un model")
    n.add_argument("--model", required=True, help="număr de experiment sau cale model.pt")
    n.add_argument("--dispozitiv", default="cpu")
    n.add_argument("--iesire", required=True)
    n.add_argument("--primele", type=int, default=0, help="doar primele N întrebări (probă de fum)")
    a = p.parse_args(argv)
    rez = noteaza(a)
    print(json.dumps({"model": rez["model"], **{f"({k})": {"bpb": round(x["bpb"], 4), "cheie_%": round(
        x["cheie_procent"], 1)} for k, x in rez["variante"].items()}, "verdict": rez["verdict"],
        "secunde": rez["secunde"]}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
