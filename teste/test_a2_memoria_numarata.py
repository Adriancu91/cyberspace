"""S229: unealta „memoria numărată la ieșire” (unelte/a2_memoria_numarata.py) — numărările, coborârea, amestecul."""

from collections import Counter

import numpy as np
import pytest

from unelte import a2_memoria_numarata as a2


def _numarare_de_mana(t, inceputuri, L, k, om=None):
    """(context, simbol) → de câte ori, pe ferestre (o fereastră = t[s … s+L−1]); cu `om`: perechile neatinse, o dată."""
    c = Counter()
    for s in inceputuri:
        for p in range(s + k, min(s + L, len(t))):
            c[(tuple(t[p - k:p]), int(t[p]))] += 1
    return c


def _cer(secv):
    return a2.Cereri([np.asarray(secv)], [np.arange(1, len(secv))])


def test_chei_context_si_hash():
    t = np.array([5, 7, 9, 11], dtype=np.int64)
    k = a2.chei_context(t, np.array([3]), 2)
    assert k[0] == 9 | (7 << a2.V_BITI)
    h1 = a2.hash_context(np.arange(30), np.array([20]))
    h2 = a2.hash_context(np.arange(30) + 0, np.array([20]))
    h3 = a2.hash_context(np.arange(30)[::-1].copy(), np.array([20]))
    assert h1[0] == h2[0] and h1[0] != h3[0]


@pytest.mark.parametrize("bucati", [1, 3], ids=["o_bucata", "trei_bucati"])
def test_numararea_egala_cu_cea_de_mana(bucati):
    rng = np.random.default_rng(0)
    t = rng.integers(0, 6, size=900).astype(np.int64)  # vocabular mic: multe repetiții
    L = 40
    inceputuri = np.sort(rng.integers(0, len(t) - L, size=60))
    secv = t[100:300].copy()  # textul notat = o bucată din șir (deci contexte văzute)
    cer = _cer(secv)
    granite = np.linspace(0, len(t), bucati + 1).astype(int)
    rez = []
    for a, b in zip(granite[:-1], granite[1:]):
        start = max(0, a - a2.VAZUT_LUNG - 1)
        rez.append(a2.numara(t[start:b], start, int(a), int(b), inceputuri, L, cer.pentru_lucrator()))
    num = a2.aduna([r for r in rez if r])
    for k in range(1, a2.ORDIN_MAX + 1):
        mana = _numarare_de_mana(t, inceputuri, L, k)
        # perechile cerute: fiecare număr = cel numărat de mână (pozițiile p ≥ 13 ale șirului)
        for i, ch in enumerate(cer.ctx[k]):
            ctx = tuple(int((ch >> (a2.V_BITI * (j - 1))) & ((1 << a2.V_BITI) - 1)) for j in range(k, 0, -1))
            asteptat = sum(v for (c, w), v in mana.items() if c == ctx)
            # pozițiile p < 13 nu se numără (margine): scădem ce cade acolo
            margine = sum(1 for s in inceputuri for p in range(s + k, min(s + L, 13)) if tuple(t[p - k:p]) == ctx)
            assert num[f"ctx{k}"][i] == asteptat - margine
        for i, pk in enumerate(cer.per[k]):
            ci, w = divmod(int(pk), 1 << a2.V_BITI)
            ch = cer.ctx[k][ci]
            ctx = tuple(int((ch >> (a2.V_BITI * (j - 1))) & ((1 << a2.V_BITI) - 1)) for j in range(k, 0, -1))
            margine = sum(1 for s in inceputuri for p in range(s + k, min(s + L, 13))
                          if tuple(t[p - k:p]) == ctx and t[p] == w)
            assert num[f"per{k}"][i] == mana[(ctx, w)] - margine


def test_text_mic_cu_numarari_cunoscute():
    # șirul „0 1 2 0 1 2 …”, o singură fereastră peste tot: după (1) urmează mereu 2
    t = np.tile(np.array([0, 1, 2], dtype=np.int64), 40)
    cer = _cer(np.array([0, 1, 2, 0, 1, 2]))
    num = a2.numara(t, 0, 0, len(t), np.array([0]), len(t), cer.pentru_lucrator())
    i = int(np.searchsorted(cer.ctx[1], 1))
    assert cer.ctx[1][i] == 1
    total_1 = num["ctx1"][i]
    assert total_1 == sum(1 for p in range(13, len(t)) if t[p - 1] == 1)
    j = int(np.searchsorted(cer.per[1], i * (1 << a2.V_BITI) + 2))
    assert num["per1"][j] == total_1
    q = a2.q_tabel(cer, num, alfa=1.0)
    # simbolul 2 după 1 (poziția 2): aproape sigur
    assert q[1] > 0.95


def test_q_e_o_distributie_intreaga():
    """Suma lui q(w | context) pe tot vocabularul e 1: notăm același context urmat de fiecare simbol posibil."""
    rng = np.random.default_rng(1)
    t = rng.integers(0, 8, size=400).astype(np.int64)
    V = 1 << a2.V_BITI
    prefix = [3, 1, 4, 1, 5]
    secvente = [np.array(prefix + [w], dtype=np.int64) for w in range(V)]
    cer = a2.Cereri(secvente, [np.array([len(prefix)])] * V)
    num = a2.numara(t, 0, 0, len(t), np.arange(0, 360, 7), 40, cer.pentru_lucrator())
    for alfa in (1.0, 16.0):
        assert abs(a2.q_tabel(cer, num, alfa).sum() - 1.0) < 1e-9


def test_lambda_zero_e_modelul_la_bit():
    lp = np.log(np.array([0.5, 0.25, 0.125, 1e-6]))
    q = np.array([0.9, 0.9, 0.9, 0.9])
    assert np.array_equal(a2.biti_amestec(lp, q, 0.0), -lp / np.log(2))
    b = a2.biti_amestec(lp, q, 0.5)
    assert np.allclose(b, -np.log2(0.5 * np.exp(lp) + 0.45))


def test_t2_numara_doar_textul_neatins_o_data():
    t = np.tile(np.array([0, 1, 2, 3], dtype=np.int64), 50)  # 200 simboluri
    L = 30
    inceputuri = np.array([20])  # atinge doar 20 … 49
    om = np.zeros(len(t), dtype=bool)
    om[100:200] = True  # doar 100 … 199 e „scris de oameni”
    cer = _cer(np.array([0, 1, 2, 3, 0, 1]))
    num = a2.numara(t, 0, 0, len(t), inceputuri, L, cer.pentru_lucrator(), om)
    i = int(np.searchsorted(cer.ctx[1], 1))
    # T1: contextul (1) în fereastra 20 … 49, cu urmașul înăuntru
    assert num["ctx1"][i] == sum(1 for p in range(21, 50) if t[p - 1] == 1)
    # T2: perechile cu ambele simboluri în 100 … 199 (neatinse), o dată fiecare
    assert num["ctx2_1"][i] == sum(1 for p in range(101, 200) if t[p - 1] == 1)
    assert num["uni2_N"] == 100


def test_fel_simbol():
    tok = ["", " Ion", " a", "m", "ers", " 12", ".", " El"]
    ids = np.array([2, 1, 2, 3, 4, 5, 6, 7])
    assert a2.fel_simbol(tok, ids, 1) == "nume"        # „ a Ion”: literă mare în mijlocul propoziției
    assert a2.fel_simbol(tok, ids, 2) == "inceput"
    assert a2.fel_simbol(tok, ids, 3) == "continuare"
    assert a2.fel_simbol(tok, ids, 5) == "cifre"
    assert a2.fel_simbol(tok, ids, 6) == "altele"
    assert a2.fel_simbol(tok, ids, 7) == "inceput"     # după punct: început de propoziție, nu nume


def test_main_refuza_iesirea_existenta(tmp_path):
    f = tmp_path / "x.json"
    f.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        a2.main(["ruleaza", "--model", "m", "--sha", "0", "--pachet", "p", "--sir", "s", "--vazute", "1",
                 "--iesire", str(f)])
