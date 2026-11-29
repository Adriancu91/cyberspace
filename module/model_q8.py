"""S144 (C-169 piciorul II): laboratorul „antrenare pe 8 biți” — înmulțirile Linear din straturi imitate pe întregi.

Aceeași rețea ca `module/model_trepte.py` / S135 (0) (12 straturi, 12 capete, n_emb 768, context 512, vocabular
16.384, capul legat de încorporări) și același pas (ModelTrepte: AdamW, tăierea 1,0), cu o setare nouă, `treapta_q8`:

- **ce se rotunjește:** DOAR cele 4 înmulțiri Linear din fiecare strat — qkv (`atentie.in_proj_weight`), proiecția
  atenției (`atentie.out_proj`), MLP sus (`mlp[0]`), MLP jos (`mlp[2]`). Atenția (QK, AV, prin
  `scaled_dot_product_attention`, cu aceeași mască ca `nn.MultiheadAttention` de azi), capul legat, normele,
  încorporările, deplasările (bias) și optimizatorul rămân exact ca la bază (bf16 cu autocast pe placă, greutățile la
  AdamW în F32);
- **operanzii** sunt cei pe care i-ar vedea înmulțirea de azi: intrarea și greutatea aduse în tipul de azi (bf16 sub
  autocast, altfel tipul lor), apoi rotunjite la întregi de 8 biți cu **o scară pe rând, pe dimensiunea care NU se
  adună**: s = max|rând| / 127, q = round_half_even(x / s) tăiat la [−127, 127] (`torch.round` = „la cel mai apropiat,
  la egalitate la par”, fără zar). Un rând numai cu zero are scara 1 (q = 0, fără împărțire la zero);
- **produsul întreg** cu acumulare **exactă**: `torch._int_mm` (int8 × int8 → int32) când forma o permite (M > 16, K și
  N multiplu de 8), altfel F32 pe bucăți de cel mult 1.024 pe dimensiunea adunată (fiecare sumă parțială e un întreg
  < 1.024 × 127² < 2²⁴, deci exactă în F32), bucățile adunate în F64. Testul (b) cere egalitate bit cu bit cu int64;
- apoi rezultatul × s_X × s_W (în F32; F64 dacă tipul de azi e F64), înapoi în tipul de azi, + deplasarea.

Treptele (`autograd.Function` scris de mână; backward-ul NU trece prin autograd peste rotunjire):
- **0** = pasul de azi (blocul obișnuit `model_gpt._Bloc`, neatins) → identic cu S135 (0);
- **Q1** = doar înainte: Y = X·Wᵀ rotunjit; înapoi ca azi (în tipul de azi);
- **Q2** = Q1 + dX = dY·W rotunjit (scări: dY pe simbol, W pe coloană = pe intrare);
- **Q3** = Q2 + dW = dYᵀ·X rotunjit (se adună peste simboluri → scările pe coloana lui dY și pe coloana lui X).
Gradientul deplasării (Σ dY) rămâne ca azi.

`bucla_pasi` = bucla lui ModelTrepte, dar după PAȘI (nu după ceas): aceleași loturi (aceeași sămânță, aceleași trageri),
rata cu încălzire liniară până la `incalzire_pasi`, constantă, răcire liniară la 0 de la `racire_de_la` până la `pasi`.
Modulul nu schimbă niciun modul existent.
"""

from __future__ import annotations

import math
import time
from typing import Any, Callable

import torch
import torch.nn.functional as F

from module.model_gpt import _Bloc
from module.model_trepte import ModelTrepte, _GPTTrepte

TREPTE = (0, 1, 2, 3)
LIMITA = 127
BUCATA_F32 = 1024  # 1.024 × 127² = 16.516.096 < 2²⁴ = 16.777.216 → sumele parțiale întregi sunt exacte în F32
METODE = ("auto", "int_mm", "f32")


# --- rotunjirea și produsul întreg -------------------------------------------------------------

def rotunjeste(x: torch.Tensor, dim: int) -> tuple[torch.Tensor, torch.Tensor]:
    """x (2-D) → (q, s): s = max|x| / 127 de-a lungul lui `dim` (keepdim; 1 dacă totul e zero), q = round_half_even(x / s)
    tăiat la ±127, în F32 cu valori întregi. x ≈ q · s."""
    x = x.float()
    s = x.abs().amax(dim=dim, keepdim=True) / LIMITA
    s = torch.where(s > 0, s, torch.ones_like(s))
    q = torch.round(x / s).clamp_(-LIMITA, LIMITA)
    return q, s


def _int_mm_merge(m: int, k: int, n: int) -> bool:
    return hasattr(torch, "_int_mm") and m > 16 and k % 8 == 0 and n % 8 == 0 and k >= 16


def produs_intregi(qa: torch.Tensor, qb: torch.Tensor, metoda: str = "auto") -> torch.Tensor:
    """qa [M, K], qb [K, N] cu valori întregi în [−127, 127] → qa·qb exact, int32."""
    m, k = qa.shape
    n = qb.shape[1]
    if k * LIMITA * LIMITA >= 2**31:
        raise ValueError(f"K = {k}: suma ar putea depăși int32")
    if metoda not in METODE:
        raise ValueError(f"metoda: {' | '.join(METODE)}, nu {metoda!r}")
    with torch.autocast(device_type=qa.device.type, enabled=False):
        if metoda == "int_mm" or (metoda == "auto" and _int_mm_merge(m, k, n)):
            return torch._int_mm(qa.to(torch.int8).contiguous(), qb.to(torch.int8).contiguous())
        total = None
        for i in range(0, k, BUCATA_F32):
            p = (qa[:, i : i + BUCATA_F32].float() @ qb[i : i + BUCATA_F32].float()).double()
            total = p if total is None else total + p
        assert total is not None
        return total.to(torch.int32)


def _rescalat(p: torch.Tensor, sa: torch.Tensor, sb: torch.Tensor, dt: torch.dtype) -> torch.Tensor:
    acc = torch.float64 if dt == torch.float64 else torch.float32
    return (p.to(acc) * sa.to(acc) * sb.to(acc)).to(dt)


def inmultire_q8(a: torch.Tensor, b: torch.Tensor, dim_a: int, dim_b: int, dt: torch.dtype,
                 metoda: str = "auto") -> torch.Tensor:
    """a [M, K] · b [K, N] imitat pe 8 biți: scările lui a pe `dim_a`, ale lui b pe `dim_b` (dimensiunile care NU se
    adună: a pe rând = dim 1, b pe coloană = dim 0)."""
    qa, sa = rotunjeste(a, dim_a)
    qb, sb = rotunjeste(b, dim_b)
    return _rescalat(produs_intregi(qa, qb, metoda), sa, sb, dt)


class _LiniarQ8(torch.autograd.Function):
    """y = x·wᵀ + b cu înmulțirile rotunjite după treaptă. x [..., K], w [N, K], b [N] | None."""

    @staticmethod
    def forward(ctx, x, w, b, treapta, dt, metoda, jurnal):  # type: ignore[override]
        with torch.autocast(device_type=x.device.type, enabled=False):
            forma = x.shape
            x2 = x.reshape(-1, forma[-1]).to(dt)
            w2 = w.to(dt)
            qx, sx = rotunjeste(x2, 1)  # o scară pe fiecare simbol
            qw, sw = rotunjeste(w2, 1)  # o scară pe fiecare ieșire (rândul lui w)
            if jurnal is not None:
                jurnal["taiate_x"] = float((qx.abs() == LIMITA).float().mean())
                jurnal["taiate_w"] = float((qw.abs() == LIMITA).float().mean())
            y = _rescalat(produs_intregi(qx, qw.t(), metoda), sx, sw.t(), dt)
            if b is not None:
                y = y + b.to(dt)
        ctx.save_for_backward(x2, w)
        ctx.treapta, ctx.dt, ctx.metoda, ctx.forma, ctx.tip_x = treapta, dt, metoda, forma, x.dtype
        ctx.cu_b = b is not None
        return y.reshape(*forma[:-1], w.shape[0])

    @staticmethod
    def backward(ctx, gy):  # type: ignore[override]
        x2, w = ctx.saved_tensors
        dt, treapta, metoda = ctx.dt, ctx.treapta, ctx.metoda
        gx = gw = gb = None
        with torch.autocast(device_type=gy.device.type, enabled=False):
            g = gy.reshape(-1, gy.shape[-1]).to(dt)
            w2 = w.to(dt)
            if ctx.needs_input_grad[0]:
                if treapta >= 2:  # dX = dY·W: dY pe simbol, W pe coloană (pe intrare)
                    gx = inmultire_q8(g, w2, 1, 0, dt, metoda)
                else:
                    gx = g @ w2
                gx = gx.reshape(ctx.forma).to(ctx.tip_x)
            if ctx.needs_input_grad[1]:
                if treapta >= 3:  # dW = dYᵀ·X: se adună peste simboluri → scările pe coloana lui dY și a lui X
                    gw = inmultire_q8(g.t(), x2, 1, 0, dt, metoda)
                else:
                    gw = g.t() @ x2
                gw = gw.to(w.dtype)
            if ctx.cu_b and ctx.needs_input_grad[2]:
                gb = g.sum(0).to(w.dtype)
        return gx, gw, gb, None, None, None, None


def tipul_de_azi(x: torch.Tensor) -> torch.dtype:
    """Tipul în care s-ar face înmulțirea de azi: cel al autocast-ului, dacă e pornit, altfel al intrării."""
    dev = x.device.type
    if torch.is_autocast_enabled(dev):
        return torch.get_autocast_dtype(dev)
    return x.dtype


def liniar_q8(x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None, treapta: int, metoda: str = "auto",
              jurnal: dict[str, float] | None = None) -> torch.Tensor:
    if treapta not in (1, 2, 3):
        raise ValueError(f"liniar_q8: treapta 1 | 2 | 3, nu {treapta!r}")
    return _LiniarQ8.apply(x, w, b, treapta, tipul_de_azi(x), metoda, jurnal)


# --- rețeaua -----------------------------------------------------------------------------------

class _BlocQ8(_Bloc):
    """`model_gpt._Bloc` (aceleași module, aceeași ordine → aceleași greutăți); la treapta 0 trecerea e cea de azi."""

    def __init__(self, n_emb: int, n_capete: int, context: int, dropout: float, treapta: int = 0,
                 metoda: str = "auto") -> None:
        super().__init__(n_emb, n_capete, context, dropout)
        self.treapta = treapta
        self.metoda = metoda
        self.fara_rotunjire = False  # doar pentru test: aceeași trecere, cu F.linear în loc de liniar_q8
        self.jurnal: dict[str, float] | None = None  # dacă e un dict: părțile tăiate la ±127 ale qkv (informativ)

    def _lin(self, x: torch.Tensor, w: torch.Tensor, b: torch.Tensor | None, jurnal: Any = None) -> torch.Tensor:
        if self.fara_rotunjire:
            return F.linear(x, w, b)
        return liniar_q8(x, w, b, self.treapta, self.metoda, jurnal)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if self.treapta == 0 and not self.fara_rotunjire:
            return super().forward(x)
        lot, t, e = x.shape
        at = self.atentie
        capete = at.num_heads
        h = self.ln1(x)
        qkv = self._lin(h, at.in_proj_weight, at.in_proj_bias, self.jurnal)
        q, k, v = (z.reshape(lot, t, capete, e // capete).transpose(1, 2) for z in qkv.split(e, dim=-1))
        # masca ca la nn.MultiheadAttention (bool → 0 / −inf în tipul lui q)
        masca = torch.zeros(t, t, dtype=q.dtype, device=q.device).masked_fill_(self.masca[:t, :t], float("-inf"))
        o = F.scaled_dot_product_attention(q, k, v, attn_mask=masca, dropout_p=at.dropout if self.training else 0.0)
        o = o.transpose(1, 2).reshape(lot, t, e)
        x = x + self._lin(o, at.out_proj.weight, at.out_proj.bias)
        h = self.ln2(x)
        u = self.mlp[1](self._lin(h, self.mlp[0].weight, self.mlp[0].bias))
        return x + self.mlp[3](self._lin(u, self.mlp[2].weight, self.mlp[2].bias))


class _GPTQ8(_GPTTrepte):
    """Rețeaua S135 cu blocurile Q8. Ordinea construirii = cea din `model_gpt._GPT`."""

    def __init__(self, vocab: int, n_straturi: int, n_capete: int, n_emb: int, context: int, dropout: float,
                 treapta_q8: int = 0, metoda_produs: str = "auto", **rest: Any) -> None:
        if rest:
            raise ValueError(f"model_q8: setări necunoscute pentru rețea: {sorted(rest)}")
        torch.nn.Module.__init__(self)
        self.context = context
        self.emb_token = torch.nn.Embedding(vocab, n_emb)
        self.emb_pozitie = torch.nn.Embedding(context, n_emb)
        self.straturi = torch.nn.ModuleList(
            _BlocQ8(n_emb, n_capete, context, dropout, treapta_q8, metoda_produs) for _ in range(n_straturi))
        self.ln = torch.nn.LayerNorm(n_emb)
        self.cap = torch.nn.Linear(n_emb, vocab, bias=False)
        self.cap.weight = self.emb_token.weight
        self.memorie = None


class ModelQ8(ModelTrepte):
    MANIFEST = {
        "nume": "model_q8",
        "port": "model",
        "versiune": "0.1.0",
        "versiune_contract": 1,
        "resurse": {"gpu": True, "memorie_gpu_mb": 6500},
        "permisiuni": [],
    }

    def __init__(self, treapta_q8: int = 0, metoda_produs: str = "auto", **setari: Any) -> None:
        super().__init__(**setari)
        if self.k_bucata != 1:
            raise ValueError("model_q8: fără faza pe bucăți (k_bucata = 1)")
        if isinstance(treapta_q8, bool) or treapta_q8 not in TREPTE:
            raise ValueError(f"treapta_q8: 0 | 1 | 2 | 3, nu {treapta_q8!r}")
        if metoda_produs not in METODE:
            raise ValueError(f"metoda_produs: {' | '.join(METODE)}, nu {metoda_produs!r}")
        self.setari.update(treapta_q8=int(treapta_q8), metoda_produs=metoda_produs)

    @property
    def treapta(self) -> int:
        return int(self.setari["treapta_q8"])

    def _construieste(self) -> None:
        torch.manual_seed(self.samanta)
        retea = _GPTQ8(self._marime_vocabular(), **self.setari)
        if self.abatere_incorporari is not None:
            with torch.no_grad():
                retea.emb_token.weight.normal_(0.0, self.abatere_incorporari)
                retea.emb_pozitie.weight.normal_(0.0, self.abatere_incorporari)
        self.retea = retea.to(self.dispozitiv)

    def _restaureaza(self, salvat: dict[str, Any]) -> None:
        super()._restaureaza(salvat)
        self.setari.setdefault("treapta_q8", 0)
        self.setari.setdefault("metoda_produs", "auto")

    # --- rata și bucla după pași ---------------------------------------------------------------

    @staticmethod
    def rata_dupa_pas(pas: int, rata_varf: float, pasi: int, incalzire_pasi: int, racire_de_la: int) -> float:
        """`pas` = pași de optimizator deja făcuți. Încălzire liniară de la 0 până la `incalzire_pasi`, constantă,
        răcire liniară la 0 de la `racire_de_la` până la `pasi`."""
        f = 1.0
        if incalzire_pasi > 0:
            f = min(f, pas / incalzire_pasi)
        if pasi > racire_de_la:
            f = min(f, (pasi - pas) / (pasi - racire_de_la))
        return rata_varf * max(0.0, f)

    def bucla_pasi(self, sir: Any, pasi: int, incalzire_pasi: int, racire_de_la: int,
                   samanta_loturi: int | None = None,
                   la_fiecare: Callable[[dict[str, Any]], str | None] | None = None,
                   secunde_intre_semnale: float = 60.0,
                   la_pas: Callable[[int], None] | None = None) -> dict[str, Any]:
        """Ca `ModelTrepte.bucla` (aceleași trageri ale loturilor), dar exact `pasi` pași de optimizator.
        `la_pas(pasi_facuti)` e chemat înainte de fiecare pas (de exemplu, ca să pornească jurnalul tăierii)."""
        assert self.retea is not None and self.optimizator is not None
        if not 0 <= incalzire_pasi <= racire_de_la <= pasi:
            raise ValueError("cere 0 ≤ incalzire_pasi ≤ racire_de_la ≤ pasi")
        ctx, k = self.setari["context"], self.k_bucata
        lungime = len(sir)
        if lungime <= ctx + k:
            raise ValueError("textul de antrenare e mai scurt decât contextul")
        generator = torch.Generator(device="cpu").manual_seed(self.samanta if samanta_loturi is None else samanta_loturi)
        self.retea.train()
        start = time.perf_counter()
        urmatorul_semnal = secunde_intre_semnale
        simboluri = 0
        pierderi_recente: list[float] = []
        ultim: dict[str, float] = {"pierdere": float("nan"), "norma_gradient": float("nan")}
        oprit = None
        rata = 0.0
        facuti = 0

        def stare(secunde: float) -> dict[str, Any]:
            return {"secunde": secunde, "faza": "simboluri", "pasi": facuti, "rata": rata, "pasi_bucati": 0,
                    "pasi_simboluri": facuti, "simboluri_vazute": simboluri,
                    "pierdere": (sum(pierderi_recente) / len(pierderi_recente)) if pierderi_recente else float("nan"),
                    "pierdere_ultim_pas": ultim["pierdere"], "norma_gradient": ultim["norma_gradient"]}

        while facuti < pasi:
            loturi = []
            for _ in range(self.adunare_loturi):
                pozitii = torch.randint(lungime - ctx - k, (self.lot,), generator=generator)
                loturi.append(torch.stack([torch.as_tensor(sir[int(p) : int(p) + ctx + 1]) for p in pozitii])
                              .to(self.dispozitiv, torch.long))
            rata = self.rata_dupa_pas(facuti, self.rata_invatare, pasi, incalzire_pasi, racire_de_la)
            if la_pas is not None:
                la_pas(facuti)
            ultim = self.pas_optimizator(loturi, "simboluri", rata)
            facuti += 1
            simboluri += self.adunare_loturi * self.lot * ctx
            pierderi_recente.append(ultim["pierdere"])
            if not math.isfinite(ultim["pierdere"]):
                oprit = f"pierderea nu e un număr finit la pasul {facuti}"
                if la_fiecare is not None:
                    la_fiecare(stare(time.perf_counter() - start))
                break
            dupa = time.perf_counter() - start
            if la_fiecare is not None and dupa >= urmatorul_semnal:
                motiv = la_fiecare(stare(dupa))
                pierderi_recente = []
                if secunde_intre_semnale > 0:
                    urmatorul_semnal += secunde_intre_semnale
                    while urmatorul_semnal <= dupa:
                        urmatorul_semnal += secunde_intre_semnale
                if motiv:
                    oprit = motiv
                    break
        secunde = time.perf_counter() - start
        if la_fiecare is not None and oprit is None and pierderi_recente:
            la_fiecare(stare(secunde))
        return {"pasi": facuti, "secunde_bucla": round(secunde, 2),
                "pe_faza": {"bucati": {"pasi": 0, "simboluri": 0, "secunde": 0.0},
                            "simboluri": {"pasi": facuti, "simboluri": simboluri, "secunde": round(secunde, 2)}},
                "simboluri_vazute": simboluri, "pierdere_finala": ultim["pierdere"], "rata_la_final": rata,
                "oprit": oprit, "incalzire_pasi": incalzire_pasi, "racire_de_la": racire_de_la}
