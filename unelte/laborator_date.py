"""S155 (C-175 pasul D0): laboratorul DATELOR — rețeta „comb” a lui `unelte/laborator_trepte.py` (importat, neschimbat),
cu un singur lucru în plus: din ce grupe de text vin ferestrele de antrenare.

Grupele (harta `lucru/laborator/harta_surse_w2.json`, scrisă de `unelte/harta_surse_w2.py`, verificată): `en`
(TinyStories), `wiki`, `web`, `carti`, `ro_alt` (fabule + Europarl + Tatoeba), `cod`, `numere`.

- fără `--amestec`: ferestrele se trag EXACT ca în `ModelTrepte.bucla` (`torch.randint(lungime − context − k)`, aceeași
  sămânță → aceleași ferestre, aceleași greutăți — testat);
- cu `--amestec en=0.41,wiki=0.12,…` (sau `--amestec natural` = părțile reale din hartă): pentru fiecare fereastră întâi
  grupa, trasă după ponderi, apoi începutul uniform în intervalele grupei (o sursă cu probabilitatea locurilor ei de
  start); fereastra (context + k simboluri) nu trece granița unei surse. Grupele lipsă din `--amestec` au ponderea 0;
  suma ponderilor trebuie să fie 1 (± 1e-6);
- opțional `--amestec-2 …` și `--minut-schimb M`: de la minutul M (pe ceasul buclei) se trage după al doilea amestec.
- opțional (S168, C-187 L3) `--ferestre-trepte 128:0.2,256:0.6`: ferestre SCURTE întâi, după ceasul buclei (ca rata și
  faza): context 128 cât timp ceasul e sub 20 % din buget, 256 sub 60 %, apoi contextul întreg. Pe fiecare treaptă lotul
  se înmulțește cu `context / context_treaptă` (simbolurile pe pas rămân aceleași), `adunare` neschimbată; începuturile se
  trag ca fără opțiune (aceeași margine `context + k`), doar fereastra e tăiată la `context_treaptă + 1` (simboluri) sau
  `+ K` (bucăți). Fără opțiune: totul exact ca înainte (testat bit cu bit).
- opțional (S169, C-187 L5d) `--qk-norm`: în fiecare strat, Q și K trec printr-un RMSNorm(d_cap) învățat (pornit la 1,
  comun capetelor stratului) înainte de atenție; atenția refolosește greutățile lui `nn.MultiheadAttention`
  (`in_proj_*`, `out_proj`). Parametrii noi intră în același AdamW; restul greutăților de început rămân identice.
  Modelul salvat are în plus `straturi.<i>.qn/kn` (se încarcă doar cu `ModelDate(qk_norm=True)`). Fără opțiune: exact ca înainte.

În `rezultat.json`, în plus față de `laborator_trepte`: `amestec` (ponderile cerute, pe faze) și `trase` (câte ferestre
din fiecare grupă și părțile lor efective, pe faze și în total). Modelul DOAR în `<iesire>/model.pt` (nu în jurnal,
interfață sau export). Examenele = cele din `laborator_trepte.examene` (română curat + R1, `examen_bpb`); cu `--martori`
se adaugă la sfârșit martorii din `unelte/martori_date.py` (cod / numere / fabule / europarl). Paznicul: 7.000 MB, 83 °C.

    # comb-42 cu ponderile naturale, pe placă:
    python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 42 --minute-bucati 16.8 --incalzire-minute 2.1 \\
        --racire-minute 10.5 --adunare 2 --amestec natural --martori --dispozitiv cuda --iesire lucru/laborator/S157_m0
    # proba pe procesor (model mic):
    python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 1 --minute-bucati 0.4 --dispozitiv cpu \\
        --straturi 2 --capete 2 --n-emb 64 --lot 4 --adunare 1 --amestec natural --fara-examene --iesire lucru/x
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Callable

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

from module.model_gpt import _Bloc  # noqa: E402
from module.model_trepte import ModelTrepte  # noqa: E402
from unelte import laborator_trepte as lt  # noqa: E402

HARTA = "lucru/laborator/harta_surse_w2.json"
GRUPE = ["en", "wiki", "web", "carti", "ro_alt", "cod", "numere"]
TOLERANTA_SUMA = 1e-6


# --- ponderile ------------------------------------------------------------------------------------------------------

def citeste_harta(cale: str | Path = HARTA) -> dict[str, Any]:
    cale = Path(cale)
    if not cale.is_absolute():
        cale = RADACINA / cale
    harta = json.loads(cale.read_text(encoding="utf-8"))
    if not harta.get("verificari", {}).get("toate_ok"):
        raise ValueError(f"{cale}: harta nu are toate verificările trecute")
    return harta


def ponderi_naturale(harta: dict[str, Any]) -> dict[str, float]:
    return {g: float(harta["grupe"][g]["parte_reala"]) for g in GRUPE}


def citeste_amestec(text: str, harta: dict[str, Any]) -> dict[str, float]:
    """„natural” sau „en=0.4,wiki=0.1,…” → ponderile pe toate grupele (lipsă = 0), cu suma 1 (± 1e-6)."""
    if text.strip() == "natural":
        return ponderi_naturale(harta)
    ponderi = {g: 0.0 for g in GRUPE}
    for bucata in text.split(","):
        if not bucata.strip():
            continue
        if "=" not in bucata:
            raise ValueError(f"„{bucata}”: scrie grupa=pondere")
        g, v = (x.strip() for x in bucata.split("=", 1))
        if g not in ponderi:
            raise ValueError(f"grupa „{g}” nu există (grupele: {', '.join(GRUPE)})")
        ponderi[g] = float(v)
        if ponderi[g] < 0 or not math.isfinite(ponderi[g]):
            raise ValueError(f"ponderea lui „{g}” trebuie să fie un număr nenegativ")
    suma = sum(ponderi.values())
    if abs(suma - 1.0) > TOLERANTA_SUMA:
        raise ValueError(f"suma ponderilor e {suma}, trebuie 1")
    return {g: v / suma for g, v in ponderi.items()}


# --- tragerea ferestrelor -------------------------------------------------------------------------------------------

class TragereGrupe:
    """Ferestrele pe grupe. `intervale[g]` = [[început, sfârșit), …] în simboluri, pe surse. O fereastră de `lungime`
    simboluri care începe la p e validă dacă p + lungime ≤ sfârșitul sursei."""

    def __init__(self, intervale: dict[str, list[list[int]]], lungime_fereastra: int) -> None:
        self.grupe = list(intervale)
        self.lungime = lungime_fereastra
        self.inceputuri: dict[str, np.ndarray] = {}
        self.cumul: dict[str, np.ndarray] = {}
        self.valide: dict[str, int] = {}
        for g, xs in intervale.items():
            inc = np.array([int(a) for a, _ in xs], dtype=np.int64)
            n = np.array([max(0, int(b) - int(a) - lungime_fereastra + 1) for a, b in xs], dtype=np.int64)
            self.inceputuri[g] = inc
            self.cumul[g] = np.cumsum(n)
            self.valide[g] = int(n.sum())
        self.ponderi: dict[str, float] = {}
        self._q = torch.zeros(len(self.grupe), dtype=torch.float64)

    def seteaza_ponderi(self, ponderi: dict[str, float]) -> None:
        for g, v in ponderi.items():
            if v > 0 and self.valide.get(g, 0) == 0:
                raise ValueError(f"grupa „{g}” are pondere {v}, dar niciun loc de start valid")
        self.ponderi = {g: float(ponderi.get(g, 0.0)) for g in self.grupe}
        self._q = torch.tensor([self.ponderi[g] for g in self.grupe], dtype=torch.float64)

    def trage(self, lot: int, generator: torch.Generator) -> tuple[torch.Tensor, np.ndarray]:
        """(pozițiile de start, indicele grupei fiecăreia): grupa după ponderi, apoi locul uniform în grupă."""
        grupe = torch.multinomial(self._q, lot, replacement=True, generator=generator).numpy()
        u = torch.rand(lot, generator=generator, dtype=torch.float64).numpy()
        pozitii = np.empty(lot, dtype=np.int64)
        for i, (gi, ui) in enumerate(zip(grupe, u)):
            g = self.grupe[int(gi)]
            loc = min(int(ui * self.valide[g]), self.valide[g] - 1)
            sursa = int(np.searchsorted(self.cumul[g], loc, side="right"))
            inainte = int(self.cumul[g][sursa - 1]) if sursa > 0 else 0
            pozitii[i] = int(self.inceputuri[g][sursa]) + loc - inainte
        return torch.from_numpy(pozitii), grupe

    def grupa_pozitiilor(self, pozitii: np.ndarray, intervale: dict[str, list[list[int]]]) -> np.ndarray:
        """Grupa (indicele) în care începe fiecare poziție (pentru numărătoare la tragerea uniformă)."""
        capete, indici = [], []
        for gi, g in enumerate(self.grupe):
            for a, b in intervale[g]:
                capete.append((int(a), int(b), gi))
        capete.sort()
        starturi = np.array([c[0] for c in capete], dtype=np.int64)
        j = np.searchsorted(starturi, np.asarray(pozitii, dtype=np.int64), side="right") - 1
        for p, k in zip(np.asarray(pozitii), j):
            a, b, gi = capete[int(k)]
            if not a <= int(p) < b:
                raise ValueError(f"poziția {int(p)} nu e în nicio sursă")
            indici.append(gi)
        return np.array(indici, dtype=np.int64)


def numaratoare(grupe: list[str], indici: np.ndarray) -> dict[str, Any]:
    n = np.bincount(np.asarray(indici, dtype=np.int64), minlength=len(grupe))
    total = int(n.sum())
    return {"ferestre": total, "pe_grupe": {g: int(n[i]) for i, g in enumerate(grupe)},
            "parti": {g: (int(n[i]) / total if total else 0.0) for i, g in enumerate(grupe)}}


# --- ferestrele în trepte (S168) -------------------------------------------------------------------------------------

def citeste_trepte(text: str, context: int, k: int = 1) -> list[tuple[int, float]]:
    """„128:0.2,256:0.6” → [(128, 0.2), (256, 0.6)]: contextul treptei cât timp ceasul e sub fracțiunea din buget.
    Contextele cresc, sunt mai mici decât contextul întreg, îl împart exact (lotul × context / c e întreg) și se împart
    la K (faza pe bucăți); fracțiunile cresc strict, în (0, 1]."""
    trepte: list[tuple[int, float]] = []
    for bucata in text.split(","):
        if not bucata.strip():
            continue
        if ":" not in bucata:
            raise ValueError(f"„{bucata}”: scrie context:fracțiune (ex. 128:0.2)")
        c_text, f_text = (x.strip() for x in bucata.split(":", 1))
        c, f = int(c_text), float(f_text)
        if not 0 < c < context or context % c != 0:
            raise ValueError(f"contextul treptei {c} trebuie să fie mai mic decât {context} și să-l împartă exact")
        if k > 1 and c % k != 0:
            raise ValueError(f"contextul treptei {c} trebuie să se împartă la K = {k}")
        if not (0.0 < f <= 1.0) or not math.isfinite(f):
            raise ValueError(f"fracțiunea {f_text} trebuie să fie în (0, 1]")
        if trepte and (c <= trepte[-1][0] or f <= trepte[-1][1]):
            raise ValueError("treptele trebuie să crească: context și fracțiune, de la stânga la dreapta")
        trepte.append((c, f))
    if not trepte:
        raise ValueError("--ferestre-trepte fără nicio treaptă")
    return trepte


def context_dupa_ceas(trepte: list[tuple[int, float]] | None, secunde: float, buget_secunde: float,
                      context: int) -> int:
    """Contextul treptei în care e ceasul: prima treaptă cu secunde < fracțiune × buget; după ultima, contextul întreg."""
    for c, f in trepte or []:
        if secunde < f * buget_secunde:
            return c
    return context


def fereastra_treptei(lot: int, context: int, c: int, k: int, faza: str) -> tuple[int, int]:
    """(lotul efectiv, lungimea ferestrei) pe treapta c: lotul × context / c, fereastra c + K (bucăți) sau c + 1."""
    return lot * context // c, c + (k if faza == "bucati" else 1)


def atentie_qk(atentie: torch.nn.MultiheadAttention, h: torch.Tensor,
               qn: torch.nn.Module | None = None, kn: torch.nn.Module | None = None) -> torch.Tensor:
    """Atenția cauzală cu ACELEAȘI greutăți ca `nn.MultiheadAttention` (`in_proj_weight`, `in_proj_bias`, `out_proj`);
    opțional Q și K normate (RMSNorm pe fiecare cap, S169 / C-187 L5d). Fără `qn`/`kn` = aceeași atenție ca modulul."""
    lot, t, e = h.shape
    capete = atentie.num_heads
    d = e // capete
    q, k, v = F.linear(h, atentie.in_proj_weight, atentie.in_proj_bias).chunk(3, dim=-1)
    q, k, v = (z.view(lot, t, capete, d).transpose(1, 2) for z in (q, k, v))
    if qn is not None and kn is not None:
        q, k = qn(q), kn(k)
    y = F.scaled_dot_product_attention(q, k, v, is_causal=True)
    return atentie.out_proj(y.transpose(1, 2).reshape(lot, t, e))


class _BlocQK(_Bloc):
    """Blocul lui ModelGPT cu Q și K normate (straturile `qn`, `kn` se adaugă de `pune_qk_norm`); restul neschimbat."""

    qn: torch.nn.RMSNorm
    kn: torch.nn.RMSNorm

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + atentie_qk(self.atentie, self.ln1(x), self.qn, self.kn)
        return x + self.mlp(self.ln2(x))


def pune_qk_norm(retea: torch.nn.Module) -> int:
    """Fiecare `_Bloc` primește o pereche RMSNorm(d_cap) pentru Q și K (greutăți 1, eps implicit, comune capetelor
    stratului) și atenția de mai sus. Nu consumă numere aleatoare. Întoarce numărul de parametri noi."""
    noi = 0
    for strat in retea.straturi:  # type: ignore[union-attr]
        if not isinstance(strat, _Bloc):
            raise TypeError(f"strat neașteptat: {type(strat).__name__}")
        if strat.atentie.dropout > 0:
            raise ValueError("--qk-norm cere dropout 0 în atenție")
        d = strat.atentie.embed_dim // strat.atentie.num_heads
        disp = strat.atentie.in_proj_weight.device
        strat.qn = torch.nn.RMSNorm(d, device=disp)
        strat.kn = torch.nn.RMSNorm(d, device=disp)
        strat.__class__ = _BlocQK
        noi += 2 * d
    return noi


class ModelDate(ModelTrepte):
    """ModelTrepte cu bucla lui (aceeași rată după ceas, aceleași faze, același pas), dar cu ferestrele trase de
    `trage(lot, generator, secunde)` și, opțional, ferestre scurte întâi (`trepte`) și Q/K normate (`qk_norm`, S169).
    Clasa e doar a uneltei (nu e modul înregistrat)."""

    def __init__(self, qk_norm: bool = False, **setari: Any) -> None:
        super().__init__(**setari)
        self.qk_norm = bool(qk_norm)
        self.parametri_qk_norm = 0

    def _construieste(self) -> None:
        """Rețeaua ca la ModelTrepte; cu `qk_norm`, straturile primesc normarea lui Q și K ÎNAINTE de AdamW (care se
        face în `_pregateste_reteaua`, după), deci `qn`/`kn` intră în același optimizator."""
        super()._construieste()
        if self.qk_norm:
            assert self.retea is not None
            self.parametri_qk_norm = pune_qk_norm(self.retea)

    def pas_optimizator(self, loturi: list[torch.Tensor], faza: str, rata: float | None = None) -> dict[str, float]:
        """Ca la ModelTrepte; doar pe ferestre mai scurte decât contextul (faza „simboluri”) lungimea se ia din
        fereastră (`fereastra.size(1) − 1`). Cu ferestrele întregi se cheamă exact pasul de acolo."""
        ctx = self.setari["context"]
        if faza != "simboluri" or all(int(f.size(1)) == ctx + 1 for f in loturi):
            return super().pas_optimizator(loturi, faza, rata)
        assert self.retea is not None and self.optimizator is not None
        if rata is not None:
            for grup in self.optimizator.param_groups:
                grup["lr"] = rata
        self.optimizator.zero_grad(set_to_none=True)
        total = 0.0
        for fereastra in loturi:
            n = int(fereastra.size(1)) - 1
            if not 0 < n <= ctx:
                raise ValueError(f"fereastra de {n + 1} simboluri nu încape în contextul {ctx}")
            loss = self.pierdere_simboluri(fereastra[:, :n], fereastra[:, 1 : n + 1])
            (loss / len(loturi)).backward()
            total += loss.item()
        norma = torch.nn.utils.clip_grad_norm_(self.retea.parameters(), 1.0)
        self.optimizator.step()
        return {"pierdere": total / len(loturi), "norma_gradient": float(norma)}

    def bucla_date(self, sir: Any, buget_secunde: float,
                   trage: Callable[[int, torch.Generator, float], torch.Tensor] | None = None,
                   samanta_loturi: int | None = None,
                   la_fiecare: Callable[[dict[str, Any]], str | None] | None = None,
                   secunde_intre_semnale: float = 60.0,
                   trepte: list[tuple[int, float]] | None = None) -> dict[str, Any]:
        """Copia lui `ModelTrepte.bucla`; `trage=None` = exact tragerea de acolo (`torch.randint`); `trepte=None` =
        ferestrele întregi (exact ca acolo)."""
        assert self.retea is not None and self.optimizator is not None
        ctx, k = self.setari["context"], self.k_bucata
        lungime = len(sir)
        if lungime <= ctx + k:
            raise ValueError("textul de antrenare e mai scurt decât contextul")
        generator = torch.Generator(device="cpu").manual_seed(self.samanta if samanta_loturi is None else samanta_loturi)
        prag_bucati = self.secunde_bucati(buget_secunde)
        self.retea.train()
        start = time.perf_counter()
        urmatorul_semnal = secunde_intre_semnale
        pe_faza = {f: {"pasi": 0, "simboluri": 0, "secunde": 0.0} for f in ("bucati", "simboluri")}
        pierderi_recente: list[float] = []
        ultim: dict[str, float] = {"pierdere": float("nan"), "norma_gradient": float("nan")}
        oprit = None
        rata = self.rata_invatare
        pasi = 0
        self.pozitii_trase: list[torch.Tensor] = []
        ctx_acum = context_dupa_ceas(trepte, 0.0, buget_secunde, ctx)
        pe_treapta: dict[str, dict[str, Any]] = {}
        if trepte:
            for c in [c for c, _ in trepte] + [ctx]:
                pe_treapta[str(c)] = {"lot": fereastra_treptei(self.lot, ctx, c, k, "simboluri")[0], "pasi": 0,
                                      "pasi_bucati": 0, "pasi_simboluri": 0, "simboluri": 0, "secunde": 0.0,
                                      "prima_secunda": None}

        def stare(secunde: float, faza: str) -> dict[str, Any]:
            return {"secunde": secunde, "faza": faza, "pasi": pasi, "rata": rata,
                    "pasi_bucati": pe_faza["bucati"]["pasi"], "pasi_simboluri": pe_faza["simboluri"]["pasi"],
                    "simboluri_vazute": pe_faza["bucati"]["simboluri"] + pe_faza["simboluri"]["simboluri"],
                    "pierdere": (sum(pierderi_recente) / len(pierderi_recente)) if pierderi_recente else float("nan"),
                    "pierdere_ultim_pas": ultim["pierdere"], "norma_gradient": ultim["norma_gradient"],
                    "context": ctx_acum}

        faza = "bucati" if prag_bucati > 0 else "simboluri"
        while True:
            acum = time.perf_counter() - start
            if acum >= buget_secunde or (self.pasi_max and pasi >= self.pasi_max):
                break
            faza = "bucati" if acum < prag_bucati else "simboluri"
            ctx_acum = context_dupa_ceas(trepte, acum, buget_secunde, ctx)
            lot_ef, lung = fereastra_treptei(self.lot, ctx, ctx_acum, k, faza)
            loturi = []
            for _ in range(self.adunare_loturi):
                if trage is None:
                    pozitii = torch.randint(lungime - ctx - k, (lot_ef,), generator=generator)
                else:
                    pozitii = trage(lot_ef, generator, acum)
                self.pozitii_trase.append(pozitii)
                loturi.append(torch.stack([torch.as_tensor(sir[int(p) : int(p) + lung]) for p in pozitii])
                              .to(self.dispozitiv, torch.long))
            rata = self.rata_dupa_ceas(acum, buget_secunde)
            t0 = time.perf_counter()
            ultim = self.pas_optimizator(loturi, faza, rata)
            pasi += 1
            simboluri_pas = self.adunare_loturi * lot_ef * ctx_acum
            durata_pas = time.perf_counter() - t0
            pe_faza[faza]["pasi"] += 1
            pe_faza[faza]["simboluri"] += simboluri_pas
            pe_faza[faza]["secunde"] += durata_pas
            if trepte:
                t = pe_treapta[str(ctx_acum)]
                t["pasi"] += 1
                t[f"pasi_{faza}"] += 1
                t["simboluri"] += simboluri_pas
                t["secunde"] += durata_pas
                if t["prima_secunda"] is None:
                    t["prima_secunda"] = round(acum, 3)
            pierderi_recente.append(ultim["pierdere"])
            if not math.isfinite(ultim["pierdere"]):
                oprit = f"pierderea nu e un număr finit la pasul {pasi} (faza {faza})"
                if la_fiecare is not None:
                    la_fiecare(stare(time.perf_counter() - start, faza))
                break
            dupa = time.perf_counter() - start
            if la_fiecare is not None and dupa >= urmatorul_semnal:
                motiv = la_fiecare(stare(dupa, faza))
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
            la_fiecare(stare(secunde, faza))
        r = {"pasi": pasi, "secunde_bucla": round(secunde, 2), "pe_faza": pe_faza,
             "simboluri_vazute": pe_faza["bucati"]["simboluri"] + pe_faza["simboluri"]["simboluri"],
             "pierdere_finala": ultim["pierdere"], "rata_la_final": rata, "oprit": oprit}
        if trepte:
            r["pe_treapta"] = pe_treapta
        return r


class Amestec:
    """Ponderile pe faze (una sau două) + numărătoarea ferestrelor trase în fiecare fază."""

    def __init__(self, tragere: TragereGrupe, ponderi_1: dict[str, float] | None,
                 ponderi_2: dict[str, float] | None = None, secunde_schimb: float | None = None) -> None:
        if ponderi_2 is not None and (ponderi_1 is None or secunde_schimb is None):
            raise ValueError("--amestec-2 cere --amestec și --minut-schimb")
        self.tragere = tragere
        self.ponderi = [ponderi_1, ponderi_2] if ponderi_2 is not None else [ponderi_1]
        self.secunde_schimb = secunde_schimb
        self.trase: list[list[np.ndarray]] = [[] for _ in self.ponderi]
        self._faza = -1

    def faza(self, secunde: float) -> int:
        return 1 if len(self.ponderi) == 2 and secunde >= float(self.secunde_schimb or 0) else 0

    def trage(self, lot: int, generator: torch.Generator, secunde: float) -> torch.Tensor:
        f = self.faza(secunde)
        if f != self._faza:
            self.tragere.seteaza_ponderi(self.ponderi[f])  # type: ignore[arg-type]
            self._faza = f
        pozitii, grupe = self.tragere.trage(lot, generator)
        self.trase[f].append(grupe)
        return pozitii

    def descriere(self) -> dict[str, Any]:
        faze = []
        for i, p in enumerate(self.ponderi):
            indici = np.concatenate(self.trase[i]) if self.trase[i] else np.zeros(0, dtype=np.int64)
            faze.append({"de_la_minutul": 0.0 if i == 0 else (self.secunde_schimb or 0) / 60.0,
                         "ponderi_cerute": p, "trase": numaratoare(self.tragere.grupe, indici)})
        toate = [x for t in self.trase for x in t]
        total = numaratoare(self.tragere.grupe, np.concatenate(toate) if toate else np.zeros(0, dtype=np.int64))
        return {"faze": faze, "trase_total": total}


# --- unealta --------------------------------------------------------------------------------------------------------

def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--reteta", type=int, choices=[0, 1], required=True)
    p.add_argument("--minute", type=float, default=60.0)
    p.add_argument("--k", type=int, default=4)
    p.add_argument("--minute-bucati", type=float, default=40.0)
    p.add_argument("--samanta", type=int, default=lt.SAMANTA)
    p.add_argument("--dispozitiv", choices=["cpu", "cuda"], default="cuda")
    p.add_argument("--iesire", required=True)
    p.add_argument("--straturi", type=int, default=12)
    p.add_argument("--capete", type=int, default=12)
    p.add_argument("--n-emb", type=int, default=768)
    p.add_argument("--context", type=int, default=512)
    p.add_argument("--lot", type=int, default=12)
    p.add_argument("--adunare", type=int, default=8)
    p.add_argument("--rata", type=float, default=lt.RATA_VARF)
    p.add_argument("--incalzire-minute", type=float, default=3.0)
    p.add_argument("--racire-minute", type=float, default=15.0)
    p.add_argument("--secunde-intre-randuri", type=float, default=60.0)
    p.add_argument("--fara-r1", action="store_true")
    p.add_argument("--fara-examene", action="store_true")
    p.add_argument("--memorie-max-gb", type=float, default=5.9)
    p.add_argument("--harta", default=HARTA)
    p.add_argument("--amestec", default=None, help="„natural” sau grupa=pondere,… (fără: exact ca laborator_trepte)")
    p.add_argument("--amestec-2", default=None)
    p.add_argument("--minut-schimb", type=float, default=None)
    p.add_argument("--martori", action="store_true", help="la sfârșit, martorii din unelte/martori_date.py")
    p.add_argument("--ferestre-trepte", default=None,
                   help="S168: „128:0.2,256:0.6” = ferestre scurte întâi, după ceas (fără: ferestrele întregi)")
    p.add_argument("--qk-norm", action="store_true",
                   help="S169: RMSNorm pe Q și K în fiecare strat (fără: atenția de azi, bit cu bit)")
    return p


def argumente(argv: list[str] | None = None) -> argparse.Namespace:
    a = parser().parse_args(argv)
    if a.reteta == 1 and (a.k < 2 or a.minute_bucati <= 0):
        raise SystemExit("rețeta 1 cere --k ≥ 2 și --minute-bucati > 0")
    if (a.amestec_2 is None) != (a.minut_schimb is None):
        raise SystemExit("--amestec-2 și --minut-schimb merg împreună")
    if a.amestec_2 is not None and a.amestec is None:
        raise SystemExit("--amestec-2 cere --amestec")
    if a.ferestre_trepte is not None:
        try:
            citeste_trepte(a.ferestre_trepte, a.context, a.k if a.reteta == 1 else 1)
        except ValueError as e:
            raise SystemExit(f"--ferestre-trepte: {e}") from e
    return a


def lungime_fereastra(setari: dict[str, Any]) -> int:
    """Cea mai lungă fereastră a buclei: context + k (faza pe bucăți) — aceeași margine ca `torch.randint` acolo."""
    return int(setari["context"]) + int(setari["k_bucata"])


def main(argv: list[str] | None = None) -> int:
    a = argumente(argv)
    iesire = Path(a.iesire)
    if not iesire.is_absolute():
        iesire = RADACINA / iesire
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu scriu peste el")
    harta = citeste_harta(a.harta)
    intervale = {g: harta["grupe"][g]["intervale"] for g in GRUPE}
    ponderi_1 = citeste_amestec(a.amestec, harta) if a.amestec is not None else None
    ponderi_2 = citeste_amestec(a.amestec_2, harta) if a.amestec_2 is not None else None

    if a.dispozitiv == "cuda":
        if not torch.cuda.is_available():
            raise SystemExit("placa nu e disponibilă (CUDA)")
        total = torch.cuda.get_device_properties(0).total_memory
        torch.cuda.set_per_process_memory_fraction(min(1.0, a.memorie_max_gb * 2**30 / total))

    from module.date_bucati import DateBucati
    from module.tokenizer_bpe import TokenizerBPE
    from unelte.banc_antrenare import versiuni

    setari = lt.setari_model(a)
    trepte = citeste_trepte(a.ferestre_trepte, setari["context"], setari["k_bucata"]) \
        if a.ferestre_trepte is not None else None
    model = ModelDate(qk_norm=a.qk_norm, **setari)
    date = DateBucati(str(RADACINA / lt.BUCATI), str(RADACINA / lt.VALIDARE), str(RADACINA / lt.TOKENIZER))
    model.tok = TokenizerBPE.incarca(model.cale_tokenizer)
    sir = model._sirul(date)
    if len(sir) != int(harta["simboluri_total"]):
        raise SystemExit(f"șirul are {len(sir)} simboluri, harta {harta['simboluri_total']}: nu sunt aceleași date")
    model._pregateste_reteaua()
    assert model.retea is not None
    tragere = TragereGrupe(intervale, lungime_fereastra(setari))
    amestec = Amestec(tragere, ponderi_1, ponderi_2, None if a.minut_schimb is None else a.minut_schimb * 60.0) \
        if ponderi_1 is not None else None
    iesire.mkdir(parents=True)
    citeste, verifica = lt.paznic()
    pe_placa = a.dispozitiv == "cuda"
    placa_max = {"memorie_mb": 0.0, "temperatura": 0.0}
    fisier_csv = (iesire / "progres.csv").open("w", newline="", encoding="utf-8")
    scriitor = csv.DictWriter(fisier_csv, fieldnames=lt.COLOANE + (["context"] if trepte else []))
    scriitor.writeheader()

    def placa_acum() -> dict[str, float] | None:
        smi = citeste() if pe_placa else None
        if smi:
            for cheie in placa_max:
                placa_max[cheie] = max(placa_max[cheie], smi[cheie])
        return smi

    def la_fiecare(s: dict[str, Any]) -> str | None:
        smi = placa_acum()
        rand = {"minut": round(s["secunde"] / 60, 2), "secunde": round(s["secunde"], 1), "faza": s["faza"],
                "pasi": s["pasi"], "pasi_bucati": s["pasi_bucati"], "pasi_simboluri": s["pasi_simboluri"],
                "simboluri_vazute": s["simboluri_vazute"], "eroare": round(s["pierdere"], 5),
                "eroare_ultim_pas": round(s["pierdere_ultim_pas"], 5),
                "norma_gradient": round(s["norma_gradient"], 4), "rata": f"{s['rata']:.3e}",
                "memorie_mb": smi["memorie_mb"] if smi else "", "temperatura": smi["temperatura"] if smi else ""}
        if trepte:
            rand["context"] = s["context"]
        scriitor.writerow(rand)
        fisier_csv.flush()
        treapta = f"ctx {s['context']:4d} " if trepte else ""
        print(f"[{s['secunde'] / 60:6.2f} min] {s['faza']:9s} {treapta}pași {s['pasi']:6d}  eroare {s['pierdere']:.4f}  "
              f"{(smi or {}).get('memorie_mb', '-')} MB {(smi or {}).get('temperatura', '-')} °C", flush=True)
        return verifica(smi)

    if pe_placa:
        torch.cuda.reset_peak_memory_stats()
    smi_inainte = citeste() if pe_placa else None
    print(f"S155 laboratorul datelor: rețeta ({a.reteta}), {a.minute} min, K = {setari['k_bucata']}, amestec "
          f"{ponderi_1 or 'ca laborator_trepte'}{f' → {ponderi_2} de la minutul {a.minut_schimb}' if ponderi_2 else ''}, "
          f"{f'ferestre în trepte {trepte}, ' if trepte else ''}"
          f"{f'QK-norm (+{model.parametri_qk_norm} parametri), ' if a.qk_norm else ''}"
          f"{sum(t.numel() for t in model.retea.parameters()):,} parametri, {a.dispozitiv}", flush=True)
    try:
        bucla = model.bucla_date(sir, a.minute * 60.0, trage=amestec.trage if amestec else None,
                                 samanta_loturi=a.samanta, la_fiecare=la_fiecare,
                                 secunde_intre_semnale=a.secunde_intre_randuri, trepte=trepte)
    finally:
        fisier_csv.close()
    if amestec is not None:
        desc_amestec = {"cerut": True, **amestec.descriere()}
    else:
        poz = torch.cat(model.pozitii_trase).numpy() if model.pozitii_trase else np.zeros(0, dtype=np.int64)
        desc_amestec = {"cerut": False, "nota": "fără --amestec: tragerea lui laborator_trepte (torch.randint)",
                        "trase_total": numaratoare(GRUPE, tragere.grupa_pozitiilor(poz, intervale))}
    rezultat: dict[str, Any] = {
        "ce_este": "S155 laboratorul datelor: rețeta laborator_trepte cu ponderi pe grupe de text "
                   "(nu intră în jurnal/interfață/export)",
        "reteta": a.reteta, "argumente": vars(a), "setari_model": {**setari, "cale_tokenizer": lt.TOKENIZER},
        "parametri": sum(t.numel() for t in model.retea.parameters()),
        "date": {**date.descriere(), "director": lt.BUCATI, "harta": a.harta,
                 "nota": "doar textul W2 (amestecul W2 tokenizat), fără conversații și fără hrană"},
        "ponderi_naturale": ponderi_naturale(harta), "amestec": desc_amestec,
        "ferestre_trepte": None if not trepte else {
            "cerute": a.ferestre_trepte,
            "trepte": [{"context": c, "pana_la_fractiunea": f, "pana_la_minutul": round(f * a.minute, 4)}
                       for c, f in trepte],
            "pe_treapta": bucla.get("pe_treapta")},
        "qk_norm": a.qk_norm, "parametri_qk_norm": model.parametri_qk_norm,
        "placa_inainte": smi_inainte, "bucla": bucla, "placa_max_nvidia_smi": placa_max if pe_placa else None,
    }
    if pe_placa:
        rezultat["memorie_pytorch"] = {"max_memory_allocated_mb": torch.cuda.max_memory_allocated() / 2**20,
                                       "max_memory_reserved_mb": torch.cuda.max_memory_reserved() / 2**20}
    rezultat["model"] = model.salveaza(str(iesire / "model"))
    rezultat["examene"] = None
    rezultat["martori"] = None
    if bucla["oprit"]:
        print(f"OPRIT: {bucla['oprit']}", file=sys.stderr)
    else:
        if not a.fara_examene:
            if pe_placa:
                torch.cuda.empty_cache()
            rezultat["examene"] = lt.examene(model, date, cu_r1=not a.fara_r1)
            placa_acum()
        if a.martori:
            from unelte import martori_date

            rezultat["martori"] = martori_date.masoara_model(model)
            placa_acum()
    rezultat["versiuni"] = versiuni(torch.device(a.dispozitiv))
    (iesire / "rezultat.json").write_text(json.dumps(rezultat, ensure_ascii=False, indent=1), encoding="utf-8")
    ex = rezultat.get("examene") or {}
    print(json.dumps({"iesire": iesire.as_posix(), "pasi": bucla["pasi"], "simboluri_vazute": bucla["simboluri_vazute"],
                      **({"pe_treapta": {c: {"pasi": t["pasi"], "simboluri": t["simboluri"]}
                                         for c, t in bucla["pe_treapta"].items()}} if trepte else {}),
                      "pierdere_finala": bucla["pierdere_finala"], "oprit": bucla["oprit"],
                      "trase": desc_amestec["trase_total"]["parti"],
                      "romana_bpb": (ex.get("romana") or {}).get("romana_bpb"),
                      "val_bpb": (ex.get("examen_bpb") or {}).get("val_bpb"),
                      "martori": {k: v.get("biti_pe_octet") for k, v in (rezultat["martori"] or {}).get("martori", {}).items()},
                      "placa_max": placa_max if pe_placa else None}, ensure_ascii=False))
    return 2 if bucla["oprit"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
