"""EC-1 (S216, C-205 pasul 2a, 22 dec 2026): examenul conversației în română, scris și fixat ÎNAINTE de orice antrenare
de conversație în OS. Un singur examen, automat, fără alt AI la notare.

Două comenzi:

    python -X utf8 unelte/examen_ec1.py construieste
        → docs/conversatie/ec1/conv_tinut_deoparte.jsonl (1.500 de înregistrări unice din
          lucru/conversatie_chat6/antrenare.jsonl, random.Random(2216): 600 chat_fapt, 300 chat_social, 300 chat_dialog,
          150 chat_calcul, 150 „din text”) și docs/conversatie/ec1/MANIFEST.json (SHA-256 pentru tot ce citește
          examenul, formatul promptului, regula de tăiere). Nu scrie peste fișiere care există.

    python -X utf8 unelte/examen_ec1.py noteaza --model <număr de experiment sau cale .pt> --dispozitiv cpu \
        --iesire <json>
        → N1 `conv_bpb` (principala, mai mic = mai bine): biți pe octet DOAR pe răspunsuri (simbolurile lui
          „ <răspuns>” de după „Răspuns:”, cu întrebarea și replicile de dinainte drept context), pe cele 1.500 și pe
          fiecare categorie; N2 chat /200 (`examen_chat.noteaza`), N3 calcule /200 (`examen_calcule.noteaza`),
          N4 formulări /200 (`examen_formulari.noteaza`), N5 R1 pe setul ascuns de 500
          (`romana_raspunsuri.noteaza`: corect / în temă / limbă curată); plus 20 de răspunsuri din N2 + N4
          (random.Random(2216)) în docs/conversatie/ec1/20_raspunsuri_<model>.md, cu coloana „e bine? (Adrian)” goală.
        Refuză dacă vreo sumă din manifest nu se potrivește (înainte de a încărca modelul).

Uneltele de examen existente și seturile lor sunt doar folosite (importate), neschimbate. Răspunsurile generate: ca
fila Chat (`model.completeaza`, fără întâmplare), tăiate la primul rând nou sau la <|endoftext|>; N2–N4 cu cel mult 80
de simboluri și promptul `intrebarea(...)`, N5 cu 64 și promptul din set — exact ca uneltele lor. Generarea se oprește
când primul rând e complet (`completeaza_rand`): după tăiere, răspunsul e identic cu cel al lui `completeaza`.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

SAMANTA = 2216
SURSA = "lucru/conversatie_chat6/antrenare.jsonl"
DOSAR = "docs/conversatie/ec1"
SET = f"{DOSAR}/conv_tinut_deoparte.jsonl"
MANIFEST = f"{DOSAR}/MANIFEST.json"
COTE = {"chat_fapt": 600, "chat_social": 300, "chat_dialog": 300, "chat_calcul": 150, "text": 150}
EXAMEN_CHAT = "docs/conversatie/examen_chat.json"
EXAMEN_CALCULE = "docs/conversatie/examen_calcule.json"
EXAMEN_FORMULARI = "docs/conversatie/examen_formulari.json"
SET_R1 = "lucru/romana_raspunsuri/ascuns.jsonl"
TOKENIZER = "date/ws/bpe_16384.json"
SIMBOLURI_CHAT = 80
SIMBOLURI_R1 = 64
FORMAT = ("„Întrebare: …⏎Răspuns:” (module.model_conversatie.intrebarea; cu text: „Text: …⏎Întrebare: …⏎Răspuns:”; "
          "la dialog, replicile de dinainte în același format, ca în câmpul „prompt”)")
TAIERE = "răspunsul generat se taie la primul rând nou sau la <|endoftext|> (ca fila Chat: examen_chat.taie)"
N1_REGULA = ("biți pe octet doar pe simbolurile lui „ \" + raspuns.strip()” (codificat separat, ca la antrenare: "
             "model_conversatie.raspunsul), după simbolurile câmpului „prompt”; octeții = UTF-8 al aceluiași șir "
             "(cu spațiul din față); dacă nu încape în context, se taie din stânga promptului")


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        while bucata := f.read(1 << 22):
            h.update(bucata)
    return h.hexdigest()


def citeste_jsonl(cale: Path) -> list[dict[str, Any]]:
    with Path(cale).open(encoding="utf-8") as f:
        return [json.loads(r) for r in f if r.strip()]


# --- setul ținut deoparte și manifestul ---------------------------------------------------------------------------

def alege(randuri: list[str], cote: dict[str, int] = COTE, samanta: int = SAMANTA) -> tuple[list[dict[str, Any]],
                                                                                            dict[str, Any]]:
    """Înregistrările unice (după textul exact al rândului, în ordinea primei apariții), apoi pe fiecare fel câte
    `cote[fel]` alese cu random.Random(samanta) (în ordinea din `cote`); dacă sunt mai puține, toate."""
    vazute: set[str] = set()
    pe_fel: dict[str, list[dict[str, Any]]] = {f: [] for f in cote}
    for r in randuri:
        r = r.strip()
        if not r or r in vazute:
            continue
        vazute.add(r)
        p = json.loads(r)
        if p["fel"] in pe_fel:
            pe_fel[p["fel"]].append(p)
    rng = random.Random(samanta)
    alese: list[dict[str, Any]] = []
    info = {}
    for fel, cate in cote.items():
        lista = pe_fel[fel]
        luate = rng.sample(lista, cate) if len(lista) > cate else list(lista)
        info[fel] = {"unice": len(lista), "cerute": cate, "luate": len(luate)}
        alese.extend(luate)
    return alese, info


def sume_manifest(rad: Path = RADACINA) -> dict[str, dict[str, Any]]:
    return {c: {"sha256": sha256(rad / c), "octeti": (rad / c).stat().st_size}
            for c in (SET, EXAMEN_CHAT, EXAMEN_CALCULE, EXAMEN_FORMULARI, SET_R1, TOKENIZER)}


def verifica_manifest(manifest: dict[str, Any], rad: Path = RADACINA) -> None:
    """Refuză (SystemExit) dacă vreun fișier din manifest are altă sumă SHA-256 sau lipsește."""
    gresite = []
    for cale, d in manifest["fisiere"].items():
        f = rad / cale
        if not f.exists():
            gresite.append(f"{cale}: lipsește")
        elif sha256(f) != d["sha256"]:
            gresite.append(f"{cale}: suma nu se potrivește cu manifestul")
    if gresite:
        raise SystemExit("EC-1 refuză: " + "; ".join(gresite))


def construieste(rad: Path = RADACINA) -> dict[str, Any]:
    set_, manifest = rad / SET, rad / MANIFEST
    for f in (set_, manifest):
        if f.exists():
            raise SystemExit(f"{f} există deja: EC-1 nu se reface.")
    sursa = rad / SURSA
    sha_sursa = sha256(sursa)
    with sursa.open(encoding="utf-8") as f:
        alese, info = alege(f.readlines())
    from module.model_conversatie import intrebarea

    for p in alese:  # promptul din set e exact cel pe care l-ar face fila Chat
        if p["fel"] != "chat_dialog":
            assert p["prompt"] == intrebarea(p["intrebare"], p.get("text", "")), p["id"]
    set_.parent.mkdir(parents=True, exist_ok=True)
    set_.write_bytes("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in alese).encode("utf-8"))
    from module.examen_romana import AMPRENTE  # doar citit: suma setului R1 fixată din S90

    r1_fixat = AMPRENTE.get(SET_R1)
    sume = sume_manifest(rad)
    if r1_fixat and sume[SET_R1]["sha256"] != r1_fixat:
        raise SystemExit(f"{SET_R1}: suma nu e cea din module/examen_romana.py")
    m = {
        "nume": "EC-1", "sarcina": "S216", "scris": time.strftime("%Y-%m-%dT%H:%M"), "samanta": SAMANTA,
        "sursa_setului": {"cale": SURSA, "sha256": sha_sursa, "pe_fel": info,
                          "regula": "rânduri unice după textul exact, random.Random(2216).sample pe fel, în ordinea "
                                    + ", ".join(COTE)},
        "fisiere": sume,
        "r1_suma_din_module_examen_romana": r1_fixat,
        "format_prompt": FORMAT, "regula_taiere": TAIERE, "n1": N1_REGULA,
        "simboluri": {"N2_N4": SIMBOLURI_CHAT, "N5": SIMBOLURI_R1},
        "note": {"N1": "conv_bpb pe cele 1.500 (+ pe fel), mai mic = mai bine",
                 "N2": "examen_chat.noteaza, /200", "N3": "examen_calcule.noteaza, /200",
                 "N4": "examen_formulari.noteaza, /200", "N5": "romana_raspunsuri.noteaza pe 500 (R1)"},
        "nu_intra_in_antrenare": "toate copiile celor 1.500 din conv_tinut_deoparte.jsonl (S217 le scoate)",
    }
    manifest.write_bytes(json.dumps(m, ensure_ascii=False, indent=1).encode("utf-8"))
    return {"set": SET, "inregistrari": len(alese), "pe_fel": info, "manifest": MANIFEST}


# --- N1: biți pe octet doar pe răspunsuri -------------------------------------------------------------------------

def parti(p: dict[str, Any]) -> tuple[str, str]:
    """(contextul, partea notată): promptul întreg (cu replicile de dinainte) și „ <răspuns>”."""
    return p["prompt"], " " + p["raspuns"].strip()


def simboluri_notate(tok: Any, p: dict[str, Any], context: int) -> tuple[list[int], int]:
    """Simbolurile ferestrei (cel mult context + 1, tăiate din stânga) și câte de la coadă sunt ale răspunsului."""
    prompt, raspuns = parti(p)
    a = tok.codifica(raspuns)
    ids = tok.codifica(prompt) + a
    if len(a) > context:
        raise ValueError(f"{p['id']}: răspunsul are {len(a)} simboluri, peste context")
    return ids[-(context + 1):], len(a)


def biti_raspuns(model: Any, p: dict[str, Any]) -> tuple[float, int]:
    import torch
    import torch.nn.functional as F

    ids, n = simboluri_notate(model.tok, p, model.setari["context"])
    x = torch.tensor([ids[:-1]], dtype=torch.long, device=model.dispozitiv)
    y = torch.tensor(ids[1:], dtype=torch.long, device=model.dispozitiv)
    m = model._pozitii("", ids)[:-1].unsqueeze(0).to(model.dispozitiv) if model._are_pozitii() else None
    with torch.no_grad():
        logits = model.retea(x, m)[0].float()
    nats = F.cross_entropy(logits[-n:], y[-n:], reduction="sum").item()
    return nats / math.log(2), len(parti(p)[1].encode("utf-8"))


def conv_bpb(model: Any, perechi: list[dict[str, Any]]) -> dict[str, Any]:
    model.retea.eval()
    pe_fel: dict[str, list[float]] = {}
    for p in perechi:
        b, o = biti_raspuns(model, p)
        s = pe_fel.setdefault(p["fel"], [0.0, 0])
        s[0] += b
        s[1] += o
    biti = sum(v[0] for v in pe_fel.values())
    octeti = sum(v[1] for v in pe_fel.values())
    return {"conv_bpb": biti / octeti, "octeti": octeti, "inregistrari": len(perechi),
            "pe_fel": {f: {"conv_bpb": v[0] / v[1], "octeti": v[1]} for f, v in pe_fel.items()}}


# --- modelul și notele ----------------------------------------------------------------------------------------------

def incarca(model: str, dispozitiv: str) -> tuple[Any, str, Path]:
    """Un număr de experiment (din jurnal, `modele_salvate`) sau un `model.pt` al laboratorului (ModelTrepte)."""
    if model.isdigit():
        from kronos.cai import gaseste_model
        from kronos.jurnal import Jurnal
        from unelte.modele_salvate import fisa_modelului, incarca_modelul

        fisa = fisa_modelului(Jurnal(RADACINA / "lucru"), int(model))
        return incarca_modelul(fisa, dispozitiv), model, Path(gaseste_model(fisa["model_salvat"]))
    from unelte.martori_date import incarca as incarca_pt

    cale = Path(model)
    return incarca_pt(cale, dispozitiv), cale.parent.name, cale


def gata_randul(text: str) -> bool:
    """După tăiere (până la <|endoftext|>, strip, primul rând), simbolurile următoare nu mai schimbă nimic?"""
    return "<|endoftext|>" in text or "\n" in text.lstrip()


def completeaza_rand(model: Any, inceput: str, max_simboluri: int) -> str:
    """Exact bucla lui `ModelGPT.completeaza` (bpe, fără întâmplare), oprită devreme când primul rând e complet:
    tăiat cu `taie`, dă ACELAȘI răspuns ca `taie(model.completeaza(...))` (testul o verifică), doar mai repede."""
    import torch

    if model.tokenizer != "bpe":
        return str(model.completeaza(inceput, max_simboluri))
    model.retea.eval()
    ctx = model.setari["context"]
    simboluri = model.tok.codifica(inceput or " ")
    noi: list[int] = []
    with torch.no_grad():
        for _ in range(max_simboluri):
            toate = simboluri + noi
            idx = torch.tensor([toate[-ctx:]], dtype=torch.long, device=model.dispozitiv)
            m = model._pozitii("", toate)[-ctx:].unsqueeze(0).to(model.dispozitiv) if model._are_pozitii() else None
            noi.append(int(model.retea(idx, m)[0, -1].argmax().item()))
            if gata_randul(model.tok.decodeaza(noi)):
                break
    return model.tok.decodeaza(noi)


def raspunde(model: Any, examen: dict[str, Any], taie: Any) -> dict[str, str]:
    from module.model_conversatie import intrebarea

    return {p["id"]: taie(completeaza_rand(model, intrebarea(p["intrebare"]), SIMBOLURI_CHAT))
            for p in examen["perechi"]}


def tabel_20(model: str, alese: list[dict[str, Any]]) -> str:
    def c(s: Any) -> str:
        return str(s).replace("|", "\\|").replace("\n", " ⏎ ")

    r = [f"# EC-1: 20 de răspunsuri ale modelului {model} (din N2 chat + N4 formulări, random.Random({SAMANTA}))", "",
         "Nota automată e cea a uneltei examenului; coloana „e bine? (Adrian)” e pentru Adrian.", "",
         "| nr | examen | id | întrebare | răspunsul modelului | nota automată | e bine? (Adrian) |",
         "|---|---|---|---|---|---|---|"]
    for i, x in enumerate(alese, 1):
        r.append(f"| {i} | {x['examen']} | {x['id']} | {c(x['intrebare'])} | {c(x['raspuns'])} | "
                 f"{'corect' if x['corect'] else 'greșit'} |  |")
    return "\n".join(r) + "\n"


def noteaza(args: argparse.Namespace) -> dict[str, Any]:
    iesire = Path(args.iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: EC-1 nu se rulează a doua oară pe același fișier.")
    manifest = json.loads((RADACINA / MANIFEST).read_text(encoding="utf-8"))
    verifica_manifest(manifest)
    from unelte import examen_calcule, examen_chat, examen_formulari, romana_raspunsuri

    t0 = time.time()
    model, nume, fisier = incarca(args.model, args.dispozitiv)
    sha_model = sha256(fisier)
    secunde: dict[str, float] = {}
    t = time.time()
    n1 = conv_bpb(model, citeste_jsonl(RADACINA / SET))
    secunde["N1"] = round(time.time() - t, 1)
    print(f"N1 conv_bpb {n1['conv_bpb']:.4f} ({secunde['N1']} s)", flush=True)
    rezultate: dict[str, Any] = {}
    note = {}
    for cheie, unealta, cale in (("N2", examen_chat, EXAMEN_CHAT), ("N3", examen_calcule, EXAMEN_CALCULE),
                                 ("N4", examen_formulari, EXAMEN_FORMULARI)):
        t = time.time()
        examen = json.loads((RADACINA / cale).read_text(encoding="utf-8"))
        rasp = raspunde(model, examen, unealta.taie)
        nota = unealta.noteaza(examen, rasp)
        secunde[cheie] = round(time.time() - t, 1)
        cuv = examen.get("cuvinte_cheie", {})
        rezultate[cheie] = [
            {"examen": cale.split("/")[-1], "id": p["id"], "intrebare": p["intrebare"], "raspuns": rasp[p["id"]],
             "corect": (unealta.corect(p, rasp[p["id"]], cuv) if unealta is not examen_calcule
                        else unealta.corect(p, rasp[p["id"]]))} for p in examen["perechi"]]
        note[cheie] = nota
        print(f"{cheie} {nota['total']}/{nota.get('total_din', 200)} ({secunde[cheie]} s)", flush=True)
    t = time.time()
    perechi_r1 = romana_raspunsuri.citeste(RADACINA / SET_R1)
    rasp_r1 = {p["id"]: completeaza_rand(model, p["prompt"], SIMBOLURI_R1) for p in perechi_r1}
    n5 = romana_raspunsuri.noteaza(perechi_r1, rasp_r1)
    secunde["N5"] = round(time.time() - t, 1)
    print(f"N5 R1 {n5['scor_R1']} ({secunde['N5']} s)", flush=True)
    rng = random.Random(SAMANTA)
    alese = rng.sample(rezultate["N2"] + rezultate["N4"], 20)
    tabel = RADACINA / DOSAR / f"20_raspunsuri_{nume}.md"
    if not tabel.exists():
        tabel.write_bytes(tabel_20(nume, alese).encode("utf-8"))
    verifica_manifest(manifest)  # nimic schimbat în timpul notării
    rez = {
        "model": nume, "fisier_model": str(fisier), "sha256_model_inainte": sha_model,
        "sha256_model_dupa": sha256(fisier), "dispozitiv": args.dispozitiv,
        "manifest_sha256": sha256(RADACINA / MANIFEST),
        "N1": n1, "N2": {k: note["N2"][k] for k in ("a", "b", "total", "total_din", "pe_categorie")},
        "N3": note["N3"], "N4": note["N4"],
        "N5": {k: n5[k] for k in ("toate", "instructiuni", "vechi", "pe_fel", "scor_R1")},
        "secunde": {**secunde, "total": round(time.time() - t0, 1)}, "douazeci": str(tabel.relative_to(RADACINA)),
        "raspunsuri": {"N2": rezultate["N2"], "N3": rezultate["N3"], "N4": rezultate["N4"],
                       "N5": [{"id": x["id"], "raspuns": x["raspuns_model"], "corect": x["corect"],
                               "in_tema": x["in_tema"], "limba_curata": x["limba_curata"]} for x in n5["note"]]},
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
    sub.add_parser("construieste", help="setul ținut deoparte și manifestul")
    n = sub.add_parser("noteaza", help="N1–N5 pe un model")
    n.add_argument("--model", required=True, help="număr de experiment sau cale model.pt")
    n.add_argument("--dispozitiv", default="cpu")
    n.add_argument("--iesire", required=True)
    a = p.parse_args(argv)
    if a.comanda == "construieste":
        print(json.dumps(construieste(), ensure_ascii=False, indent=1))
        return 0
    rez = noteaza(a)
    print(json.dumps({"model": rez["model"], "N1": round(rez["N1"]["conv_bpb"], 4), "N2": rez["N2"]["total"],
                      "N3": rez["N3"]["total"], "N4": rez["N4"]["total"], "N5": rez["N5"]["scor_R1"],
                      "secunde": rez["secunde"]["total"]}, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
