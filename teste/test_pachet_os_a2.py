"""S230: `unelte/pachet_os_a2.py reordoneaza` — aceleași ferestre la octet, întâi coada (cele nevăzute), apoi restul
amestecat; aceeași sămânță → același `ferestre.bin`; `verifica` prinde o fereastră schimbată."""

from __future__ import annotations

import json

import numpy as np
import pytest

from unelte import exporta_greutati as eg
from unelte import pachet_os as po
from unelte import pachet_os_a2 as a2

GRUPE = ["en", "wiki", "web", "conversatie"]
PASI, ADUNARE, LOT, CTX, K = 50, 2, 3, 8, 4
N = PASI * ADUNARE * LOT  # 300
PRAG = 210


def _kgr(cale, valoare=0.5):
    chei = {"arhitectura": "gpt", "fel": "F32", "n_straturi": 1, "n_capete": 1, "n_emb": 4, "context": CTX,
            "vocabular": 10, "cap_legat": 1}
    tensori = {"a": np.full((4, 4), valoare, np.float32), "b": np.arange(4, dtype=np.float32)}
    eg.scrie(cale, chei, tensori)


@pytest.fixture
def vechi(tmp_path):
    d = tmp_path / "vechi"
    d.mkdir()
    rng = np.random.default_rng(1)
    # începuturi distincte, ca să se vadă ordinea; grupele: coada are altă compoziție decât capul
    poz = rng.choice(10_000, size=N, replace=False).astype(np.int64)
    gr = rng.integers(0, len(GRUPE), size=N).astype(np.uint8)
    po.scrie_ferestre(d / "ferestre.bin", poz, gr, PASI, ADUNARE, LOT, CTX, K, GRUPE)
    (d / "index.json").write_text('{"sir": 1}', encoding="utf-8")
    (d / "FORMAT.md").write_text("# format\n", encoding="utf-8")
    _kgr(d / "start_f32.kgr", 0.1)
    (d / "reteta.json").write_text(json.dumps({"argumente": {"samanta": 1}, "start": {"vechi": True},
                                               "sha256": {"x": "y"}}), encoding="utf-8")
    _kgr(tmp_path / "noaptea1.kgr", 0.7)
    return tmp_path


def _fa(lume, iesire="nou", samanta=2230, start=True):
    return a2.reordoneaza(lume / "vechi", PRAG, samanta, (lume / "noaptea1.kgr") if start else None, lume / iesire)


def test_ordinea_coada_intai_apoi_restul_amestecat():
    o = a2.ordine_a2(10, 6, 2230)
    assert list(o[:4]) == [6, 7, 8, 9]
    assert sorted(o[4:]) == list(range(6))
    assert list(o) == list(a2.ordine_a2(10, 6, 2230))
    with pytest.raises(ValueError):
        a2.ordine_a2(10, 10, 1)


def test_aceleasi_ferestre_coada_intai(vechi):
    _fa(vechi)
    v = po.citeste_ferestre(vechi / "vechi" / "ferestre.bin")
    f = po.citeste_ferestre(vechi / "nou" / "ferestre.bin")
    for k in ("pasi", "adunare", "lot", "context", "k", "grupe"):
        assert f[k] == v[k]
    perechi = lambda x: sorted(zip(x["inceputuri"].tolist(), x["grupa"].tolist()))  # noqa: E731
    assert perechi(f) == perechi(v)
    m = N - PRAG
    assert np.array_equal(f["inceputuri"][:m], v["inceputuri"][PRAG:])
    assert np.array_equal(f["grupa"][:m], v["grupa"][PRAG:])
    assert not np.array_equal(f["inceputuri"][m:], v["inceputuri"][:PRAG])  # restul chiar e amestecat
    # fiecare fereastră își păstrează grupa
    harta = dict(zip(v["inceputuri"].tolist(), v["grupa"].tolist()))
    assert all(harta[p] == g for p, g in zip(f["inceputuri"].tolist(), f["grupa"].tolist()))


def test_aceeasi_samanta_acelasi_fisier(vechi):
    _fa(vechi, "u1")
    _fa(vechi, "u2")
    _fa(vechi, "u3", samanta=1)
    b1 = (vechi / "u1" / "ferestre.bin").read_bytes()
    assert b1 == (vechi / "u2" / "ferestre.bin").read_bytes()
    assert b1 != (vechi / "u3" / "ferestre.bin").read_bytes()


def test_reteta_start_si_verifica(vechi):
    rez = _fa(vechi)
    r = json.loads((vechi / "nou" / "reteta.json").read_text(encoding="utf-8"))
    assert r["start"]["copiat_neschimbat"] and r["start"]["toti_finiti"] and r["start"]["tensori"] == 2
    assert (vechi / "nou" / "start_f32.kgr").read_bytes() == (vechi / "noaptea1.kgr").read_bytes()
    assert r["ordine"].startswith("A2: întâi 210…299, apoi restul (0…209)")
    assert (vechi / "nou" / "index.json").read_bytes() == (vechi / "vechi" / "index.json").read_bytes()
    assert rez["nevazute_intai"] == N - PRAG
    v = a2.verifica(vechi / "nou", vechi / "vechi", PRAG, 2230, vazute=250)
    assert v["aceeasi_multime"] and v["coada_intai"] and v["ordinea_calculata"]
    assert v["chei_schimbate_reteta"] == ["ordine", "sha256", "start"]
    assert v["start"]["egal_cu_reteta"]
    # pe 300 de ferestre la întâmplare abaterile pe grupe trec de 0,5 puncte: verifica le raportează ca probleme
    assert all("puncte" in p for p in v["probleme"])
    assert a2.verifica(vechi / "nou", vechi / "vechi", PRAG, 2231)["ordinea_calculata"] is False


def test_verifica_prinde_o_fereastra_schimbata(vechi):
    _fa(vechi, start=False)
    f = po.citeste_ferestre(vechi / "nou" / "ferestre.bin")
    poz = f["inceputuri"].copy()
    poz[5] += 1
    po.scrie_ferestre(vechi / "nou" / "ferestre.bin", poz, f["grupa"], PASI, ADUNARE, LOT, CTX, K, GRUPE)
    v = a2.verifica(vechi / "nou", vechi / "vechi", PRAG, 2230)
    assert not v["ok"] and not v["aceeasi_multime"] and not v["coada_intai"] and v["sume"]["ferestre.bin"] is False


def test_start_nefinit_refuzat_si_nu_scrie_peste(vechi):
    _kgr(vechi / "rau.kgr", float("nan"))
    with pytest.raises(SystemExit):
        a2.reordoneaza(vechi / "vechi", PRAG, 2230, vechi / "rau.kgr", vechi / "x")
    assert not (vechi / "x").exists()
    _fa(vechi)
    with pytest.raises(SystemExit):
        _fa(vechi)


def test_linia_de_comanda(vechi, capsys):
    cod = a2.main(["reordoneaza", "--din-pachet", str(vechi / "vechi"), "--prag", str(PRAG), "--samanta", "2230",
                   "--iesire", str(vechi / "cli")])
    assert cod == 0
    assert json.loads(capsys.readouterr().out)["ferestre"] == N
    cod = a2.main(["verifica", "--pachet", str(vechi / "cli"), "--din-pachet", str(vechi / "vechi"),
                   "--prag", str(PRAG), "--samanta", "2230"])
    assert cod in (0, 1)
    assert json.loads(capsys.readouterr().out)["ordinea_calculata"] is True
