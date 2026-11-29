"""S144 (C-169 piciorul II): `module/model_q8.py` și `unelte/laborator_q8.py` — (a) treapta 0 = pasul S135 (0) identic;
(b) înmulțirea imitată = înmulțirea pe întregi bit cu bit; (c) scările și rotunjirea pe un exemplu de mână; (d) la
Q2/Q3 dX/dW = înmulțirea rotunjită scrisă direct; (e) unealta cap-coadă, toate trei treptele; plus: aceleași loturi ca
bucla de azi, rata după pași, programul din progresul lui (0)."""

from __future__ import annotations

import csv
import json

import pytest

torch = pytest.importorskip("torch")

from module.model_q8 import (  # noqa: E402
    ModelQ8, _BlocQ8, inmultire_q8, liniar_q8, produs_intregi, rotunjeste,
)
from module.model_trepte import ModelTrepte  # noqa: E402

MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 16, "context": 16, "lot": 3, "dispozitiv": "cpu", "samanta": 7,
       "tokenizer": "litere", "abatere_incorporari": 0.02}
LITERE = list("abcdefghijklmnopqrstuvwxyz ")


def _gata(clasa, **setari):
    m = clasa(**{**MIC, **setari})
    m.vocabular = list(LITERE)
    m._pregateste_reteaua()
    return m


def _fereastra(lot: int, lungime: int, samanta: int = 0) -> torch.Tensor:
    g = torch.Generator().manual_seed(samanta)
    return torch.randint(len(LITERE), (lot, lungime), generator=g)


def _ref_int64(qa: torch.Tensor, qb: torch.Tensor) -> torch.Tensor:
    return qa.to(torch.int64) @ qb.to(torch.int64)


# --- (a) treapta 0 = azi ------------------------------------------------------------------------

def test_a_treapta_0_pasul_e_exact_S135_0():
    zero = _gata(ModelTrepte)
    nou = _gata(ModelQ8)
    assert list(zero.retea.state_dict()) == list(nou.retea.state_dict())
    for a, b in zip(zero.retea.state_dict().values(), nou.retea.state_dict().values(), strict=True):
        assert torch.equal(a, b)
    for i in range(3):
        f = _fereastra(3, 17, samanta=i)
        assert nou.pas_optimizator([f], "simboluri")["pierdere"] == zero.pas_optimizator([f], "simboluri")["pierdere"]
    for a, b in zip(zero.retea.parameters(), nou.retea.parameters(), strict=True):
        assert torch.equal(a, b)


def test_a_trecerea_scrisa_de_mana_e_cea_a_atentiei_de_azi():
    """Fără rotunjire, trecerea proprie (qkv → SDPA cu masca de azi → proiecție → MLP) = `nn.MultiheadAttention`."""
    torch.manual_seed(3)
    bloc = _BlocQ8(16, 2, 16, 0.0, treapta=1)
    x = torch.randn(2, 11, 16)
    azi = _BlocQ8.__mro__[1].forward(bloc, x)
    bloc.fara_rotunjire = True
    assert torch.allclose(bloc(x), azi, rtol=0, atol=1e-6)


# --- (b) produsul întreg bit cu bit ------------------------------------------------------------

@pytest.mark.parametrize("forma", [(32, 768, 2304), (20, 3072, 24), (17, 40, 8), (5, 7, 3)],
                         ids=["qkv", "mlp_jos_K3072", "mic", "forma_ciudata"])
@pytest.mark.parametrize("metoda", ["auto", "f32"])
def test_b_produsul_intreg_e_exact(forma, metoda):
    m, k, n = forma
    g = torch.Generator().manual_seed(m * k + n)
    qa = torch.randint(-127, 128, (m, k), generator=g).float()
    qb = torch.randint(-127, 128, (k, n), generator=g).float()
    qa[0, :] = 127.0  # valori la ±127 (cel mai rău caz pentru sumă)
    qb[:, 0] = 127.0
    qa[1, :] = -127.0
    p = produs_intregi(qa, qb, metoda)
    assert p.dtype == torch.int32
    assert torch.equal(p.to(torch.int64), _ref_int64(qa, qb))
    assert int(p[0, 0]) == 127 * 127 * k


def test_b_int_mm_si_f32_dau_acelasi_rezultat():
    g = torch.Generator().manual_seed(1)
    qa = torch.randint(-127, 128, (64, 3072), generator=g).float()
    qb = torch.randint(-127, 128, (3072, 32), generator=g).float()
    assert torch.equal(produs_intregi(qa, qb, "int_mm"), produs_intregi(qa, qb, "f32"))


def test_b_inmultirea_imitata_e_produsul_intreg_rescalat():
    g = torch.Generator().manual_seed(2)
    x = torch.randn(40, 3072, generator=g, dtype=torch.float64)
    w = torch.randn(24, 3072, generator=g, dtype=torch.float64)
    y = inmultire_q8(x, w.t(), 1, 0, torch.float64)
    qx, sx = rotunjeste(x, 1)
    qw, sw = rotunjeste(w, 1)
    asteptat = _ref_int64(qx, qw.t()).double() * sx.double() * sw.t().double()
    assert torch.equal(y, asteptat)
    # și cât de aproape e de înmulțirea adevărată (doar ca să știm că nu e greșită de tot)
    adevarat = x @ w.t()
    assert float((y - adevarat).norm() / adevarat.norm()) < 0.03


# --- (c) scările și rotunjirea de mână ---------------------------------------------------------

def test_c_scarile_si_rotunjirea_de_mana():
    x = torch.tensor([[127.0, 2.5, 3.5, -0.5, -1.5, 0.4],  # s = 1: la egalitate spre par (2,5 → 2; 3,5 → 4; −0,5 → 0)
                      [0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # rând numai cu zero: s = 1, q = 0 (fără împărțire la zero)
                      [-2.54, 1.27, 0.0, 0.01, 0.0, 0.0]])  # s = 0,02: q = −127, 63,5 → 64 (par), 0, 0,5 → 0
    q, s = rotunjeste(x, 1)
    assert torch.equal(s.squeeze(1), torch.stack([torch.tensor(1.0), torch.tensor(1.0), torch.tensor(2.54) / 127]))
    assert q[0].tolist() == [127.0, 2.0, 4.0, -0.0, -2.0, 0.0]
    assert q[1].tolist() == [0.0] * 6
    assert q[2, 0] == -127.0 and q[2, 1] == torch.round(torch.tensor(1.27) / s[2, 0]) and q[2, 3] == 0.0
    assert not torch.isnan(q).any()
    # pe coloane (dim 0): o scară pe fiecare coloană
    qc, sc = rotunjeste(torch.tensor([[1.0, -4.0], [-2.0, 2.0]]), 0)
    assert sc.shape == (1, 2) and sc[0].tolist() == pytest.approx([2.0 / 127, 4.0 / 127], rel=1e-6)
    assert qc.tolist() == [[64.0, -127.0], [-127.0, 64.0]]  # 63,5 → 64 (par)
    assert q.abs().max() <= 127


# --- (d) gradientele Q1/Q2/Q3 față de formula scrisă direct ------------------------------------

def _formula(q_a, s_a, q_b, s_b):
    return _ref_int64(q_a, q_b).double() * s_a.double() * s_b.double()


@pytest.mark.parametrize("treapta", [1, 2, 3])
def test_d_gradientele_dupa_treapta(treapta):
    g = torch.Generator().manual_seed(10 + treapta)
    x = torch.randn(4, 5, 16, generator=g, dtype=torch.float64, requires_grad=True)  # 20 de simboluri
    w = torch.randn(24, 16, generator=g, dtype=torch.float64, requires_grad=True)
    b = torch.randn(24, generator=g, dtype=torch.float64, requires_grad=True)
    gy = torch.randn(4, 5, 24, generator=g, dtype=torch.float64)
    y = liniar_q8(x, w, b, treapta)
    y.backward(gy)
    x2, g2 = x.detach().reshape(20, 16), gy.reshape(20, 24)
    wd = w.detach()
    # înainte (la toate treptele): Y = round(X)·round(W)ᵀ, X pe simbol, W pe ieșire
    qx, sx = rotunjeste(x2, 1)
    qw, sw = rotunjeste(wd, 1)
    assert torch.equal(y.detach().reshape(20, 24), (_formula(qx, sx, qw.t(), sw.t()) + b.detach()))
    # dX
    if treapta >= 2:
        qg, sg = rotunjeste(g2, 1)
        qwc, swc = rotunjeste(wd, 0)
        assert torch.equal(x.grad.reshape(20, 16), _formula(qg, sg, qwc, swc))
    else:
        assert torch.equal(x.grad.reshape(20, 16), g2 @ wd)
    # dW
    if treapta >= 3:
        qgc, sgc = rotunjeste(g2, 0)  # pe coloana lui dY (peste simboluri)
        qxc, sxc = rotunjeste(x2, 0)  # pe coloana lui X
        assert torch.equal(w.grad, _formula(qgc.t(), sgc.t(), qxc, sxc))
    else:
        assert torch.equal(w.grad, g2.t() @ x2)
    assert torch.equal(b.grad, g2.sum(0))


@pytest.mark.parametrize("treapta", [1, 2, 3])
def test_d_modelul_invata_si_rotunjeste_doar_straturile(treapta, monkeypatch):
    import module.model_q8 as mq

    chemari = []
    original = mq._LiniarQ8.forward

    def numara(ctx, x, w, *rest):
        chemari.append(tuple(w.shape))
        return original(ctx, x, w, *rest)

    monkeypatch.setattr(mq._LiniarQ8, "forward", staticmethod(numara))
    m = _gata(ModelQ8, treapta_q8=treapta)
    f = _fereastra(3, 17, samanta=1)
    inainte = m.pas_optimizator([f], "simboluri")["pierdere"]
    # 4 înmulțiri × 2 straturi: qkv (48×16), proiecția (16×16), MLP sus (64×16), MLP jos (16×64); capul legat NU
    assert sorted(chemari) == sorted([(48, 16), (16, 16), (64, 16), (16, 64)] * 2)
    for _ in range(30):
        dupa = m.pas_optimizator([f], "simboluri", rata=3e-3)["pierdere"]
    assert dupa < inainte


def test_setari_gresite_refuzate():
    for rau in ({"treapta_q8": 4}, {"treapta_q8": True}, {"metoda_produs": "int4"}, {"k_bucata": 2}):
        with pytest.raises(ValueError):
            ModelQ8(**{**MIC, **rau})
    with pytest.raises(ValueError):
        liniar_q8(torch.zeros(2, 4), torch.zeros(3, 4), None, 0)


# --- bucla după pași ---------------------------------------------------------------------------

def test_bucla_pasi_trage_aceleasi_loturi_ca_bucla_de_azi(monkeypatch):
    sir = torch.randint(len(LITERE), (500,), generator=torch.Generator().manual_seed(4))
    vazute: dict[str, list] = {"azi": [], "q8": []}

    def inregistreaza(cheie):
        def pas(self, loturi, faza, rata=None):
            vazute[cheie].append([t.clone() for t in loturi])
            return {"pierdere": 1.0, "norma_gradient": 0.0}
        return pas

    azi = _gata(ModelTrepte, adunare_loturi=2, pasi_max=6)
    monkeypatch.setattr(ModelTrepte, "pas_optimizator", inregistreaza("azi"))
    azi.bucla(sir, 1e9, samanta_loturi=1163)
    q8 = _gata(ModelQ8, adunare_loturi=2, treapta_q8=3)
    monkeypatch.setattr(ModelQ8, "pas_optimizator", inregistreaza("q8"))
    r = q8.bucla_pasi(sir, 6, 2, 4, samanta_loturi=1163)
    assert r["pasi"] == 6 and r["simboluri_vazute"] == 6 * 2 * 3 * 16
    assert len(vazute["azi"]) == len(vazute["q8"]) == 6
    for a, b in zip(vazute["azi"], vazute["q8"], strict=True):
        assert all(torch.equal(x, y) for x, y in zip(a, b, strict=True))


def test_rata_dupa_pas():
    r = [ModelQ8.rata_dupa_pas(p, 6e-4, 10, 2, 6) for p in range(11)]
    assert r[0] == 0.0 and r[1] == pytest.approx(3e-4) and r[2] == r[5] == r[6] == pytest.approx(6e-4)
    assert r[8] == pytest.approx(3e-4) and r[10] == 0.0


def test_programul_din_progresul_bazei(tmp_path):
    from unelte.laborator_q8 import pasi_la_secunda, programul_bazei

    cale = tmp_path / "progres.csv"
    with cale.open("w", encoding="utf-8", newline="") as f:
        s = csv.DictWriter(f, fieldnames=["secunde", "pasi"])
        s.writeheader()
        for sec, pasi in [(60.7, 48), (121.0, 96), (180.0, 143), (2640.5, 2101), (2700.9, 2149), (3600.0, 2865)]:
            s.writerow({"secunde": sec, "pasi": pasi})
    assert programul_bazei(cale) == {"incalzire_pasi": 143, "racire_de_la": 2148}
    with cale.open(encoding="utf-8", newline="") as f:
        assert pasi_la_secunda(list(csv.DictReader(f)), 30.0) == round(48 * 30 / 60.7)


# --- (e) unealta cap-coadă ---------------------------------------------------------------------

@pytest.mark.parametrize("treapta", [1, 2, 3])
def test_e_unealta_cap_coada(tmp_path, monkeypatch, treapta):
    from teste.bucati_mici import scrie_bucati
    from unelte import laborator_q8 as lq
    from unelte import laborator_trepte as lt

    s = scrie_bucati(tmp_path / "date")
    monkeypatch.setattr(lt, "BUCATI", s["director"])
    monkeypatch.setattr(lt, "VALIDARE", s["cale_validare"])
    monkeypatch.setattr(lt, "TOKENIZER", s["cale_tokenizer"])
    iesire = tmp_path / f"S144_Q{treapta}"
    cod = lq.main(["--treapta", str(treapta), "--pasi", "40", "--incalzire-pasi", "4", "--racire-de-la", "30",
                   "--dispozitiv", "cpu", "--straturi", "2", "--capete", "2", "--n-emb", "64", "--context", "32",
                   "--lot", "4", "--adunare", "1", "--secunde-intre-randuri", "0", "--rata", "3e-3",
                   "--taiere-la-fiecare", "10", "--fara-examene", "--validare-mica", "2000", "--iesire", str(iesire)])
    assert cod == 0
    r = json.loads((iesire / "rezultat.json").read_text(encoding="utf-8"))
    assert r["treapta"] == treapta and r["setari_model"]["treapta_q8"] == treapta and r["bucla"]["pasi"] == 40
    assert r["program_rata"] == {"incalzire_pasi": 4, "racire_de_la": 30}
    assert [t["pas"] for t in r["taiere_qkv1"]] == [1, 11, 21, 31]
    assert all(0 < t["taiate_x"] <= 1 and 0 < t["taiate_w"] <= 1 for t in r["taiere_qkv1"])
    assert r["validare_mica"]["biti_pe_octet"] > 0
    with (iesire / "progres.csv").open(encoding="utf-8", newline="") as f:
        randuri = list(csv.DictReader(f))
    assert len(randuri) == 40 and int(randuri[-1]["pasi"]) == 40
    primele = sum(float(x["eroare"]) for x in randuri[:5]) / 5
    ultimele = sum(float(x["eroare"]) for x in randuri[-5:]) / 5
    assert ultimele < primele  # eroarea scade
    assert sorted(p.name for p in iesire.iterdir()) == ["model.pt", "progres.csv", "rezultat.json"]
    with pytest.raises(SystemExit):  # nu scrie peste o ieșire existentă
        lq.main(["--treapta", str(treapta), "--dispozitiv", "cpu", "--iesire", str(iesire)])
    copie = ModelQ8(**{**MIC, "tokenizer": "bpe", "cale_tokenizer": s["cale_tokenizer"]})
    copie.incarca(str(iesire / "model.pt"))
    assert copie.treapta == treapta
    assert copie.biti_pentru("the cat sat on the mat.") > 0
