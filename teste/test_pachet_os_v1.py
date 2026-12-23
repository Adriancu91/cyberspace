"""S225: `unelte/pachet_os_v1.py fara-surse` — ferestrele care ating sursele scoase sunt înlocuite cu ferestre din
sursele țintă (ponderi = simbolurile lor), celelalte rămân la poziție; aceeași sămânță → același `ferestre.bin`."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

pytest.importorskip("torch")

from unelte import pachet_os as po  # noqa: E402
from unelte import pachet_os_amestec as pa  # noqa: E402
from unelte import pachet_os_v1 as v1  # noqa: E402

CTX, K = 8, 4
LUNG = CTX + K
GRUPE = ["en", "wiki", "web", "ro_alt", "conversatie"]
# sursele W2 de probă: (nume, început, sfârșit, grupa)
SURSE = [("date/tinystories_x/antrenare.txt", 0, 3000, "en"), ("wikipedia_ro", 3000, 5000, "wiki"),
         ("fabule_ro", 5000, 6000, "ro_alt"), ("fineweb2_ro", 6000, 10000, "web")]
W2, CONV = 10000, 2000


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
    return tot.hexdigest()


@pytest.fixture
def lume(tmp_path):
    sha_w2 = _sir(tmp_path / "w2", np.arange(W2) % 300, 3000)
    _sir(tmp_path / "conv", 1000 + np.arange(CONV) % 300, 3000)
    pa.leaga_sir([tmp_path / "w2", tmp_path / "conv"], tmp_path / "sir")
    harta = {"simboluri_total": W2, "bucati": {"sha256_tot": sha_w2},
             "surse": [{"sursa": n, "simbol_inceput": lo, "simbol_sfarsit": hi} for n, lo, hi, _ in SURSE],
             "grupe": {}}
    for n, lo, hi, g in SURSE:
        harta["grupe"].setdefault(g, {"surse": []})["surse"].append(n)
    (tmp_path / "harta.json").write_text(json.dumps(harta), encoding="utf-8")

    vechi = tmp_path / "vechi"
    vechi.mkdir()
    pasi, adunare, lot = 200, 2, 5
    n = pasi * adunare * lot
    rng = np.random.default_rng(0)
    poz = np.empty(n, np.int64)
    gr = np.empty(n, np.uint8)
    for i in range(n):
        j = int(rng.integers(0, len(SURSE) + 1))
        if j == len(SURSE):
            poz[i], gr[i] = rng.integers(W2, W2 + CONV - LUNG + 1), GRUPE.index("conversatie")
        else:
            _, lo, hi, g = SURSE[j]
            poz[i], gr[i] = rng.integers(lo, hi - LUNG + 1), GRUPE.index(g)
    # o fereastră la marginea sursei scoase (începe în wiki, se termină în fabule) și una la începutul ei
    poz[0], gr[0] = 5000 - 3, GRUPE.index("wiki")
    poz[1], gr[1] = 3000 - 5, GRUPE.index("en")
    po.scrie_ferestre(vechi / "ferestre.bin", poz, gr, pasi, adunare, lot, CTX, K, GRUPE)
    (vechi / "reteta.json").write_text(json.dumps({"argumente": {"samanta": 1}, "amestec": {"text": "vechi"},
                                                   "ferestre": {"pasi": pasi}}), encoding="utf-8")
    return tmp_path


def _fa(lume, iesire="nou", samanta=2225):
    return v1.fara_surse(lume / "vechi", lume / "sir", lume / "harta.json", ["tinystories", "fabule_ro"],
                         ["wikipedia_ro", "fineweb2_ro"], samanta, None, lume / iesire)


def test_ferestrele_scoase_dispar_si_celelalte_raman_la_pozitie(lume):
    rez = _fa(lume)
    v = po.citeste_ferestre(lume / "vechi" / "ferestre.bin")
    f = po.citeste_ferestre(lume / "nou" / "ferestre.bin")
    assert f["grupe"] == GRUPE and all(f[k] == v[k] for k in ("pasi", "adunare", "lot", "context", "k"))
    scoase, _ = v1.ating(v["inceputuri"], LUNG, [("t", 0, 3000), ("f", 5000, 6000)])
    assert rez["scoase"] == int(scoase.sum()) > 0
    assert np.array_equal(f["inceputuri"][~scoase], v["inceputuri"][~scoase])
    assert np.array_equal(f["grupa"][~scoase], v["grupa"][~scoase])
    ating_nou, _ = v1.ating(f["inceputuri"], LUNG, [("t", 0, 3000), ("f", 5000, 6000)])
    assert not ating_nou.any()
    assert int((f["grupa"] == GRUPE.index("en")).sum()) == 0
    assert int((f["grupa"] == GRUPE.index("ro_alt")).sum()) == 0
    assert int((f["grupa"] == GRUPE.index("conversatie")).sum()) == int((v["grupa"] == GRUPE.index("conversatie")).sum())
    rap = v1.verifica(lume / "nou", lume / "vechi", lume / "sir", lume / "harta.json")
    assert rap["ok"], rap["probleme"]
    reteta = json.loads((lume / "nou" / "reteta.json").read_text(encoding="utf-8"))
    assert reteta["amestec"] == v1.AMESTEC_V1 and reteta["amestec_inainte_de_v1"] == {"text": "vechi"}


def test_fereastra_la_marginea_sursei_scoase_e_si_ea_inlocuita(lume):
    rez = _fa(lume)
    f = po.citeste_ferestre(lume / "nou" / "ferestre.bin")
    assert rez["la_margine"] >= 2
    for i in (0, 1):
        p, g = int(f["inceputuri"][i]), GRUPE[int(f["grupa"][i])]
        assert (g == "wiki" and 3000 <= p and p + LUNG <= 5000) or (g == "web" and 6000 <= p and p + LUNG <= 10000)


def test_aceeasi_samanta_acelasi_fisier_alta_samanta_alt_fisier(lume):
    _fa(lume, "a")
    _fa(lume, "b")
    _fa(lume, "c", samanta=1)
    citeste = lambda d: (lume / d / "ferestre.bin").read_bytes()  # noqa: E731
    assert citeste("a") == citeste("b") != citeste("c")
    with pytest.raises(SystemExit):
        _fa(lume, "a")


def test_ponderile_ies_aproape_de_simbolurile_surselor(lume):
    v = po.citeste_ferestre(lume / "vechi" / "ferestre.bin")
    scoase = np.ones(200_000, dtype=bool)
    poz, gr, cate = v1.inlocuieste(np.zeros(200_000, np.int64), np.zeros(200_000, np.uint8), scoase, LUNG,
                                   [("wiki", 3000, 5000, 1), ("web", 6000, 10000, 2)], 7)
    assert abs(cate[0] / sum(cate) - 2000 / 6000) < 0.005
    assert ((gr == 1) == ((poz >= 3000) & (poz + LUNG <= 5000))).all()
    assert ((gr == 2) == ((poz >= 6000) & (poz + LUNG <= 10000))).all()
    assert v["lot"] == 5


def test_verifica_prinde_o_fereastra_mutata(lume):
    _fa(lume)
    f = po.citeste_ferestre(lume / "nou" / "ferestre.bin")
    poz = f["inceputuri"].copy()
    poz[0] = 100  # în TinyStories
    po.scrie_ferestre(lume / "nou" / "ferestre.bin", poz, f["grupa"], f["pasi"], f["adunare"], f["lot"], CTX, K,
                      f["grupe"])
    rap = v1.verifica(lume / "nou", lume / "vechi", lume / "sir", lume / "harta.json")
    assert not rap["ok"] and rap["ating_scoasele"] == 1


def test_numele_sursei_trebuie_sa_fie_unic():
    harta = {"surse": [{"sursa": "wikipedia_ro"}, {"sursa": "wikisource_ro"}]}
    assert v1.gaseste_sursa(harta, "wikipedia_ro")["sursa"] == "wikipedia_ro"
    with pytest.raises(SystemExit):
        v1.gaseste_sursa(harta, "wiki")
