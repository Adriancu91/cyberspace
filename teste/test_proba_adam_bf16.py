"""S156: rotunjirea bf16 a stărilor lui AdamW se aplică doar stărilor cerute (unelte/proba_adam_bf16.py)."""

import pytest
import torch

from unelte.proba_adam_bf16 import parte_neschimbata, rata_pe_pasi, rotunjeste_starile, verdict


def _optimizator_dupa_un_pas():
    torch.manual_seed(0)
    p = torch.nn.Parameter(torch.randn(257) * 1.2345)
    opt = torch.optim.AdamW([p], lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.1)
    (p.pow(3).sum() * 0.3171).backward()
    opt.step()
    return opt, opt.state[p]


def _e_bf16(t):
    return torch.equal(t, t.to(torch.bfloat16).to(t.dtype))


@pytest.mark.parametrize("care", [(), ("m",), ("v",), ("m", "v")], ids=["niciuna", "m", "v", "m_v"])
def test_rotunjirea_doar_starile_cerute(care):
    opt, stare = _optimizator_dupa_un_pas()
    m0, v0, pas0 = stare["exp_avg"].clone(), stare["exp_avg_sq"].clone(), stare["step"].clone()
    assert not _e_bf16(m0) and not _e_bf16(v0)  # înainte, valori f32 adevărate
    rotunjeste_starile(opt, care)
    assert _e_bf16(stare["exp_avg"]) == ("m" in care)
    assert _e_bf16(stare["exp_avg_sq"]) == ("v" in care)
    if "m" not in care:
        assert torch.equal(stare["exp_avg"], m0)
    if "v" not in care:
        assert torch.equal(stare["exp_avg_sq"], v0)
    assert torch.equal(stare["step"], pas0)
    assert stare["exp_avg"].dtype == torch.float32 and stare["exp_avg_sq"].dtype == torch.float32


def test_stare_necunoscuta_refuzata():
    opt, _ = _optimizator_dupa_un_pas()
    with pytest.raises(ValueError):
        rotunjeste_starile(opt, ("w",))


def test_parte_neschimbata_si_rata():
    a = [torch.tensor([1.0, 2.0, 3.0, 4.0])]
    b = [torch.tensor([1.0, 2.5, 3.0, 4.5])]
    assert parte_neschimbata(a, b) == 0.5
    assert rata_pe_pasi(0, 3000, 150, 750) == pytest.approx(6e-4 / 150)
    assert rata_pe_pasi(1000, 3000, 150, 750) == pytest.approx(6e-4)
    assert rata_pe_pasi(2999, 3000, 150, 750) == pytest.approx(6e-4 / 750)


def test_verdictul_dupa_regula_c176():
    def r(p, v):
        return {"pierdere_ultimii_200": p, "parte_neschimbata": {"3000": {"m": 0.0, "v": v}}}

    rez = {"f": r(5.00, 0.0), "f2": r(5.02, 0.0), "b": r(5.01, 0.9), "m": r(5.015, 0.0)}
    v = verdict(rez)
    assert v["b"]["verdict"] == "închis"  # în zgomot, dar v blocat 90 %
    assert v["m"]["verdict"] == "candidat"
    rez["m"] = r(5.05, 0.0)
    assert verdict(rez)["m"]["verdict"] == "închis"  # ieșit din zgomot
