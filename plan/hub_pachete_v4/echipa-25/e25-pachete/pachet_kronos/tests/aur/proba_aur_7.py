"""Proba de aur a verigii 9 (runda a patra): harta surselor W2, cum o face unealta lui Kronos `unelte/harta_surse_w2.py`
(`construieste`, NESCHIMBATĂ, importată; Python 3.12.3 + numpy 2.5.2), pe un W2 în miniatură făcut aici cu uneltele
Kronos: surse de umplutură (ca în `proba_aur_4.py`), amestecul scris de `scrie_amestecul`, simbolurile lui
(`bucati_intre_texte` + `_codifica`, tokenizerul din `mic_f32.kgr`) tăiate în bucăți int16 de 4.000 de simboluri, cu un
`index.json` minim (doar câmpurile pe care le citește harta; scris de acest program, nu de `date_bucati.py`, care cere
PyTorch). Fișierul de numere e cel adevărat, din veriga 4 (dat ca argument).

    python3.12 -I proba_aur_7.py <clona cyberspace> <hub> <fișierul de numere de 260 MB> <dosar de lucru gol>
"""
import hashlib
import json
import os
import random
import shutil
import struct
import sys
from pathlib import Path

KRONOS, HUB, NUMERE, LUCRU = (Path(a).resolve() for a in sys.argv[1:5])
AUR = Path(__file__).resolve().parent / "harta"
sys.path.insert(0, str(KRONOS))
from unelte import harta_surse_w2 as hs  # noqa: E402
from unelte import pregateste_amestec_ws as pa  # noqa: E402

SEP = "<|endoftext|>"
CUVINTE = ["casa", "drum", "apă", "pădure", "școală", "țară", "munte", "râu", "carte", "măr", "stea", "vânt", "lună",
           "日本", "😀", "x = 1", "def f():", "123", "4567"]
SURSE = ["date/tinystories_tot/antrenare.txt", "wikipedia_ro", "fineweb2_ro", "fabule_ro", "wikisource_ro",
         "europarl_en_ro", "tatoeba_en_ro", "cod_stack", "cod_instruct"]


def text_kgr1(cale: Path, cheie: str) -> str:
    b = cale.read_bytes()
    _, n, _ = struct.unpack_from("<IQQ", b, 4)
    p = 24
    for _ in range(n):
        (l,) = struct.unpack_from("<Q", b, p)
        k = b[p + 8:p + 8 + l].decode()
        p += 8 + l
        (f,) = struct.unpack_from("<I", b, p)
        p += 4
        if f == 3:
            (l,) = struct.unpack_from("<Q", b, p)
            v = b[p + 8:p + 8 + l].decode()
            p += 8 + l
            if k == cheie:
                return v
        else:
            p += 8
    raise SystemExit("lipsește " + cheie)


def umplutura(r: random.Random, nume: str, cate: int, nl: str = "\n") -> str:
    texte = []
    for i in range(cate):
        randuri = [f"{nume} {i}.{k}: " + " ".join(r.choice(CUVINTE) for _ in range(r.randint(3, 12)))
                   for k in range(r.randint(1, 4))]
        texte.append(nl.join(randuri))
    return "".join(t + nl + SEP + nl for t in texte)


def surse(caz: str) -> dict[str, bytes]:
    r = random.Random("harta")  # aceeași bază în toate cazurile; cazurile o schimbă doar cum scrie mai jos
    d = {s: umplutura(r, s.split("/")[-1][:6], 500 if s.startswith("date/") else 120).encode() for s in SURSE}
    if caz == "windows":   # cum sunt pe Windows TinyStories (write_text) și, poate, altele
        for s in ("date/tinystories_tot/antrenare.txt", "wikisource_ro"):
            d[s] = d[s].replace(b"\n", b"\r\n")
    if caz == "cr_singur":
        d["fabule_ro"] = d["fabule_ro"].replace(b" ", b"\r", 1)
    if caz == "granita_rupta":  # o sursă care începe cu spații: granița cade în mijlocul simbolului „\n  ”
        d["cod_instruct"] = b"    def f():\n        return 1\n" + d["cod_instruct"]
    return d


def main() -> None:
    if AUR.exists():
        shutil.rmtree(AUR)
    AUR.mkdir(parents=True)
    tok_json = text_kgr1(HUB / "integrare/kronos/vectori/mic_f32.kgr", "tokenizer.bpe").encode("utf-8")
    sume = []
    for caz in ("linux", "windows", "cr_singur", "granita_rupta", "sursa_schimbata"):
        rad = LUCRU / caz
        rad.mkdir(parents=True)
        (AUR / caz).mkdir()
        for s, b in surse(caz).items():
            cale = rad / pa.cale_sursa(s)
            cale.parent.mkdir(parents=True, exist_ok=True)
            cale.write_bytes(b)
            if caz == "linux":  # baza, o singură dată (testul Rust face singur variantele celorlalte cazuri)
                (AUR / "surse").mkdir(exist_ok=True)
                (AUR / "surse" / s.replace("/", "_")).write_bytes(b)
        cale = rad / "date/ws/curat/numere/antrenare.txt"
        cale.parent.mkdir(parents=True, exist_ok=True)
        os.link(NUMERE, cale)
        (rad / "date/ws/bpe_16384.json").write_bytes(tok_json)
        os.chdir(rad)
        pa.scrie_amestecul(Path("date/ws/amestec"))
        if caz == "sursa_schimbata":  # sursa rescrisă DUPĂ amestec (ex. curățată din nou): începutul nu se mai potrivește
            cale = rad / pa.cale_sursa("wikipedia_ro")
            cale.write_bytes(cale.read_bytes().replace(b"wikipe", b"WIKIPE", 1))
        pa._porneste(str(rad / "date/ws/bpe_16384.json"))
        text = (rad / hs.AMESTEC_TXT).read_text(encoding="utf-8")
        octeti = b"".join(pa._codifica(x) for x in pa.bucati_intre_texte(text))
        d = rad / hs.BUCATI
        d.mkdir(parents=True)
        bucati, n = [], len(octeti) // 2
        for k, start in enumerate(range(0, n, 4000)):
            parte = octeti[2 * start: 2 * min(n, start + 4000)]
            (d / f"bucata_{k:05d}.bin").write_bytes(parte)
            bucati.append({"fisier": f"bucata_{k:05d}.bin", "inceput": start, "simboluri": len(parte) // 2})
        index = {"scris_de": "proba_aur_7.py (index minim)", "tip": "int16", "ordine_octeti": "little",
                 "bucati": bucati, "sha256_tot": hashlib.sha256(octeti).hexdigest()}
        (d / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
        shutil.copyfile(d / "index.json", AUR / caz / "index.json")
        shutil.copyfile(rad / hs.INFO, AUR / caz / "info.json")
        harta = hs.construieste(radacina=rad)
        text_harta = json.dumps(harta, ensure_ascii=False, indent=1)
        (AUR / caz / "harta.json").write_text(text_harta, encoding="utf-8", newline="\n")
        amestec = (rad / hs.AMESTEC_TXT).read_bytes()
        sume.append(f"{caz} {len(amestec)} {hashlib.sha256(amestec).hexdigest()} {n} {harta['verificari']['toate_ok']}")
        print(sume[-1], flush=True)
    # sum() pe numere reale (Python 3.12: adunare compensată), pentru testul Rust
    r = random.Random(3)
    randuri = []
    for _ in range(2000):
        v = [r.choice([r.random(), r.random() * 1e-9, -r.random(), 1e16 * r.random(), r.randint(1, 9) / 10])
             for _ in range(r.randint(1, 20))]
        randuri.append(" ".join(repr(x) for x in v) + " = " + repr(sum(v)))
    (AUR / "sume_python.txt").write_text("\n".join(randuri) + "\n", encoding="utf-8", newline="\n")
    (AUR / "cazuri.txt").write_text("\n".join(sume) + "\n", encoding="utf-8", newline="\n")


main()
