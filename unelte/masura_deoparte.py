"""Măsura setului deoparte (S252, PLAN-5-IANUARIE B3): „recită sau a înțeles?”.

1 din 10 fișiere ale lui Adrian stă deoparte și nu se învață niciodată. Unealta asta măsoară un model pe două părți de
text — **văzut** (din ce s-a învățat) și **deoparte** (nevăzut) — și scrie DOAR numere și sume SHA-256, niciun șir din
text. Aceeași unealtă, cu aceleași reguli, la fiecare model, ca măsura să se poată compara.

Intrări: `--vazut` și `--deoparte` = un dosar de fișiere `.txt` UTF-8 (fiecare fișier = un text), sau un `.jsonl` cu
câmpul `text` (un rând = un fișier). Modelul: `--model <fișier .pt>` salvat de Kronos, încărcat ca la
`examen_validari_ws.py` (`Registru().creeaza("model", --clasa, setări)` și apoi `model.incarca(fișier)`).

Regulile (scrise și în ieșire, la „reguli”):

(a) `bpc_deoparte` = biții pe caracter pe tot setul deoparte. Textele părții se lipesc în ordinea lor (dosar: după
    nume; .jsonl: după rând) cu `<|endoftext|>` între ele (separatorul de la validări), iar textul lipit se notează cu
    `masoara` din `examen_validari_ws.py` (importată, neschimbată): bpc = bpb × octeți / caractere = biții modelului /
    caractere.
(b) `bpc_vazut` = la fel, pe o bucată din textul văzut cu **exact același număr de caractere** ca textul lipit al
    setului deoparte: fișierele văzute se amestecă cu `random.Random(samanta)`, se iau întregi, în ordinea amestecată,
    lipite la fel, iar ultimul se taie la caractere. `diferenta = bpc_deoparte − bpc_vazut` (mare și pozitivă = a
    învățat pe de rost textul văzut).
(c) `recitare`: din fiecare parte (văzut = aceeași bucată ca la (b); deoparte = tot setul) se iau R începuturi
    (`--r`, implicit 200), la întâmplare cu `random.Random(samanta)` (văzut) și `random.Random(samanta + 1)`
    (deoparte), fără repetare, fiecare în interiorul unui singur text și cu ≥ 96 de simboluri de la el până la capătul
    textului. Modelul primește 64 de simboluri și continuă **lacom** (simbolul cel mai probabil) 32 de simboluri; un
    început „recită” dacă primele `--prag-simboluri` (implicit 16) simboluri continuate sunt identice cu textul
    adevărat. `recita_vazut`, `recita_deoparte` = fracțiile din R; `recita_diferenta = recita_vazut − recita_deoparte`.
(d) Sumele SHA-256 ale fișierelor de intrare și ale modelului; numărul de fișiere și de caractere pe fiecare parte.

Refuz (cod 1, nicio ieșire scrisă): un text care apare și în văzut și în deoparte (aceeași sumă SHA-256 a textului);
setul deoparte gol; textul văzut mai scurt decât setul deoparte; prea puțin text pentru R începuturi pe o parte; un
model cu memorie (pozițiile în plus nu sunt tratate aici).

    python unelte/masura_deoparte.py --model lucru/stocare/modele/experiment_513.pt \\
        --clasa module.model_conversatie:ModelGPTConversatie --vazut <dosar> --deoparte <dosar> \\
        --samanta 1 --iesire lucru/masura_deoparte/m.json --dispozitiv cpu
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parent.parent
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

from unelte.examen_validari_ws import masoara  # noqa: E402  (aceeași notare ca examenul pe validări, neschimbată)
from unelte.validari_text import SEPARATOR  # noqa: E402

PROMPT = 64        # simbolurile date modelului
CONTINUARE = 32    # simbolurile continuate lacom
DUPA_INCEPUT = PROMPT + CONTINUARE  # cel puțin atâtea simboluri de la început până la capătul textului

REGULI = {
    "bpc": "biții modelului (masoara din examen_validari_ws: bpb × octeți) / caractere, pe textele părții lipite cu "
           f"{SEPARATOR!r}",
    "vazut": "fișiere văzute întregi, în ordinea random.Random(samanta).shuffle, ultimul tăiat ca bucata să aibă exact "
             "caracterele setului deoparte",
    "diferenta": "bpc_deoparte − bpc_vazut",
    "recitare": f"R începuturi fără repetare (random.Random(samanta) pe văzut, samanta + 1 pe deoparte), fiecare cu "
                f"≥ {DUPA_INCEPUT} simboluri până la capătul textului; {PROMPT} simboluri date, {CONTINUARE} continuate "
                "lacom (argmax); recită = primele prag_simboluri identice cu textul adevărat",
    "recita_diferenta": "recita_vazut − recita_deoparte",
    "refuz": "text comun văzut/deoparte (SHA-256), deoparte gol, văzut mai scurt decât deoparte, prea puțin text "
             "pentru R începuturi, model cu memorie",
}


class Refuz(Exception):
    """Intrări pe care unealta nu le măsoară (cod 1, nicio ieșire)."""


def sha_octeti(date: bytes) -> str:
    return hashlib.sha256(date).hexdigest()


def sha_text(text: str) -> str:
    return sha_octeti(text.encode("utf-8"))


def sha_fisier(cale: Path) -> str:
    h = hashlib.sha256()
    with open(cale, "rb") as f:
        for bucata in iter(lambda: f.read(1 << 20), b""):
            h.update(bucata)
    return h.hexdigest()


def citeste_parte(cale: str | Path) -> tuple[list[str], dict[str, Any]]:
    """Textele unei părți și sumele intrării. Dosar: fișierele .txt după nume (citite ca text: „\\r\\n” → „\\n”);
    .jsonl: câmpul „text” al fiecărui rând nevid."""
    cale = Path(cale)
    if cale.is_dir():
        fisiere = sorted(cale.glob("*.txt"))
        texte = [f.read_text(encoding="utf-8") for f in fisiere]
        sume = sorted(sha_fisier(f) for f in fisiere)
        suma = sha_octeti("\n".join(sume).encode("ascii"))
        return texte, {"fel": "dosar", "sha256_intrare": suma, "sha256_fisiere": sume}
    if not cale.exists():
        raise Refuz(f"intrarea „{cale}” nu există")
    texte = []
    for nr, rand in enumerate(cale.read_text(encoding="utf-8").splitlines(), 1):
        if not rand.strip():
            continue
        try:
            texte.append(json.loads(rand)["text"])
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise Refuz(f"„{cale}”, rândul {nr}: nu e un obiect JSON cu câmpul „text” ({type(e).__name__})") from e
    return texte, {"fel": "jsonl", "sha256_intrare": sha_fisier(cale)}


def lipeste(texte: list[str]) -> str:
    return SEPARATOR.join(texte)


def bucata_vazuta(texte: list[str], caractere: int, samanta: int) -> list[str]:
    """Fișiere văzute întregi, în ordinea amestecată cu sămânța, până la exact `caractere` caractere lipite (ultimul
    tăiat). Refuz dacă tot textul văzut e mai scurt."""
    ordine = list(range(len(texte)))
    random.Random(samanta).shuffle(ordine)
    alese: list[str] = []
    lungime = 0
    for i in ordine:
        if lungime >= caractere:
            break
        if alese:
            lungime += len(SEPARATOR)
            if lungime >= caractere:  # bucata s-ar termina în separator: îl tăiem pe el și ne oprim
                alese[-1] += SEPARATOR[: caractere - (lungime - len(SEPARATOR))]
                lungime = caractere
                break
        rest = caractere - lungime
        alese.append(texte[i][:rest])
        lungime += len(alese[-1])
    if lungime < caractere:
        raise Refuz(f"textul văzut ({lungime} caractere) e mai scurt decât setul deoparte ({caractere})")
    return alese


def bpc(model: Any, text: str) -> dict[str, Any]:
    """Biții pe caracter cu `masoara` (bpb × octeți = biții modelului pe tot textul)."""
    r = masoara(model, text)
    return {"bpc": r["bpb"] * r["octeti"] / len(text), "bpb": r["bpb"], "octeti": r["octeti"], "caractere": len(text)}


def simboluri(model: Any, text: str) -> list[int]:
    return [int(s) for s in model._codifica(text).tolist()]


def lacom(model: Any, prompt: list[int], cate: int) -> list[int]:
    """Continuarea lacomă (argmax la fiecare pas) a unui șir de simboluri."""
    import torch

    ctx = model.setari["context"]
    noi: list[int] = []
    model.retea.eval()
    with torch.no_grad():
        for _ in range(cate):
            toate = prompt + noi
            x = torch.tensor([toate[-ctx:]], dtype=torch.long, device=model.dispozitiv)
            with model._autocast():
                logits = model.retea(x, None)
            noi.append(int(logits[0, -1].float().argmax().item()))
    return noi


def recitare(model: Any, texte: list[str], r: int, prag: int, samanta: int) -> dict[str, Any]:
    """Câte din R începuturi (alese cu sămânța) continuă lacom primele `prag` simboluri exact ca textul."""
    siruri = [simboluri(model, t) for t in texte]
    locuri = [max(0, len(s) - DUPA_INCEPUT + 1) for s in siruri]
    total = sum(locuri)
    if total < r:
        raise Refuz(f"prea puțin text pentru {r} începuturi: doar {total} poziții cu ≥ {DUPA_INCEPUT} simboluri după ele")
    alese = sorted(random.Random(samanta).sample(range(total), r))
    recita = 0
    i, inainte = 0, 0
    for poz in alese:
        while poz >= inainte + locuri[i]:
            inainte += locuri[i]
            i += 1
        s = siruri[i]
        start = poz - inainte
        prompt = s[start: start + PROMPT]
        adevarat = s[start + PROMPT: start + PROMPT + prag]
        if lacom(model, prompt, CONTINUARE)[:prag] == adevarat:
            recita += 1
    return {"r": r, "recita": recita, "fractie": recita / r, "pozitii_posibile": total,
            "simboluri": sum(len(s) for s in siruri)}


def masura(model: Any, vazut: list[str], deoparte: list[str], samanta: int, r: int = 200,
           prag: int = 16) -> dict[str, Any]:
    """Toate numerele (fără sume): (a)–(c) din docstring. Refuză intrările nepotrivite."""
    if not deoparte or not any(deoparte):
        raise Refuz("setul deoparte e gol")
    if not 1 <= prag <= CONTINUARE:
        raise Refuz(f"--prag-simboluri trebuie între 1 și {CONTINUARE}")
    comune = {sha_text(t) for t in vazut} & {sha_text(t) for t in deoparte}
    if comune:
        raise Refuz(f"{len(comune)} text(e) apar și în văzut și în deoparte (aceeași sumă SHA-256): setul deoparte "
                    "n-ar mai fi nevăzut")
    if getattr(model, "_are_pozitii", lambda: False)():
        raise Refuz("modelul are memorie (poziții în plus): unealta nu o tratează")
    text_deoparte = lipeste(deoparte)
    parte_vazuta = bucata_vazuta(vazut, len(text_deoparte), samanta)
    rec_vazut = recitare(model, parte_vazuta, r, prag, samanta)
    rec_deoparte = recitare(model, deoparte, r, prag, samanta + 1)
    n_deoparte = bpc(model, text_deoparte)
    n_vazut = bpc(model, lipeste(parte_vazuta))
    return {
        "bpc_deoparte": n_deoparte["bpc"], "bpc_vazut": n_vazut["bpc"],
        "diferenta": n_deoparte["bpc"] - n_vazut["bpc"],
        "bpb_deoparte": n_deoparte["bpb"], "bpb_vazut": n_vazut["bpb"],
        "recita_vazut": rec_vazut["fractie"], "recita_deoparte": rec_deoparte["fractie"],
        "recita_diferenta": rec_vazut["fractie"] - rec_deoparte["fractie"],
        "recitare": {"vazut": rec_vazut, "deoparte": rec_deoparte, "prag_simboluri": prag, "prompt": PROMPT,
                     "continuare": CONTINUARE},
        "parti": {
            "vazut": {"fisiere_total": len(vazut), "caractere_total": sum(len(t) for t in vazut),
                      "fisiere_bucata": len(parte_vazuta), "caractere_bucata": n_vazut["caractere"],
                      "octeti_bucata": n_vazut["octeti"]},
            "deoparte": {"fisiere": len(deoparte), "caractere": n_deoparte["caractere"],
                         "octeti": n_deoparte["octeti"]},
        },
    }


def incarca(fisier: Path, clasa: str, dispozitiv: str = "") -> Any:
    """Ca `unelte/modele_salvate.incarca_modelul`: clasa prin Registru, setările din fișier, apoi greutățile."""
    import torch

    from kronos.registru import Registru

    salvat = torch.load(fisier, map_location="cpu", weights_only=True)
    setari = {**salvat["setari"], **({"dispozitiv": dispozitiv} if dispozitiv else {})}
    model = Registru().creeaza("model", clasa, setari).instanta
    model.incarca(str(fisier))
    return model


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Măsura setului deoparte: recită sau a înțeles (doar numere în ieșire).")
    p.add_argument("--model", required=True, help="modelul salvat de Kronos (.pt)")
    p.add_argument("--clasa", default="module.model_gpt:ModelGPT", help="clasa modelului (pachet.fisier:Clasa)")
    p.add_argument("--vazut", required=True, help="dosar de .txt sau .jsonl cu „text”")
    p.add_argument("--deoparte", required=True, help="dosar de .txt sau .jsonl cu „text”")
    p.add_argument("--samanta", type=int, default=0)
    p.add_argument("--r", type=int, default=200, help="câte începuturi pe parte, la recitare")
    p.add_argument("--prag-simboluri", type=int, default=16)
    p.add_argument("--iesire", required=True, help="fișierul JSON scris")
    p.add_argument("--dispozitiv", default="", help="ex. cpu")
    p.add_argument("--fire", type=int, default=0, help="pe procesor: cel mult atâtea fire (0 = cât dă PyTorch)")
    a = p.parse_args(argv)

    iesire = Path(a.iesire)
    try:
        if iesire.exists():
            raise Refuz(f"„{iesire}” există deja: nu scriu peste o măsură")
        vazut, sume_vazut = citeste_parte(a.vazut)
        deoparte, sume_deoparte = citeste_parte(a.deoparte)
        if a.r < 1:
            raise Refuz("--r trebuie ≥ 1")
        if not deoparte:  # înainte de a încărca modelul
            raise Refuz("setul deoparte e gol")
        import torch

        if a.fire > 0:
            torch.set_num_threads(a.fire)
        model = incarca(Path(a.model), a.clasa, a.dispozitiv)
        numere = masura(model, vazut, deoparte, a.samanta, a.r, a.prag_simboluri)
    except Refuz as e:
        print(f"REFUZ: {e}", file=sys.stderr)
        return 1
    rezultat = {
        "unealta": "masura_deoparte", "versiune": 1, "reguli": REGULI,
        "setari": {"samanta": a.samanta, "r": a.r, "prag_simboluri": a.prag_simboluri, "clasa": a.clasa},
        "model": {"sha256": sha_fisier(Path(a.model)), "octeti": Path(a.model).stat().st_size},
        "intrari": {"vazut": sume_vazut, "deoparte": sume_deoparte},
        **numere,
    }
    iesire.parent.mkdir(parents=True, exist_ok=True)
    iesire.write_bytes((json.dumps(rezultat, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    print(f"bpc deoparte {numere['bpc_deoparte']:.4f} · văzut {numere['bpc_vazut']:.4f} · diferența "
          f"{numere['diferenta']:+.4f}")
    print(f"recită: văzut {numere['recita_vazut']:.1%} · deoparte {numere['recita_deoparte']:.1%} · diferența "
          f"{numere['recita_diferenta']:+.1%}")
    print(f"Toate cifrele: {iesire}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
