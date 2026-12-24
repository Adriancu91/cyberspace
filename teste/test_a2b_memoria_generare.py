"""S234 (A-2b): unealta „memoria numărată la generare” (unelte/a2b_memoria_generare.py) — tabelul întreg = tabelul S229,
generarea cu λ = 0 = modelul singur, bucata cea mai lungă (hash) = căutarea exactă, repetările, pragul, frâna."""

import numpy as np
import pytest

from unelte import a2_memoria_numarata as a2
from unelte import a2b_memoria_generare as g

V = 1 << a2.V_BITI


def _tabel_din(t, inceputuri, L, bucati=1):
    granite = np.linspace(0, len(t), bucati + 1).astype(int)
    rez = []
    for a, b in zip(granite[:-1], granite[1:]):
        start = max(0, max(int(a), g.MARGINE) - g.ORDIN_MAX)
        rez.append(g.numara_bucata(t[start:b], start, int(a), int(b), inceputuri, L))
    uni = sum(r["uni"] for r in rez)
    perechi = {k: g.uneste([r[f"k{k}"] for r in rez if f"k{k}" in r], felii=3) for k in range(1, g.ORDIN_MAX + 1)}
    return g.Tabel(uni=uni, perechi=perechi)


@pytest.mark.parametrize("bucati", [1, 3], ids=["o_bucata", "trei_bucati"])
def test_tabelul_intreg_da_exact_q_de_la_s229(bucati):
    rng = np.random.default_rng(0)
    t = rng.integers(0, 6, size=900).astype(np.int64)
    L = 40
    inceputuri = np.sort(rng.integers(0, len(t) - L, size=60))
    secv = np.concatenate([t[100:200], rng.integers(0, 6, size=80)])  # văzut + nevăzut
    cer = a2.Cereri([secv], [np.arange(1, len(secv))])
    num = a2.numara(t, 0, 0, len(t), inceputuri, L, cer.pentru_lucrator())
    q_s229 = a2.q_tabel(cer, num, alfa=1.0)
    tab = _tabel_din(t, inceputuri, L, bucati)
    assert np.array_equal(tab.q_pozitii(secv, np.arange(1, len(secv))), q_s229)
    for p in (1, 2, 5, 50, 150, 179):  # q pe tot vocabularul, la simbolul adevărat = același număr
        q = tab.q_dens(secv[:p])
        assert q[secv[p]] == q_s229[p - 1]
        assert abs(q.sum() - 1.0) < 1e-9


def test_ordinul_scurt_c2_foloseste_doar_ultimele_doua():
    t = np.tile(np.array([0, 1, 2, 3, 0, 1, 2, 4], dtype=np.int64), 30)
    tab = _tabel_din(t, np.array([0]), len(t))
    # după (0, 1, 2) urmează 3 sau 4, la fel de des; după (… 3, 0, 1, 2) urmează doar 4 (ordinul 4 știe)
    q4 = tab.q_dens([3, 0, 1, 2])
    q2 = tab.q_dens([3, 0, 1, 2], ordin=2)
    assert q4[4] > 0.9
    assert abs(q2[3] - q2[4]) < 0.05 and q2[4] < 0.55  # aproape la fel (marginile șirului: un număr în minus)


def test_lambda_zero_e_generarea_modelului_singur():
    torch = pytest.importorskip("torch")
    from module.model_trepte import ModelTrepte

    m = ModelTrepte(n_straturi=2, n_capete=2, n_emb=16, context=16, lot=3, dispozitiv="cpu", samanta=7,
                    tokenizer="litere")
    m.vocabular = list("abcdefghijklmnopqrstuvwxyz ")
    m._pregateste_reteaua()
    m.retea.eval()
    inc = np.random.default_rng(3).integers(0, 27, size=(5, 6))
    r, _ = g.genereaza(m, None, inc, 0.0, n=12, lot=2)
    for i in range(len(inc)):
        s = list(inc[i])
        with torch.no_grad():
            for _ in range(12):
                x = torch.tensor([s[-16:]], dtype=torch.long)
                s.append(int(m.retea(x, None)[0, -1].argmax().item()))
        assert list(r[i]) == s[6:]
    # la temperatură: aceeași sămânță → aceleași simboluri; altă sămânță → altele
    a, _ = g.genereaza(m, None, inc, 0.0, n=12, temperatura=0.8, samanta=1)
    b, _ = g.genereaza(m, None, inc, 0.0, n=12, temperatura=0.8, samanta=1, lot=1)
    c, _ = g.genereaza(m, None, inc, 0.0, n=12, temperatura=0.8, samanta=2)
    assert np.array_equal(a, b) and not np.array_equal(a, c)


def _cauta(text, inceputuri, L, raspunsuri, bucati=1):
    cer = g.cereri_hash(raspunsuri)
    granite = np.linspace(0, len(text), bucati + 1).astype(int)
    rez = []
    for a, b in zip(granite[:-1], granite[1:]):
        start = max(0, int(a) - (g.K_HASH - 1))
        rez.append(g.cauta_bucata(text[start:b], start, int(a), int(b), inceputuri, L, cer))
    return g.aduna_cautari(rez)


@pytest.mark.parametrize("bucati", [1, 2], ids=["o_bucata", "doua_bucati"])
def test_bucata_cea_mai_lunga_egala_cu_cautarea_exacta(bucati):
    rng = np.random.default_rng(5)
    text = rng.integers(0, 40, size=4000).astype(np.int64)
    L = 60
    inceputuri = np.array([100, 150, 900, 1500, 1540, 2600, 3000], dtype=np.int64)
    W = np.stack([text[s:s + L] for s in inceputuri])
    rasp = [
        np.concatenate([text[910:944], rng.integers(0, 40, size=20)]),          # 34 dintr-o fereastră
        text[1580:1620].copy(),                                                 # peste granița 1540+60: 20 / 40
        np.concatenate([rng.integers(0, 40, size=10), text[160:180], text[3010:3030]]),  # 20 + 20 din locuri diferite
        rng.integers(0, 40, size=50),                                           # la întâmplare
        text[2000:2040].copy(),                                                 # text nevăzut de nicio fereastră
        np.concatenate([text[120:150], text[150:209]]),                         # 89 peste două ferestre lipite
    ]
    gas = _cauta(text, inceputuri, L, rasp, bucati)
    for r in rasp:
        assert g.cea_mai_lunga(r, gas, inceputuri, L) == g.cea_mai_lunga_exact(r, W)
    assert g.cea_mai_lunga_exact(rasp[0], W) >= 34


def test_repetarile_si_primele_8():
    r = np.array([1, 2, 3, 4] * 3 + [9] * 10)
    assert g.are_repetari(r)
    assert not g.are_repetari(np.array([1, 2, 3, 4, 1, 2, 3, 4, 5, 6, 7, 8, 9]))
    rasp = np.array([[1] * 20, [2] * 20])
    adev = np.array([[1] * 4 + [0] * 16, [2] * 20])
    m = g.masuri(rasp, adev, np.array([13, 5]))
    assert m["a2"] == 1 and m["a1"] == 9 and m["b"] == 2 and m["c"] == 6.0


def test_pragul_pasului_7():
    oprit = {"a1": 9.0, "a2": 30, "b": 10}
    zg = {"a1": 0.5, "a2": 4.0, "b": 2.0}
    assert g.judeca(oprit, {"a1": 11.9, "a2": 40, "b": 14}, zg)["verdict"] == "memoria nu strică"
    assert g.judeca(oprit, {"a1": 13.0, "a2": 40, "b": 10}, zg)["verdict"] == "strică (a1)"
    assert g.judeca(oprit, {"a1": 9.0, "a2": 30, "b": 15}, zg)["verdict"] == "strică (b)"
    # a2 = 0 fără memorie: doar după 2 × zgomotul
    assert g.judeca({"a1": 5.0, "a2": 0, "b": 0}, {"a1": 5.0, "a2": 2, "b": 0}, {"a1": 1, "a2": 1, "b": 1})["a2"] == "ok"
    assert g.judeca({"a1": 5.0, "a2": 0, "b": 0}, {"a1": 5.0, "a2": 3, "b": 0}, {"a1": 1, "a2": 1, "b": 1})["a2"] == "strică"
    # peste o treime, dar sub 2 × zgomotul → nedovedit
    assert g.judeca({"a1": 1.0, "a2": 3, "b": 0}, {"a1": 1.0, "a2": 5, "b": 0}, {"a1": 1, "a2": 2, "b": 1})["a2"] == "nedovedit"


def test_frana_tace_dupa_singura_urmare():
    t = np.tile(np.array([0, 1, 2, 3, 4, 5], dtype=np.int64), 30)
    tab = _tabel_din(t, np.array([0]), len(t))
    assert tab.frana_activa([0, 1, 2, 3, 4], 4, 1)      # după (0,1,2,3) singura urmare e 4, și a venit 4
    assert not tab.frana_activa([0, 1, 2, 3, 5], 4, 1)  # a venit altceva
    assert not tab.frana_activa([1, 2, 3], 4, 1)        # prea scurt


def test_ferestrele_la_pas_egal():
    sec = [np.arange(300), np.arange(500)]
    alese = g.alege_ferestre(sec, 4, lungime=128)
    # 173 + 373 = 546 de începuturi posibile; pasul 546 / 4: 0, 136, 273 (= 100 în al doilea), 409 (= 236)
    assert alese == [(0, 0), (0, 136), (1, 100), (1, 236)]
    inc, adev = g.ferestre_din(sec, alese)
    assert inc.shape == (4, 32) and adev.shape == (4, 96)
    assert np.array_equal(adev[0], np.arange(32, 128))


def test_main_refuza_iesirea_existenta(tmp_path):
    f = tmp_path / "x.json"
    f.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        g.main(["ruleaza", "--model", "m", "--sha", "0", "--sha-kgr", "0", "--pachet", "p", "--sir", "s",
                "--vazute", "1", "--iesire", str(f)])
