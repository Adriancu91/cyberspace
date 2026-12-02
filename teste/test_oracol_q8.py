"""S144 B: unealta oracolului Q8 (`unelte/oracol_q8.py`) — rețeaua Q8 copiată dintr-un `_GPT` și SHA-ul greutăților."""

import pytest
import torch
import torch.nn.functional as F

from module.model_gpt import _GPT
from unelte.oracol_q8 import retea_q8_din, sha_greutati


def _baza() -> _GPT:
    torch.manual_seed(5)
    return _GPT(vocab=64, n_straturi=2, n_capete=2, n_emb=32, context=24, dropout=0.0).float()


def test_treapta_0_da_aceleasi_iesiri_si_greutati():
    baza = _baza()
    q0 = retea_q8_din(baza, 0)
    x = torch.randint(0, 64, (2, 24))
    assert torch.equal(baza(x), q0(x))
    assert sha_greutati(baza)["sha256"] == sha_greutati(q0)["sha256"]


def test_treapta_3_aceleasi_greutati_alt_rezultat_si_gradient_finit():
    baza = _baza()
    q3 = retea_q8_din(baza, 3)
    assert sha_greutati(baza)["sha256"] == sha_greutati(q3)["sha256"]
    x = torch.randint(0, 64, (2, 24))
    y = q3(x)
    assert not torch.equal(baza(x), y)
    y.float().pow(2).mean().backward()
    assert all(p.grad is None or torch.isfinite(p.grad).all() for p in q3.parameters())


def test_sha_greutati_se_schimba_la_o_greutate():
    a = _baza()
    s1 = sha_greutati(a)
    with torch.no_grad():
        a.ln.weight[0] += 1.0
    s2 = sha_greutati(a)
    assert s1["sha256"] != s2["sha256"]
    assert s1["pe_tensor"]["emb_token.weight"] == s2["pe_tensor"]["emb_token.weight"]
    assert s1["pe_tensor"]["ln.weight"] != s2["pe_tensor"]["ln.weight"]


def test_atentie_f16_se_aplica_doar_cand_e_ceruta():
    baza = _baza()
    torch.manual_seed(7)
    x = torch.randint(0, 64, (2, 24))
    tinta = torch.randint(0, 64, (2, 24))

    def pierdere(**optiuni) -> tuple[torch.Tensor, str]:
        retea = retea_q8_din(baza, 3, **optiuni)
        return F.cross_entropy(retea(x).float().reshape(-1, 64), tinta.reshape(-1)), sha_greutati(retea)["sha256"]

    implicit, sha = pierdere()
    fara, _ = pierdere(atentie_f16=False)
    cu, sha_cu = pierdere(atentie_f16=True)
    assert torch.equal(implicit, fara)
    assert sha == sha_cu
    assert not torch.equal(fara, cu)
    assert abs(fara.item() - cu.item()) < 1e-2


def test_atentie_f16_cere_treapta_peste_0():
    with pytest.raises(ValueError):
        retea_q8_din(_baza(), 0, atentie_f16=True)
