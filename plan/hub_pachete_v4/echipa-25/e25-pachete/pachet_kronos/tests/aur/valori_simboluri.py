"""Proba de aur a verigii 7 (runda a patra): simbolurile amestecului, cum le face unealta lui Kronos
`unelte/pregateste_amestec_ws.py` (NESCHIMBATĂ, importată: `bucati_intre_texte`, `_porneste`, `_codifica` — ce face
`simboluri_in_paralel`, fără PyTorch, fiindcă `torch.cat` doar pune octeții int16 cap la cap), cu tokenizerul W2 din
fișierul public `integrare/kronos/vectori/mic_f32.kgr` (cheia `tokenizer.bpe`), și numele fișierului din cache
(`amprenta`, `cale_simboluri` din `module/model_continuu.py`, executate din textul fișierului, neschimbate: modulul cere
PyTorch la import). Scrie `simboluri.txt`, pe care îl verifică `tests/simboluri.rs`.

    python3.12 -I valori_simboluri.py <clona cyberspace> <hub> <amestecul „complet” scris de proba_aur_4.py>
"""
import ast
import hashlib
import struct
import sys
from pathlib import Path

KRONOS, HUB, AMESTEC = (Path(a).resolve() for a in sys.argv[1:4])
sys.path.insert(0, str(KRONOS))
from unelte import pregateste_amestec_ws as pa  # noqa: E402


def text_kgr1(cale: Path, cheie: str) -> str:
    """Valoarea text a unei chei din antetul unui fișier KGR1 (ca în `proba/valori_tokenizer.py`)."""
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


# amprenta și cale_simboluri, exact din fișierul lui Kronos
sursa = (KRONOS / "module/model_continuu.py").read_text(encoding="utf-8")
arbore = ast.parse(sursa)
spatiu = {"hashlib": hashlib, "Path": Path}
for nod in arbore.body:
    if isinstance(nod, ast.FunctionDef) and nod.name in ("amprenta", "cale_simboluri"):
        exec(compile(ast.Module([nod], []), "model_continuu.py", "exec"), spatiu)
assert "amprenta" in spatiu and "cale_simboluri" in spatiu

lucru = Path("/tmp/claude-0/lucru7")
lucru.mkdir(parents=True, exist_ok=True)
cale_tok = lucru / "bpe.json"
cale_tok.write_bytes(text_kgr1(HUB / "integrare/kronos/vectori/mic_f32.kgr", "tokenizer.bpe").encode("utf-8"))
pa._porneste(str(cale_tok))

mix = AMESTEC.read_bytes()
multi = ("ăîș 日本 😀 cuvânt <|endoftext|>\nalt text 123 <|endoftext|>" * 40 + "coada fara despartitor ăă").encode()
cazuri = {"complet_linux": mix, "complet_windows": mix.replace(b"\n", b"\r\n"),
          "r_singur": mix[:5000].replace(b"\n", b"\r", 7) + mix[5000:10000], "multiocteti": multi}
randuri = [f"# amestec {len(mix)} {hashlib.sha256(mix).hexdigest()}"]
for caz, b in cazuri.items():
    (lucru / f"{caz}.txt").write_bytes(b)
    text = (lucru / f"{caz}.txt").read_text(encoding="utf-8")
    intreg = pa._codifica(text)
    nume = spatiu["cale_simboluri"](text, str(lucru / "cache"), str(cale_tok)).name
    randuri.append(f"{caz} intreg {hashlib.sha256(intreg).hexdigest()} {nume}")
    for marime in (8_000_000, 997, 50, 1):
        bucati = pa.bucati_intre_texte(text, marime)
        octeti = b"".join(pa._codifica(x) for x in bucati)
        randuri.append(f"{caz} {marime} {len(bucati)} {hashlib.sha256(octeti).hexdigest()} "
                       f"{hashlib.sha256(','.join(str(len(x)) for x in bucati).encode()).hexdigest()} "
                       f"{'egal' if octeti == intreg else 'DIFERIT'}")
    print(randuri[-1], flush=True)
vectori = [b"", b"abc", b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq", b"a" * 1_000_000,
           bytes(range(256)) * 9]
randuri += [f"sha1 {v.hex() if len(v) < 100 else 'mare' + str(len(v)) + '_' + str(v[1])} {hashlib.sha1(v).hexdigest()}"
            for v in vectori]
(Path(__file__).resolve().parent / "simboluri.txt").write_text("\n".join(randuri) + "\n", encoding="utf-8",
                                                               newline="\n")
