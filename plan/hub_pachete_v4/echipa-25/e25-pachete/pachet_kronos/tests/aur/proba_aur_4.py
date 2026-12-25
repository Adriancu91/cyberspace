"""Proba de aur a verigii 5 (runda a patra): rulează `scrie_amestecul` și `inceputul` din unealta lui Kronos
`unelte/pregateste_amestec_ws.py` (din `Adriancu91/cyberspace`, NESCHIMBATĂ, importată) pe surse mici făcute aici,
apoi scrie în `amestec/` ce trebuie să refacă testul Rust `tests/amestec.rs`.

Sursele sunt texte de umplutură generate de acest program (rânduri numerotate cu cuvinte dintr-o listă fixă), nu texte
de antrenare: amestecul doar lipește octeți, conținutul nu contează. Fișierul de numere e cel adevărat, scris de
`scrie_numere` al unealtei (260 MB, doar în dosarul de lucru); în hub se păstrează doar sursele mici și sumele.

    python3.12 -I proba_aur_4.py <dosarul clonei cyberspace> <dosar de lucru gol>
"""
import hashlib
import json
import os
import random
import shutil
import sys
from pathlib import Path

KRONOS = Path(sys.argv[1]).resolve()
LUCRU = Path(sys.argv[2]).resolve()
AUR = Path(__file__).resolve().parent / "amestec"
sys.path.insert(0, str(KRONOS))
from unelte import pregateste_amestec_ws as pa  # noqa: E402

SEP = "<|endoftext|>"
CUVINTE = ["casa", "drum", "apă", "pădure", "școală", "țară", "munte", "râu", "carte", "măr", "stea", "vânt", "lună",
           "zi", "noapte", "pâine", "ușă", "fereastră", "Ștefan", "Țibleș"]


def umplutura(r: random.Random, nume: str, cate: int, sep: bool = True, nl: str = "\n") -> str:
    texte = []
    for i in range(cate):
        randuri = [f"{nume} {i}.{k}: " + " ".join(r.choice(CUVINTE) for _ in range(r.randint(3, 14)))
                   for k in range(r.randint(1, 5))]
        texte.append(nl.join(randuri))
    if sep:
        return "".join(t + nl + SEP + nl for t in texte)
    return nl.join(texte) + nl


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def cazuri() -> dict[str, dict[str, bytes | None]]:
    r = random.Random(2512)
    c: dict[str, dict[str, bytes | None]] = {}
    # 1. toate sursele, mărimi diferite; europarl lipsește; cod_instruct mai mic decât partea lui
    c["complet"] = {
        "date/tinystories_tot/antrenare.txt": umplutura(r, "ts", 120).encode(),
        "wikipedia_ro": umplutura(r, "wiki", 60).encode(),
        "fineweb2_ro": umplutura(r, "web", 80).encode(),
        "fabule_ro": umplutura(r, "fab", 40).encode(),
        "wikisource_ro": umplutura(r, "ws", 30).encode(),
        "europarl_en_ro": None,
        "tatoeba_en_ro": umplutura(r, "tat", 10).encode(),
        "cod_stack": umplutura(r, "cod", 70).encode(),
        "cod_instruct": umplutura(r, "ins", 1).encode(),
    }
    # 2. cazuri rare: TinyStories fără \n și fără despărțitor la capăt; fabule fără despărțitoare (taie la rând);
    #    wikisource cu \r\n; tatoeba gol; europarl se termină cu despărțitor + spații; un text fără niciun \n la început
    ts = umplutura(r, "ts", 30).encode()[:-1] + b" coada fara sfarsit"
    c["rare"] = {
        "date/tinystories_tot/antrenare.txt": ts,
        "wikipedia_ro": umplutura(r, "wiki", 20).encode(),
        "fineweb2_ro": ("x" * 5000).encode() + b"\n" + umplutura(r, "web", 5).encode(),
        "fabule_ro": umplutura(r, "fab", 40, sep=False).encode(),
        "wikisource_ro": umplutura(r, "ws", 30, nl="\r\n").encode(),
        "europarl_en_ro": (umplutura(r, "eu", 2) + SEP + "   ").encode(),
        "tatoeba_en_ro": b"",
        "cod_stack": umplutura(r, "cod", 50).encode(),
        "cod_instruct": None,
    }
    # 3. TinyStories foarte mic: partea numerelor e de câțiva octeți (taie înaintea primului despărțitor: gol)
    c["minuscul"] = {
        "date/tinystories_tot/antrenare.txt": b"o poveste\n" + SEP.encode() + b"\n",
        "wikipedia_ro": umplutura(r, "wiki", 3).encode(),
        "fineweb2_ro": None, "fabule_ro": None, "wikisource_ro": None, "europarl_en_ro": None,
        "tatoeba_en_ro": None, "cod_stack": None, "cod_instruct": None,
    }
    return c


def main() -> None:
    if AUR.exists():
        shutil.rmtree(AUR)
    AUR.mkdir(parents=True)
    numere = None
    sume = []
    for caz, surse in cazuri().items():
        lucru = LUCRU / caz
        lucru.mkdir(parents=True)
        (AUR / caz).mkdir()
        for sursa, date in surse.items():
            if date is None:
                continue
            cale = lucru / pa.cale_sursa(sursa)
            cale.parent.mkdir(parents=True, exist_ok=True)
            cale.write_bytes(date)
            (AUR / caz / (sursa.replace("/", "_"))).write_bytes(date)
        if numere is not None:  # fișierul de numere, scris de unealtă în primul caz, refolosit (e același text)
            cale = lucru / "date/ws/curat/numere/antrenare.txt"
            cale.parent.mkdir(parents=True, exist_ok=True)
            os.link(numere, cale)
        os.chdir(lucru)
        info = pa.scrie_amestecul(Path("date/ws/amestec"))
        if numere is None:
            numere = lucru / "date/ws/curat/numere/antrenare.txt"
        antrenare = (lucru / "date/ws/amestec/antrenare.txt").read_bytes()
        info_json = (lucru / "date/ws/amestec/info.json").read_bytes()
        (AUR / caz / "info.json").write_bytes(info_json)
        sume.append(f"{caz} {len(antrenare)} {sha(antrenare)} {sha(info_json)}")
        print(sume[-1], info["octeti"], flush=True)
    num = numere.read_bytes()
    sume.insert(0, f"# numere {len(num)} {sha(num)}")
    (AUR / "sume.txt").write_text("\n".join(sume) + "\n", encoding="utf-8", newline="\n")

    # `inceputul` pe toate tăieturile unui text mic (marginea lui rfind(..., 0, octeti)), cu și fără despărțitoare
    r = random.Random(7)
    texte = {"cu_sep": umplutura(r, "t", 6).encode(), "fara_sep": umplutura(r, "t", 6, sep=False).encode(),
             "fara_nl": b"abc" * 30}
    randuri = []
    for nume, t in texte.items():
        (AUR / f"inceput_{nume}.txt").write_bytes(t)
        cale = LUCRU / f"inceput_{nume}.txt"
        cale.write_bytes(t)
        for octeti in range(0, len(t) + 3):
            randuri.append(f"{nume} {octeti} {len(pa.inceputul(cale, octeti))}")
    (AUR / "inceputul.txt").write_text("\n".join(randuri) + "\n", encoding="utf-8", newline="\n")

    # round(x, 4) pe rapoarte de întregi (ca parte_reala) și pe câteva egalități exacte
    r = random.Random(11)
    valori = [0.03125, 0.00005, 0.99995, 0.5, 1.0, 0.0, 0.123456789, 1 / 3, 2 / 3, 0.00015, 0.00025, 0.6789500000000001]
    for _ in range(3000):
        b = r.randint(1, 10**12)
        valori.append(r.randint(0, b) / b)
    (AUR / "round.txt").write_text("".join(f"{x!r} {round(x, 4)!r}\n" for x in valori), encoding="utf-8",
                                   newline="\n")


main()
