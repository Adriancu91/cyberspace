"""S219: `unelte/pachet_os_amestec.py` — șirul unic din două șiruri pe bucăți (hard link, aceleași nume și sume),
ferestrele unui pachet vechi cu exact p % mutate în ultima sursă, startul copiat doar dacă are aceeași formă."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

pytest.importorskip("torch")

from unelte import date_bucati as db  # noqa: E402
from unelte import exporta_greutati as eg  # noqa: E402
from unelte import pachet_os as po  # noqa: E402
from unelte import pachet_os_amestec as pa  # noqa: E402

CTX, K = 8, 4


def _sir(dosar, simboluri, marime):
    dosar.mkdir(parents=True)
    a = np.asarray(simboluri, dtype="<i2")
    bucati, tot = [], hashlib.sha256()
    for i in range(0, len(a), marime):
        b = a[i:i + marime].tobytes()
        (dosar / f"bucata_{i // marime:05d}.bin").write_bytes(b)
        bucati.append({"fisier": f"bucata_{i // marime:05d}.bin", "inceput": i, "simboluri": len(b) // 2,
                       "sha256": hashlib.sha256(b).hexdigest()})
        tot.update(b)
    (dosar / "index.json").write_text(json.dumps({
        "versiune": 1, "tip": "int16", "ordine_octeti": "little", "marime_bucata": marime, "simboluri_total": len(a),
        "simboluri_sursa": len(a), "partial": False, "sha256_tot": tot.hexdigest(), "tokenizer": None,
        "bucati": bucati}), encoding="utf-8")


def _kgr(cale, n_emb=4, fara=None):
    chei = {"arhitectura": "kronos_gpt", "fel": "f32", "n_straturi": 1, "n_capete": 1, "n_emb": n_emb, "context": CTX,
            "vocabular": 10, "cap_legat": 1, "kronos.setari": "{}", "kronos.vocabular": "[]", "kronos.ordine": "[]"}
    tensori = {"emb_token.weight": np.zeros((10, n_emb), np.float32), "ln.weight": np.ones(n_emb, np.float32)}
    if fara:
        tensori.pop(fara)
    eg.scrie(cale, chei, tensori)


@pytest.fixture
def lume(tmp_path):
    _sir(tmp_path / "a", np.arange(1000) % 300, 300)  # 4 bucăți, ultima de 100
    _sir(tmp_path / "b", 1000 + np.arange(200), 300)  # 1 bucată, tot bucata_00000.bin
    vechi = tmp_path / "vechi"
    vechi.mkdir()
    pasi, adunare, lot = 50, 2, 3
    n = pasi * adunare * lot
    rng = np.random.default_rng(0)
    poz = rng.integers(0, 1000 - CTX - K + 1, n).astype(np.int64)
    gr = rng.integers(0, 2, n).astype(np.uint8)
    po.scrie_ferestre(vechi / "ferestre.bin", poz, gr, pasi, adunare, lot, CTX, K, ["x", "y"])
    (vechi / "reteta.json").write_text(json.dumps({"argumente": {"samanta": 1}, "ferestre": {"pasi": pasi}}),
                                       encoding="utf-8")
    _kgr(vechi / "start_f32.kgr")
    return tmp_path


def test_sirul_unic_pastreaza_numele_si_sumele(lume):
    ix = pa.leaga_sir([lume / "a", lume / "b"], lume / "sir")
    assert [b["fisier"] for b in ix["bucati"]] == [f"bucata_{i:05d}.bin" for i in range(5)]
    assert ix["simboluri_total"] == 1200
    assert [s["inceput"] for s in ix["sursa"]["surse"]] == [0, 1000]
    assert db.verifica(lume / "sir")["ok"]
    a = json.loads((lume / "a" / "index.json").read_text(encoding="utf-8"))
    assert [b["sha256"] for b in ix["bucati"][:4]] == [b["sha256"] for b in a["bucati"]]
    with pytest.raises(SystemExit):
        pa.leaga_sir([lume / "a", lume / "b"], lume / "sir")


def test_pachetul_muta_exact_procentul_si_lasa_restul(lume):
    pa.leaga_sir([lume / "a", lume / "b"], lume / "sir")
    sha_vechi = hashlib.sha256((lume / "vechi" / "ferestre.bin").read_bytes()).hexdigest()
    rez = pa.pachet(lume / "vechi", lume / "sir", 10, 2219, lume / "vechi" / "start_f32.kgr", lume / "nou")
    assert rez["mutate"] == 30 and rez["pe_grupe"]["conversatie"] == 30
    v = pa.verifica(lume / "nou", lume / "vechi", lume / "sir")
    assert v["ok"], v["probleme"]
    assert v["procent"] == 10.0 and v["w2_la_fel_ca_vechiul"]
    f = po.citeste_ferestre(lume / "nou" / "ferestre.bin")
    c = f["inceputuri"][f["grupa"] == 2]
    assert c.min() >= 1000 and c.max() + CTX + K <= 1200
    assert hashlib.sha256((lume / "vechi" / "ferestre.bin").read_bytes()).hexdigest() == sha_vechi
    # aceeași sămânță → același pachet
    pa.pachet(lume / "vechi", lume / "sir", 10, 2219, None, lume / "nou2")
    assert (lume / "nou" / "ferestre.bin").read_bytes() == (lume / "nou2" / "ferestre.bin").read_bytes()


def test_startul_cu_alta_forma_e_refuzat(lume):
    pa.leaga_sir([lume / "a", lume / "b"], lume / "sir")
    _kgr(lume / "alt.kgr", n_emb=6)
    with pytest.raises(SystemExit, match="forma"):
        pa.pachet(lume / "vechi", lume / "sir", 10, 2219, lume / "alt.kgr", lume / "nou")
    assert not (lume / "nou").exists()
    _kgr(lume / "lipsa.kgr", fara="ln.weight")
    with pytest.raises(SystemExit, match="lipsesc"):
        pa.pachet(lume / "vechi", lume / "sir", 10, 2219, lume / "lipsa.kgr", lume / "nou")
