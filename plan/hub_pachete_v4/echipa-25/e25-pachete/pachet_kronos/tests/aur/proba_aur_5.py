"""Proba de aur a verigii 3 (runda a patra): rulează pregătirea TinyStories din unealta lui Kronos
`module/date_tinystories.py` (din `Adriancu91/cyberspace`, NESCHIMBATĂ, importată: clasa `DateTinyStories`, care face
`cerute` și cheamă `pregateste`) pe fișiere mici făcute aici, citite prin adrese `file://` în loc de Hugging Face.

Fișierele NU sunt TinyStories (acelea sunt scrise de un alt AI): sunt texte de umplutură generate de acest program,
în același format (povești despărțite de `<|endoftext|>`), cu cazurile rare: octeți UTF-8 greșiți, spații Unicode la
capete, povești goale, `\\r` în poveste, povești comune între antrenare și validare, o validare scrisă pe Windows
(`\\r\\n`). Ieșirile și parametrii merg în `tinystories/`, pe care le refă testul Rust `tests/tinystories.rs`.

    python3.12 -I proba_aur_5.py <dosarul clonei cyberspace>
"""
import json
import random
import shutil
import sys
from pathlib import Path

KRONOS = Path(sys.argv[1]).resolve()
LUCRU = Path("/tmp/claude-0/lucru5")  # cale fixă: apare în `url_*` din info.json
AUR = Path(__file__).resolve().parent / "tinystories"
sys.path.insert(0, str(KRONOS))
from module import date_tinystories as dt  # noqa: E402

SEP = "<|endoftext|>"
CUVINTE = ["the", "cat", "sun", "big", "red", "ball", "tree", "happy", "ran", "saw", "casă", "măr", "școală", "țară",
           "pâine", "Ștefan", "naïve", "café", "日本", "😀"]
SPATII = ["", " ", "\n", "\u00a0", "\u2003", "\t \n", "\u3000"]


def poveste(r: random.Random, i: int) -> str:
    return f"Story {i}. " + " ".join(r.choice(CUVINTE) for _ in range(r.randint(4, 40))) + "."


def fisier(r: random.Random, povesti: list[str], nl: str = "\n") -> bytes:
    parti = []
    for p in povesti:
        parti.append(r.choice(SPATII) + p + r.choice(SPATII))
    text = (nl + SEP + nl).join(parti) + nl
    return text.encode("utf-8")


def main() -> None:
    for d in (AUR, LUCRU):
        if d.exists():
            shutil.rmtree(d)
        d.mkdir(parents=True)
    r = random.Random(2312)
    comune = [poveste(r, 10_000 + k) for k in range(15)]
    tren = [poveste(r, k) for k in range(500)]
    for k in range(0, 500, 37):
        tren[k] = comune[k % 15]          # povești care apar și în validare
    tren[5] = tren[6]                     # aceeași poveste de două ori în antrenare (rămâne de două ori)
    tren[9] = "   "                       # poveste goală
    tren[11] = "Story with a\r carriage return."
    valid = [poveste(r, 20_000 + k) for k in range(80)]
    valid[3:8] = comune[:5]
    r2 = [poveste(r, 30_000 + k) for k in range(40)] + comune[5:12]
    b_tren = bytearray(fisier(r, tren))
    for poz in (4000, 9000, 17000):       # octeți greșiți: o literă rupt, un octet de continuare singur, 0xff
        b_tren[poz:poz] = b"\xe2\x82"
        b_tren[poz + 500:poz + 500] = b"\x80"
        b_tren[poz + 900:poz + 900] = b"\xff"
    (LUCRU / "tren.txt").write_bytes(bytes(b_tren))
    (LUCRU / "valid.txt").write_bytes(fisier(r, valid))
    (LUCRU / "r2").mkdir()
    (LUCRU / "r2/validare.txt").write_bytes(fisier(r, r2, nl="\r\n"))  # scrisă pe Windows
    for nume in ("tren.txt", "valid.txt"):
        shutil.copyfile(LUCRU / nume, AUR / nume)
    shutil.copyfile(LUCRU / "r2/validare.txt", AUR / "r2_validare.txt")

    url_t, url_v = (LUCRU / "tren.txt").as_uri(), (LUCRU / "valid.txt").as_uri()
    cazuri = {
        "ca_configul": dict(megaocteti=1.0, procent_validare=0.011, validare_din=str(LUCRU / "r2")),
        "bucata": dict(megaocteti=0.03, procent_validare=0.1),
        "decalaje": dict(megaocteti=0.02, procent_validare=0.2, decalaj_antrenare_mo=0.025,
                         decalaj_validare_mo=0.004, fara_povestile_din=[str(LUCRU / "bucata"), str(LUCRU / "nu_exista")]),
    }
    for caz, setari in cazuri.items():
        dosar = LUCRU / caz
        d = dt.DateTinyStories(director=str(dosar), url_antrenare=url_t, url_validare=url_v, **setari)
        (AUR / caz).mkdir()
        for nume in ("antrenare.txt", "validare.txt", "info.json"):
            shutil.copyfile(dosar / nume, AUR / caz / nume)
        print(caz, d.info["povesti_antrenare"], d.info["povesti_validare"], d.info["scoase_din_antrenare"],
              d.info.get("scoase_ca_in_validare"), flush=True)
    (AUR / "cazuri.json").write_text(json.dumps({"url_antrenare": url_t, "url_validare": url_v, "cazuri": cazuri},
                                                ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    # `_povesti_intregi` pe toate lungimile primilor 5.000 de octeți (cu primii octeți greșiți, la 4.000) (tăieturi prin litere de mai mulți octeți)
    randuri = []
    for n in range(0, 5001):
        p = dt._povesti_intregi(bytes(b_tren[:n]))
        randuri.append(f"{n} {len(p)} {sum(len(x.encode()) for x in p)}")
    (AUR / "povesti_intregi.txt").write_text("\n".join(randuri) + "\n", encoding="utf-8", newline="\n")


main()
