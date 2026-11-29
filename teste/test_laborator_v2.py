"""S138 (C-169 piciorul M): `module/model_v2.py` și `unelte/laborator_v2.py` — (a) „ca azi” = pasul S135 (0) identic;
(b) ReLU² și RMSNorm față de formula de mână; (c) fără deplasări → niciun bias; fără γ în straturi → γ doar la norma
finală; (d) gradientul față de diferențe finite la (2) și (3); (e) unealta cap-coadă, ambele probe."""

from __future__ import annotations

import csv
import json

import pytest

torch = pytest.importorskip("torch")

from module.model_trepte import ModelTrepte  # noqa: E402
from module.model_v2 import PROBE, ModelV2, ReLU2, norma_noua  # noqa: E402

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


def test_a_ca_azi_pasul_e_exact_S135_0():
    """Setările „ca azi”: aceleași greutăți la pornire, aceeași pierdere și aceleași greutăți ca ModelTrepte pe 3 pași."""
    zero = _gata(ModelTrepte)
    nou = _gata(ModelV2)
    assert list(zero.retea.state_dict()) == list(nou.retea.state_dict())
    for a, b in zip(zero.retea.state_dict().values(), nou.retea.state_dict().values(), strict=True):
        assert torch.equal(a, b)
    for i in range(3):
        f = _fereastra(3, 17, samanta=i)
        assert nou.pas_optimizator([f], "simboluri")["pierdere"] == zero.pas_optimizator([f], "simboluri")["pierdere"]
    for a, b in zip(zero.retea.parameters(), nou.retea.parameters(), strict=True):
        assert torch.equal(a, b)
    # și cu „da”/„nu” scrise ca text
    text = _gata(ModelV2, deplasari="da", gamma_straturi="da")
    assert text.arhitectura == {"activare": "gelu", "deplasari": True, "norma": "layernorm", "gamma_straturi": True}


def test_b_relu2_si_rms_dupa_formula_de_mana():
    x = torch.tensor([[-2.0, -0.5, 0.0, 0.5, 3.0]])
    assert torch.equal(ReLU2()(x), torch.tensor([[0.0, 0.0, 0.0, 0.25, 9.0]]))
    v = torch.tensor([[3.0, -4.0, 0.0, 0.0]], dtype=torch.float64)  # media pătratelor = 25/4 → rms = 2,5
    rms = norma_noua("rms", 4, cu_gamma=True).double()
    with torch.no_grad():
        rms.weight.copy_(torch.tensor([1.0, 2.0, 1.0, 1.0], dtype=torch.float64))
    numitor = (25.0 / 4 + 1e-5) ** 0.5
    asteptat = torch.tensor([[3.0 / numitor, -8.0 / numitor, 0.0, 0.0]], dtype=torch.float64)
    assert torch.allclose(rms(v), asteptat, rtol=0, atol=1e-12)
    fara = norma_noua("rms", 4, cu_gamma=False).double()
    assert torch.allclose(fara(v), torch.tensor([[3.0, -4.0, 0.0, 0.0]], dtype=torch.float64) / numitor, atol=1e-12)
    # în model: MLP-ul are ReLU², normele sunt RMSNorm cu eps 1e-5
    m = _gata(ModelV2, **PROBE["2"])
    strat = m.retea.straturi[0]
    assert isinstance(strat.mlp[1], ReLU2)
    assert isinstance(strat.ln1, torch.nn.RMSNorm) and strat.ln1.eps == 1e-5 and isinstance(m.retea.ln, torch.nn.RMSNorm)


@pytest.mark.parametrize("proba", ["2", "3"])
def test_c_fara_deplasari_si_gamma(proba):
    m = _gata(ModelV2, **PROBE[proba])
    nume = [n for n, _ in m.retea.named_parameters()]
    assert not any("bias" in n for n in nume)
    for strat in m.retea.straturi:
        assert strat.atentie.in_proj_bias is None and strat.atentie.out_proj.bias is None
        assert strat.mlp[0].bias is None and strat.mlp[2].bias is None
    gamma_straturi = [n for n in nume if n.startswith("straturi.") and (".ln1." in n or ".ln2." in n)]
    if proba == "2":
        assert len(gamma_straturi) == 2 * MIC["n_straturi"]
    else:
        assert gamma_straturi == []
        assert all(s.ln1.weight is None and s.ln2.weight is None for s in m.retea.straturi)
    assert "ln.weight" in nume  # γ la norma finală, înainte de capul legat
    assert m.retea.cap.weight is m.retea.emb_token.weight


@pytest.mark.parametrize("proba", ["2", "3"])
def test_d_gradientul_fata_de_diferente_finite(proba):
    m = _gata(ModelV2, **PROBE[proba])
    r = m.retea.double()
    f = _fereastra(2, 17, samanta=6)

    def pierdere():
        logits = r(f[:, :16])
        return torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), f[:, 1:].reshape(-1))

    r.zero_grad()
    pierdere().backward()
    alese = [(r.straturi[0].atentie.in_proj_weight, (5, 3)), (r.straturi[0].mlp[0].weight, (7, 2)),
             (r.straturi[1].mlp[2].weight, (4, 30)), (r.ln.weight, (9,)), (r.emb_token.weight, (3, 1))]
    if proba == "2":
        alese.append((r.straturi[1].ln2.weight, (11,)))
    h = 1e-6
    for parametru, loc in alese:
        analitic = parametru.grad[loc].item()
        assert analitic != 0.0
        with torch.no_grad():
            vechi = parametru[loc].item()
            parametru[loc] = vechi + h
            sus = pierdere().item()
            parametru[loc] = vechi - h
            jos = pierdere().item()
            parametru[loc] = vechi
        assert analitic == pytest.approx((sus - jos) / (2 * h), rel=1e-4, abs=1e-9)


def test_setari_gresite_refuzate():
    with pytest.raises(ValueError):
        ModelV2(**{**MIC, "activare": "swish"})
    with pytest.raises(ValueError):
        ModelV2(**{**MIC, "norma": "batch"})
    with pytest.raises(ValueError):
        ModelV2(**{**MIC, "deplasari": "poate"})
    with pytest.raises(ValueError):
        ModelV2(**{**MIC, "k_bucata": 2})


@pytest.mark.parametrize("proba", ["2", "3"])
def test_e_unealta_cap_coada(tmp_path, monkeypatch, proba):
    from teste.bucati_mici import scrie_bucati
    from unelte import laborator_trepte as lt
    from unelte import laborator_v2 as lv

    s = scrie_bucati(tmp_path / "date")
    monkeypatch.setattr(lt, "BUCATI", s["director"])
    monkeypatch.setattr(lt, "VALIDARE", s["cale_validare"])
    monkeypatch.setattr(lt, "TOKENIZER", s["cale_tokenizer"])
    iesire = tmp_path / f"S138_{proba}"
    cod = lv.main(["--proba", proba, "--minute", str(6 / 60), "--dispozitiv", "cpu", "--straturi", "2", "--capete", "2",
                   "--n-emb", "64", "--context", "32", "--lot", "4", "--adunare", "1", "--incalzire-minute", "0.01",
                   "--racire-minute", "0.025", "--secunde-intre-randuri", "1", "--rata", "3e-3", "--fara-examene",
                   "--iesire", str(iesire)])
    assert cod == 0
    r = json.loads((iesire / "rezultat.json").read_text(encoding="utf-8"))
    assert r["arhitectura"] == PROBE[proba] and r["setari_model"]["norma"] == "rms" and r["bucla"]["pasi"] > 0
    with (iesire / "progres.csv").open(encoding="utf-8", newline="") as f:
        randuri = list(csv.DictReader(f))
    assert len(randuri) >= 3 and float(randuri[-1]["eroare"]) < float(randuri[0]["eroare"])  # eroarea scade
    assert all(float(x["simboluri_pe_s"]) > 0 for x in randuri)
    assert sorted(p.name for p in iesire.iterdir()) == ["model.pt", "progres.csv", "rezultat.json"]
    with pytest.raises(SystemExit):  # nu scrie peste o ieșire existentă
        lv.main(["--proba", proba, "--dispozitiv", "cpu", "--iesire", str(iesire)])
    # modelul salvat se citește înapoi cu arhitectura lui
    copie = ModelV2(**{**MIC, "tokenizer": "bpe", "cale_tokenizer": s["cale_tokenizer"]})
    copie.incarca(str(iesire / "model.pt"))
    assert copie.arhitectura == PROBE[proba]
    assert copie.biti_pentru("the cat sat on the mat.") > 0
