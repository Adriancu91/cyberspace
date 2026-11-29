"""S138 (C-169 piciorul M): „Kronos v2” — piesele ieftine din `docs/integrare_kronos/KRONOS_V2_CALITATE.md` §4.

Aceeași rețea ca `module/model_trepte.py` / S135 (0) (12 straturi, 12 capete, n_emb 768, context 512, vocabular
16.384, capul legat de încorporări) și același pas (ModelTrepte: AdamW, tăierea 1,0, rata după ceas), cu patru setări
noi, toate implicit „ca azi”:

- `activare` = „gelu” (azi) | „relu2” (ReLU², adică relu(x)²) — în MLP-ul fiecărui strat;
- `deplasari` = True (azi) | False — fără `bias` în **toate** Linear-urile (qkv și proiecția atenției, MLP sus și jos;
  capul legat nu are bias nici azi). Normele nu sunt Linear: LayerNorm își păstrează β dacă are γ;
- `norma` = „layernorm” (azi) | „rms” (RMSNorm, eps 1e-5 = eps-ul LayerNorm de azi) — în straturi și la norma finală;
- `gamma_straturi` = True (azi) | False — la False normele din straturi (ln1, ln2) n-au γ (nici β); **norma finală
  își păstrează γ** (înainte de capul legat).

Proba (2) = relu2 + fără deplasări + rms + γ în straturi; proba (3) = (2) + fără γ în straturi.

Cu toate setările „ca azi” rețeaua se construiește cu aceleași module, în aceeași ordine, deci la aceeași sămânță are
exact greutățile lui (0), iar pasul e identic (testul (a)). Setările intră în `setari` (se salvează cu modelul).
Modulul nu schimbă niciun modul existent.
"""

from __future__ import annotations

from typing import Any

import torch
import torch.nn as nn

from module.model_trepte import ModelTrepte, _GPTTrepte

ACTIVARI = ("gelu", "relu2")
NORME = ("layernorm", "rms")
EPS_NORMA = 1e-5  # eps-ul nn.LayerNorm de azi
PROBE = {
    "2": {"activare": "relu2", "deplasari": False, "norma": "rms", "gamma_straturi": True},
    "3": {"activare": "relu2", "deplasari": False, "norma": "rms", "gamma_straturi": False},
}
CA_AZI = {"activare": "gelu", "deplasari": True, "norma": "layernorm", "gamma_straturi": True}


def _da_nu(v: Any, nume: str) -> bool:
    """True/False sau „da”/„nu” → bool."""
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("da", "nu"):
        return v.strip().lower() == "da"
    raise ValueError(f"{nume}: da | nu (sau True/False), nu {v!r}")


class ReLU2(nn.Module):
    """ReLU²: relu(x)²."""

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return torch.relu(x).square()


def norma_noua(tip: str, n_emb: int, cu_gamma: bool) -> nn.Module:
    if tip == "layernorm":
        return nn.LayerNorm(n_emb, eps=EPS_NORMA, elementwise_affine=cu_gamma)
    if tip == "rms":
        return nn.RMSNorm(n_emb, eps=EPS_NORMA, elementwise_affine=cu_gamma)
    raise ValueError(f"norma: {' | '.join(NORME)}, nu {tip!r}")


class _BlocV2(nn.Module):
    """`model_gpt._Bloc` cu setările v2 (aceleași nume de atribute: ln1, atentie, ln2, mlp, masca)."""

    def __init__(self, n_emb: int, n_capete: int, context: int, dropout: float, activare: str, deplasari: bool,
                 norma: str, gamma_straturi: bool) -> None:
        super().__init__()
        self.ln1 = norma_noua(norma, n_emb, gamma_straturi)
        self.atentie = nn.MultiheadAttention(n_emb, n_capete, dropout=dropout, batch_first=True, bias=deplasari)
        self.ln2 = norma_noua(norma, n_emb, gamma_straturi)
        self.mlp = nn.Sequential(
            nn.Linear(n_emb, 4 * n_emb, bias=deplasari), nn.GELU() if activare == "gelu" else ReLU2(),
            nn.Linear(4 * n_emb, n_emb, bias=deplasari), nn.Dropout(dropout)
        )
        masca = torch.triu(torch.ones(context, context, dtype=torch.bool), diagonal=1)
        self.register_buffer("masca", masca, persistent=False)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        t = x.size(1)
        h = self.ln1(x)
        a, _ = self.atentie(h, h, h, attn_mask=self.masca[:t, :t], need_weights=False)
        x = x + a
        return x + self.mlp(self.ln2(x))


class _GPTV2(_GPTTrepte):
    """Rețeaua S135 cu straturile v2. Ordinea construirii = cea din `model_gpt._GPT` (aceleași greutăți la „ca azi”)."""

    def __init__(self, vocab: int, n_straturi: int, n_capete: int, n_emb: int, context: int, dropout: float,
                 activare: str = "gelu", deplasari: bool = True, norma: str = "layernorm",
                 gamma_straturi: bool = True, **rest: Any) -> None:
        if rest:
            raise ValueError(f"model_v2: setări necunoscute pentru rețea: {sorted(rest)}")
        nn.Module.__init__(self)
        self.context = context
        self.emb_token = nn.Embedding(vocab, n_emb)
        self.emb_pozitie = nn.Embedding(context, n_emb)
        self.straturi = nn.ModuleList(
            _BlocV2(n_emb, n_capete, context, dropout, activare, deplasari, norma, gamma_straturi)
            for _ in range(n_straturi))
        self.ln = norma_noua(norma, n_emb, True)  # norma finală: γ păstrat (capul e legat)
        self.cap = nn.Linear(n_emb, vocab, bias=False)
        self.cap.weight = self.emb_token.weight
        self.memorie = None


class ModelV2(ModelTrepte):
    MANIFEST = {
        "nume": "model_v2",
        "port": "model",
        "versiune": "0.1.0",
        "versiune_contract": 1,
        "resurse": {"gpu": True, "memorie_gpu_mb": 6500},
        "permisiuni": [],
    }

    def __init__(self, activare: str = "gelu", deplasari: Any = True, norma: str = "layernorm",
                 gamma_straturi: Any = True, **setari: Any) -> None:
        super().__init__(**setari)
        if self.k_bucata != 1:
            raise ValueError("model_v2: fără faza pe bucăți (k_bucata = 1)")
        if activare not in ACTIVARI:
            raise ValueError(f"activare: {' | '.join(ACTIVARI)}, nu {activare!r}")
        if norma not in NORME:
            raise ValueError(f"norma: {' | '.join(NORME)}, nu {norma!r}")
        self.setari.update(activare=activare, deplasari=_da_nu(deplasari, "deplasari"), norma=norma,
                           gamma_straturi=_da_nu(gamma_straturi, "gamma_straturi"))

    @property
    def arhitectura(self) -> dict[str, Any]:
        return {k: self.setari[k] for k in CA_AZI}

    def _construieste(self) -> None:
        torch.manual_seed(self.samanta)
        retea = _GPTV2(self._marime_vocabular(), **self.setari)
        if self.abatere_incorporari is not None:
            with torch.no_grad():
                retea.emb_token.weight.normal_(0.0, self.abatere_incorporari)
                retea.emb_pozitie.weight.normal_(0.0, self.abatere_incorporari)
        self.retea = retea.to(self.dispozitiv)

    def _restaureaza(self, salvat: dict[str, Any]) -> None:
        super()._restaureaza(salvat)
        for k, v in CA_AZI.items():
            self.setari.setdefault(k, v)
