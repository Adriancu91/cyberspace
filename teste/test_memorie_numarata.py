"""S240: piesa „memoria numărată” (module/memorie_numarata.py) — oprită = modelul la bit, numărări cunoscute, sume."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pytest

from module.memorie_numarata import MemorieNumarata, TabelNumarat, scrie_tabel

KGR_MIC = Path(__file__).resolve().parents[1] / "integrare" / "kronos" / "vectori" / "mic_f32.kgr"
SECVENTE = [[5, 7, 9, 5, 7, 11, 5, 7, 9], [7, 9, 5, 3]]


@pytest.fixture
def tabel(tmp_path):
    dosar = tmp_path / "tabel"
    return dosar, scrie_tabel(SECVENTE, dosar)


def test_oprita_implicit_e_modelul_la_bit():
    from module.inferenta_kgr1 import InferentaKGR1

    model = InferentaKGR1(cale=str(KGR_MIC))
    piesa = MemorieNumarata(cale=str(KGR_MIC))
    assert not piesa.pornita and piesa.tabel is None
    s = [1, 2, 3, 40, 500]
    assert piesa.logits(s) == model.logits(s)
    assert piesa.genereaza(s, 5) == model.genereaza(s, 5)
    lp = np.log(np.array([0.5, 0.25, 0.125]))
    assert np.array_equal(piesa.biti_pozitii(lp, np.array([1, 2, 3, 4]), np.array([1, 2, 3])), -lp / math.log(2))
    p = np.full(4, 0.25)
    assert piesa.amesteca(p, [1, 2]) is p


def test_cu_tabel_si_lambda_zero_e_tot_modelul(tabel):
    dosar, suma = tabel
    piesa = MemorieNumarata(cale=str(KGR_MIC), cale_tabel=str(dosar), suma_tabel=suma, lam=0.0)
    oprita = MemorieNumarata(cale=str(KGR_MIC))
    s = [5, 7, 9, 5]
    assert piesa.tabel is not None and not piesa.pornita
    assert piesa.logits(s) == oprita.logits(s) and piesa.genereaza(s, 4) == oprita.genereaza(s, 4)


def test_numarari_cunoscute(tabel):
    dosar, suma = tabel
    t = TabelNumarat(dosar, suma)
    V = 1 << 14
    uni = np.zeros(V)
    for s in SECVENTE:
        for x in s:
            uni[x] += 1
    N = uni.sum()
    q0 = (uni + 1) / (N + V)
    # contextul [7] → 9 (3), 11 (1); [5, 7] → 9 (2), 11 (1); [9, 5, 7] → doar 11 (1)
    ids = np.array([3, 9, 5, 7, 9])
    p = 4
    q1 = (3 + q0[9]) / (4 + 1)          # k = 1, h = [7]: c(7) = 4
    q2 = (2 + q1) / (3 + 1)             # k = 2, h = [5, 7]: c = 3
    q3 = (0 + q2) / (1 + 1)             # k = 3, h = [9, 5, 7]: c = 1, 9 niciodată
    q4 = q3                             # k = 4, h = [3, 9, 5, 7]: nevăzut → q_3
    assert t.q_pozitii(ids, np.array([p]), 1.0, 4)[0] == pytest.approx(q4, rel=1e-12)
    dens = t.q_dens(list(ids[:p]), 1.0, 4)
    assert dens[9] == pytest.approx(q4, rel=1e-12)
    assert dens.sum() == pytest.approx(1.0, abs=1e-12)


def test_la_fel_ca_unealta_S234(tabel):
    """Aceeași matematică, la bit, cu `Tabel` din unelte/a2b_memoria_generare.py (pe același dosar)."""
    from unelte.a2b_memoria_generare import Tabel

    dosar, suma = tabel
    vechi = Tabel(dosar)
    nou = TabelNumarat(dosar, suma)
    rng = np.random.default_rng(240)
    ids = np.concatenate([np.array(SECVENTE[0]), rng.choice([3, 5, 7, 9, 11], 200)])
    poz = np.arange(1, len(ids))
    assert np.array_equal(nou.q_pozitii(ids, poz, 1.0, 4), vechi.q_pozitii(ids, poz, 4))
    assert np.array_equal(nou.q_pozitii(ids, poz, 1.0, 2), vechi.q_pozitii(ids, poz, 2))
    for p in (1, 3, 7, 50, 150):
        assert np.array_equal(nou.q_dens(list(ids[:p]), 1.0, 4), vechi.q_dens(list(ids[:p]), 4))


def test_refuza_suma_gresita(tabel):
    dosar, suma = tabel
    with pytest.raises(ValueError):
        TabelNumarat(dosar, "0" * 64)
    with pytest.raises(ValueError):
        TabelNumarat(dosar, "")
    c = np.load(dosar / "k2_c.npy")
    c[0] += 1
    np.save(dosar / "k2_c.npy", c)  # un fișier schimbat, aceeași sumă cerută
    with pytest.raises(ValueError, match="k2_c"):
        TabelNumarat(dosar, suma)


def test_pornita_cere_tabel_si_amesteca(tabel):
    dosar, suma = tabel
    with pytest.raises(ValueError):
        MemorieNumarata(cale=str(KGR_MIC), lam=0.07)
    piesa = MemorieNumarata(cale=str(KGR_MIC), cale_tabel=str(dosar), suma_tabel=suma, lam=0.07)
    oprita = piesa.cu_lam(0.0)
    assert piesa.pornita and not oprita.pornita and oprita.tabel is piesa.tabel
    s = [5, 7, 9, 5, 7]
    lg = np.array(oprita.logits(s), dtype=np.float64)
    p = np.exp(lg - lg.max())
    p /= p.sum()
    asteptat = np.log(0.93 * p + 0.07 * piesa.q_dens(s))
    assert np.allclose(piesa.logits(s), asteptat, rtol=0, atol=1e-12)
    assert piesa.genereaza(s, 3)[0] == int(np.argmax(asteptat))
    lp = np.log(p[[9, 11]])
    ids = np.array(s + [9])
    b = piesa.biti_pozitii(lp[:1], ids, np.array([5]))
    assert b[0] == pytest.approx(-math.log2(0.93 * p[9] + 0.07 * piesa.q_pozitii(ids, np.array([5]))[0]))
