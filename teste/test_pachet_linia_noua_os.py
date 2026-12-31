"""S263: `unelte/pachet_linia_noua_os.py` — pachetul liniei noi în forma OS (un dosar, fără subdosare), pe 3 surse
inventate și un model mic (2 × 64); fără date adevărate."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

pytest.importorskip("torch")

from unelte import amestec_linia_noua as al  # noqa: E402
from unelte import pachet_linia_noua_os as pl  # noqa: E402

CTX, K = 8, 4
PASI, ADUNARE, LOT = 20, 2, 10
# (nume, [simboluri pe bucată], treceri, profil): 16×45/12 = 60, 2×1500/12 = 250, 1×1080/12 = 90 → 400
SURSE = [("adrian", [45], 16, "apasat"), ("wikipedia", [900, 600], 2, "uniform"), ("web", [1080], 1, "uniform")]
TOTAL = 45 + 1500 + 1080
MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 64}
TOK = pl.RADACINA / pl.TOKENIZER
SHA_TOK = hashlib.sha256(TOK.read_bytes()).hexdigest()


def _sir(dosar, marimi, samanta):
    dosar.mkdir(parents=True)
    a = np.random.default_rng(samanta).integers(0, 16384, sum(marimi)).astype("<i2")
    bucati, poz = [], 0
    for i, n in enumerate(marimi):
        b = a[poz:poz + n].tobytes()
        (dosar / f"bucata_{i:05d}.bin").write_bytes(b)
        bucati.append({"fisier": f"bucata_{i:05d}.bin", "inceput": poz, "simboluri": n,
                       "sha256": hashlib.sha256(b).hexdigest()})
        poz += n
    (dosar / "index.json").write_text(json.dumps({
        "versiune": 1, "tip": "int16", "ordine_octeti": "little", "simboluri_total": poz, "partial": False,
        "sha256_tot": hashlib.sha256(a.tobytes()).hexdigest(), "tokenizer": {"sha256": SHA_TOK},
        "bucati": bucati}), encoding="utf-8")


@pytest.fixture
def s260b(tmp_path):
    for i, (n, marimi, _, _) in enumerate(SURSE):
        _sir(tmp_path / "sir" / n, marimi, i)
    r = {"pasi": PASI, "adunare": ADUNARE, "lot": LOT, "context": CTX, "k": K, "samanta": 2263,
         "surse": [{"nume": n, "sir": str(tmp_path / "sir" / n), "treceri": t, "profil": p} for n, _, t, p in SURSE]}
    reteta = tmp_path / "r.json"
    reteta.write_text(json.dumps(r), encoding="utf-8")
    al.planifica(reteta, tmp_path / "s260b")
    return tmp_path, reteta, tmp_path / "s260b"


def _fa(tmp_path, reteta, pachet, nume="os", samanta=20261231):
    return pl.fa(pachet, reteta, TOK, samanta, tmp_path / nume, marime=MIC, total=TOTAL, ferestre_sha=None)


def _verifica(pachet_os, reteta, s260b, samanta=20261231):
    return pl.verifica(pachet_os, reteta, TOK, marime=MIC, total=TOTAL, parametri=None, ferestre_sha=None,
                       samanta=samanta, pachet_s260b=s260b)


def test_forma_dosarului_si_verifica(s260b):
    tmp_path, reteta, pachet = s260b
    rez = _fa(tmp_path, reteta, pachet)
    d = tmp_path / "os"
    assert not [p for p in d.iterdir() if p.is_dir()]
    nume = sorted(p.name for p in d.iterdir())
    assert nume == sorted(["FORMAT.md", "SHA256SUMS", "ferestre.bin", "index.json", "reteta.json", "start_f32.kgr",
                           "bucata_00000.bin", "bucata_00001.bin", "bucata_00002.bin", "bucata_00003.bin"])
    assert rez["bucati"] == 4 and rez["legare"]["legat"] + rez["legare"]["copiat"] == 4
    index = json.loads((d / "index.json").read_text(encoding="utf-8"))
    assert [(b["inceput"], b["simboluri"]) for b in index["bucati"]] == [(0, 45), (45, 900), (945, 600), (1545, 1080)]
    assert index["simboluri_total"] == TOTAL and index["partial"] is False and index["tip"] == "int16"
    lipit = b"".join((d / b["fisier"]).read_bytes() for b in index["bucati"])
    assert hashlib.sha256(lipit).hexdigest() == index["sha256_tot"]
    sume = dict(reversed(r.split("  ")) for r in (d / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
    assert sorted(sume) == [n for n in nume if n != "SHA256SUMS"]
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    assert r["sir"] == {"simboluri_total": TOTAL, "sha256_tot": index["sha256_tot"]}
    assert r["start"] == {"init_pe": "cpu", "samanta": 20261231, "de_la_zero": True}
    assert sorted(r["sha256"]) == sorted(n for n in nume if n not in ("SHA256SUMS", "reteta.json"))
    assert rez["parametri"] == pl.parametri_asteptati(2, 64, CTX, 16384)
    assert rez["kronos_setari"] == {"n_straturi": 2, "n_capete": 2, "n_emb": 64, "context": CTX, "dropout": 0.0}
    v = _verifica(d, reteta, pachet)
    assert v["ok"], v["probleme"]
    assert v["ferestre"]["peste_granita_sursei"] == 0 and v["ferestre"]["numar"] == PASI * ADUNARE * LOT
    assert 9.0 <= v["start"]["pierdere_2x_context"] <= 10.5
    assert v["start"]["nefinite"] == 0 and v["chei_diferite_de_S260b"] == []


def test_aceeasi_samanta_acelasi_start(s260b):
    tmp_path, reteta, pachet = s260b
    a = _fa(tmp_path, reteta, pachet, "a")
    b = _fa(tmp_path, reteta, pachet, "b")
    c = _fa(tmp_path, reteta, pachet, "c", samanta=7)
    assert (tmp_path / "a" / "start_f32.kgr").read_bytes() == (tmp_path / "b" / "start_f32.kgr").read_bytes()
    assert a["sha256"]["start_f32.kgr"] == b["sha256"]["start_f32.kgr"] != c["sha256"]["start_f32.kgr"]


def test_refuz_iesire_existenta(s260b):
    tmp_path, reteta, pachet = s260b
    (tmp_path / "os").mkdir()
    with pytest.raises(SystemExit, match="există deja"):
        _fa(tmp_path, reteta, pachet)


def test_refuz_suma_gresita_de_bucata(s260b):
    tmp_path, reteta, pachet = s260b
    f = tmp_path / "sir" / "wikipedia" / "bucata_00001.bin"
    b = bytearray(f.read_bytes())
    b[0] ^= 1
    f.write_bytes(bytes(b))
    with pytest.raises(SystemExit, match="altă sumă"):
        _fa(tmp_path, reteta, pachet)
    assert not (tmp_path / "os").exists()


def test_refuz_granita_diferita(s260b):
    tmp_path, reteta, pachet = s260b
    r = json.loads((pachet / "reteta.json").read_text(encoding="utf-8"))
    r["surse"][1]["inceput"] = 44
    (pachet / "reteta.json").write_text(json.dumps(r), encoding="utf-8")
    sume = (pachet / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    noua = hashlib.sha256((pachet / "reteta.json").read_bytes()).hexdigest()
    (pachet / "SHA256SUMS").write_text("".join((f"{noua}  reteta.json" if r.endswith("reteta.json") else r) + "\n"
                                               for r in sume), encoding="utf-8")
    with pytest.raises(SystemExit, match="graniță diferită"):
        _fa(tmp_path, reteta, pachet)


def test_refuz_pachet_s260b_schimbat(s260b):
    tmp_path, reteta, pachet = s260b
    (pachet / "FORMAT.md").write_text("altceva", encoding="utf-8")
    with pytest.raises(SystemExit, match="FORMAT.md"):
        _fa(tmp_path, reteta, pachet)


def test_verifica_prinde_bucata_stricata_si_subdosar(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    d = tmp_path / "os"
    f = d / "bucata_00002.bin"
    b = bytearray(f.read_bytes())
    f.unlink()  # legătura tare: rupem legătura, ca sursa să rămână neatinsă
    b[3] ^= 1
    f.write_bytes(bytes(b))
    (d / "x").mkdir()
    v = _verifica(d, reteta, pachet)
    assert not v["ok"]
    text = " ".join(v["probleme"])
    assert "subdosare" in text and "bucata_00002.bin" in text and "sha256_tot" in text
