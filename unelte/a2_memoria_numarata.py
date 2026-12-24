"""S229 (C-210 A-2): „memoria numărată la ieșire” — un tabel de numărări „ce simbol urmează” lângă model, doar pe procesor.

Modelul nu se antrenează și nu se schimbă. La fiecare simbol notat:
    p_amestec = (1 − λ) · p_model + λ · q_tabel
unde q_tabel vine din numărări după contexte de 1 … 4 simboluri (vocabularul Kronos), cu coborâre la contextul mai scurt
(netezire Dirichlet ierarhică, un singur α):
    q_0(w)   = (c(w) + 1) / (N + V)
    q_k(w|h) = (c(h, w) + α · q_{k−1}(w|h')) / (c(h) + α)      (h' = h fără simbolul cel mai vechi; c(h) = 0 → q_{k−1})
Fiecare q_k e o distribuție întreagă (suma 1), deci și amestecul; la λ = 0 nota e exact a modelului.

Tabelul T1 se numără din TEXTUL DE ÎNVĂȚARE al brațului A: ferestrele pachetului (primele `--vazute`, cât a văzut noaptea 1),
fiecare de `--lungime` simboluri din șirul unic. O pereche (context, simbol) se numără o dată pentru FIECARE fereastră care o
cuprinde întreagă (numărul de „vederi”, ca la învățare). Ca să încapă pe procesor, se țin doar contextele și perechile care
apar în textele notate (proba + reglajul): pentru fiecare dintre ele numărarea e exactă; cele care nu apar nu se cer.

T2 (opțional, `--t2`): T1 + textul scris de oameni din șir (surse alese din hartă) pe care NICIO fereastră văzută nu l-a atins
(o pereche intră doar dacă toate simbolurile ei sunt neatinse și în aceeași sursă).

Comenzi:
  reglaj   — doar textul de reglaj: de unde, câte litere, suma (fără model, fără cifre).
  ruleaza  --model lucru/os/S228_bratA/model.pt --sha <sha256> --pachet lucru/pachet_os/S225_A_v1_t304
           --sir lucru/bucati/w2conv_kc1_be12 --vazute 2807136 --iesire lucru/a2/s229.json [--t2] [--procese 8]
           Refuză dacă ieșirea există.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

V_BITI = 14  # vocabularul Kronos are 2^14 = 16.384 simboluri
ORDIN_MAX = 4
VAZUT_LUNG = 12
BAZA_HASH = np.uint64(0x9E3779B97F4A7C15)
GRILA_ALFA = (1.0, 4.0, 16.0, 64.0, 256.0)
GRILA_LAMBDA = (0.005, 0.01, 0.02, 0.03, 0.05, 0.07, 0.1, 0.15, 0.2, 0.3, 0.4)
CARACTERE_EXAMEN = 100_000
CARACTERE_REGLAJ = 50_000
SURSE_T2 = ("wikipedia_ro", "fineweb2_ro", "wikisource_ro")
FELURI = ("continuare", "inceput", "nume", "cifre", "altele")


# --- cheile contextelor ---------------------------------------------------------------------------------------------

def chei_context(t: np.ndarray, poz: np.ndarray, k: int) -> np.ndarray:
    """Pentru fiecare poziție p: simbolurile t[p−k … p−1] puse într-un int64 (t[p−1] în biții de jos)."""
    t = t.astype(np.int64, copy=False)
    cheie = np.zeros(len(poz), dtype=np.int64)
    for i in range(1, k + 1):
        cheie |= t[poz - i] << (V_BITI * (i - 1))
    return cheie


def hash_context(t: np.ndarray, poz: np.ndarray, k: int = VAZUT_LUNG) -> np.ndarray:
    """Un hash de 64 de biți al simbolurilor t[p−k … p−1] (pentru „contextul de 12 a mai fost văzut?”)."""
    u = t.astype(np.uint64, copy=False)
    h = np.zeros(len(poz), dtype=np.uint64)
    with np.errstate(over="ignore"):
        for i in range(k, 0, -1):
            h = h * BAZA_HASH + (u[poz - i] + np.uint64(1))
    return h


# --- ce se cere din numărare: contextele și perechile textelor notate ------------------------------------------------

class Cereri:
    """Toate pozițiile notate (din toate textele), cu indicii lor în listele de contexte și perechi cerute."""

    def __init__(self, secvente: list[np.ndarray], notate: list[np.ndarray]) -> None:
        self.n = int(sum(len(x) for x in notate))
        w = []
        self.ordin_max = np.zeros(self.n, dtype=np.int64)
        chei = {k: np.full(self.n, -1, dtype=np.int64) for k in range(1, ORDIN_MAX + 1)}
        h12 = np.zeros(self.n, dtype=np.uint64)
        are12 = np.zeros(self.n, dtype=bool)
        j = 0
        for s, p in zip(secvente, notate):
            s = np.asarray(s, dtype=np.int64)
            p = np.asarray(p, dtype=np.int64)
            m = len(p)
            w.append(s[p])
            self.ordin_max[j:j + m] = np.minimum(p, ORDIN_MAX)
            for k in range(1, ORDIN_MAX + 1):
                ok = p >= k
                chei[k][j:j + m][ok] = chei_context(s, p[ok], k)
            ok = p >= VAZUT_LUNG
            h12[j:j + m][ok] = hash_context(s, p[ok])
            are12[j:j + m] = ok
            j += m
        self.w = np.concatenate(w) if w else np.zeros(0, dtype=np.int64)
        self.ctx: dict[int, np.ndarray] = {}
        self.ctx_idx: dict[int, np.ndarray] = {}
        self.per: dict[int, np.ndarray] = {}
        self.per_idx: dict[int, np.ndarray] = {}
        for k in range(1, ORDIN_MAX + 1):
            ok = chei[k] >= 0
            uniq, inv = np.unique(chei[k][ok], return_inverse=True)
            idx = np.full(self.n, -1, dtype=np.int64)
            idx[ok] = inv
            self.ctx[k], self.ctx_idx[k] = uniq, idx
            pk = np.where(ok, idx * (1 << V_BITI) + self.w, -1)
            uniq_p, inv_p = np.unique(pk[ok], return_inverse=True)
            pidx = np.full(self.n, -1, dtype=np.int64)
            pidx[ok] = inv_p
            self.per[k], self.per_idx[k] = uniq_p, pidx
        self.h12 = h12
        self.are12 = are12
        self.h12_cerute = np.unique(h12[are12])

    def pentru_lucrator(self) -> dict[str, Any]:
        return {"ctx": self.ctx, "per": self.per, "h12": self.h12_cerute}


# --- numărarea pe o bucată a șirului ----------------------------------------------------------------------------------

def numara(t: np.ndarray, start: int, a: int, b: int, inceputuri: np.ndarray, lungime: int, cer: dict[str, Any],
           om: np.ndarray | None = None) -> dict[str, Any]:
    """Numără pozițiile p ∈ [a, b) ale șirului; `t` are simbolurile șirului de la `start` (start ≤ a − VAZUT_LUNG − 1,
    sau 0). `inceputuri` = începuturile ferestrelor văzute (sortate). `om` (opțional, bool, aliniat cu `t`) = simbolul e
    într-o sursă T2. Întoarce numărările T1 (și T2 dacă `om`) pentru contextele/perechile cerute."""
    V = 1 << V_BITI
    a = max(a, start + VAZUT_LUNG + 1)
    if b <= a:
        return {}
    baza = a - VAZUT_LUNG - lungime - 1  # cel mai mic x pentru C[x]
    sel = inceputuri[(inceputuri >= baza) & (inceputuri < b)] - baza
    C = np.cumsum(np.bincount(sel, minlength=b - baza)).astype(np.int64)  # C[x − baza] = #începuturi în [baza, x]

    def Cx(x: np.ndarray) -> np.ndarray:
        return C[x - baza]

    poz = np.arange(a, b, dtype=np.int64)
    lt = poz - start  # indicii în t
    w = t[lt].astype(np.int64)
    rez: dict[str, Any] = {}
    if om is not None:
        x = np.arange(a - ORDIN_MAX, b, dtype=np.int64)
        acoperit = Cx(x) - Cx(x - lungime)  # câte ferestre ating simbolul x
        liber = ((acoperit == 0) & om[x - start]).astype(np.int64)
        Z = np.concatenate([[0], np.cumsum(liber)])  # Z[i] = suma pe primele i din x

        def tot_liber(k: int) -> np.ndarray:  # simbolurile p−k … p toate neatinse și în surse T2
            hi = poz - (a - ORDIN_MAX) + 1
            return (Z[hi] - Z[hi - k - 1]) == k + 1
    # unigramele
    g0 = (Cx(poz) - Cx(poz - lungime)).astype(np.float64)
    rez["uni"] = np.bincount(w, weights=g0, minlength=V)
    rez["uni_N"] = float(g0.sum())
    if om is not None:
        l0 = tot_liber(0)
        rez["uni2"] = np.bincount(w[l0], minlength=V).astype(np.float64)
        rez["uni2_N"] = float(l0.sum())
        rez["t2_simboluri"] = int(l0.sum())
    for k in range(1, ORDIN_MAX + 1):
        g = (Cx(poz - k) - Cx(poz - lungime)).astype(np.float64)
        chei = chei_context(t, lt, k)
        ctx = cer["ctx"][k]
        i = np.searchsorted(ctx, chei)
        i[i >= len(ctx)] = 0
        ok = (ctx[i] == chei) if len(ctx) else np.zeros(len(chei), dtype=bool)
        ii, gg, ww = i[ok], g[ok], w[ok]
        rez[f"ctx{k}"] = np.bincount(ii, weights=gg, minlength=len(ctx))
        per = cer["per"][k]
        pk = ii * V + ww
        j = np.searchsorted(per, pk)
        j[j >= len(per)] = 0
        okp = (per[j] == pk) if len(per) else np.zeros(len(pk), dtype=bool)
        rez[f"per{k}"] = np.bincount(j[okp], weights=gg[okp], minlength=len(per))
        if om is not None:
            lk = tot_liber(k)[ok]
            rez[f"ctx2_{k}"] = np.bincount(ii[lk], minlength=len(ctx)).astype(np.float64)
            rez[f"per2_{k}"] = np.bincount(j[okp & lk], minlength=len(per)).astype(np.float64)
    # contextul de 12: a apărut în vreo fereastră văzută? (fereastra cuprinde t[p−12 … p−1])
    g12 = Cx(poz - VAZUT_LUNG) - Cx(poz - lungime - 1)
    h = hash_context(t, lt)
    h12 = cer["h12"]
    i = np.searchsorted(h12, h)
    i[i >= len(h12)] = 0
    ok = (h12[i] == h) & (g12 > 0) if len(h12) else np.zeros(len(h), dtype=bool)
    rez["h12_gasite"] = np.unique(h[ok])
    rez["pozitii"] = int(b - a)
    return rez


def aduna(rezultate: list[dict[str, Any]]) -> dict[str, Any]:
    tot: dict[str, Any] = {}
    for r in rezultate:
        for c, v in r.items():
            if c == "h12_gasite":
                tot.setdefault(c, []).append(v)
            elif c in tot:
                tot[c] = tot[c] + v
            else:
                tot[c] = v.copy() if isinstance(v, np.ndarray) else v
    if "h12_gasite" in tot:
        tot["h12_gasite"] = np.unique(np.concatenate(tot["h12_gasite"]))
    return tot


# --- tabelul: probabilitatea simbolului adevărat ----------------------------------------------------------------------

def q_tabel(cer: Cereri, num: dict[str, Any], alfa: float, t2: bool = False) -> np.ndarray:
    """q(w | context) pentru fiecare poziție notată (simbolul adevărat), cu coborâre Dirichlet."""
    V = 1 << V_BITI
    uni =num["uni"] + (num["uni2"] if t2 else 0.0)
    N = num["uni_N"] + (num["uni2_N"] if t2 else 0.0)
    q = (uni[cer.w] + 1.0) / (N + V)
    for k in range(1, ORDIN_MAX + 1):
        ok = cer.ordin_max >= k
        ch = num[f"ctx{k}"][cer.ctx_idx[k][ok]]
        chw = num[f"per{k}"][cer.per_idx[k][ok]]
        if t2:
            ch = ch + num[f"ctx2_{k}"][cer.ctx_idx[k][ok]]
            chw = chw + num[f"per2_{k}"][cer.per_idx[k][ok]]
        nou = q.copy()
        nou[ok] = (chw + alfa * q[ok]) / (ch + alfa)
        q = nou
    return q


def biti_amestec(logp_model: np.ndarray, q: np.ndarray, lam: float) -> np.ndarray:
    """−log2 din (1 − λ)·p + λ·q, pe poziție; la λ = 0 exact −log2 p (fără exp/log în plus)."""
    if lam == 0:
        return -logp_model / math.log(2)
    p = np.exp(logp_model)
    return -np.log2((1.0 - lam) * p + lam * q)


# --- textele: româna (examenul), reglajul, N1 ---------------------------------------------------------------------

def texte_romana(caractere: int = CARACTERE_EXAMEN) -> dict[str, str]:
    from module.examen_romana import VALIDARI_ROMANA_CURAT
    from unelte.validari_text import inceput_de_text
    return {n: inceput_de_text(RADACINA / c, caractere) for n, c in VALIDARI_ROMANA_CURAT.items()}


def taie_texte_intregi(text: str, caractere: int) -> str:
    from unelte.validari_text import SEPARATOR
    if len(text) <= caractere:
        return text
    capat = text.rfind(SEPARATOR, 0, caractere)
    if capat > caractere // 2:
        return text[:capat]
    return text[: text.rfind("\n", 0, caractere) + 1] or text[:caractere]


def texte_reglaj(caractere: int = CARACTERE_REGLAJ) -> dict[str, dict[str, Any]]:
    """Din fiecare validare curată a românei: textul de DUPĂ bucata examenului (primele 100.000 de litere, tăiate la text
    întreg), următoarele ~`caractere` litere, tot tăiate la text întreg. Nu e în învățare (validare) și nu e în examen."""
    from module.examen_romana import VALIDARI_ROMANA_CURAT
    from unelte.validari_text import SEPARATOR, inceput_de_text
    rez = {}
    for n, c in VALIDARI_ROMANA_CURAT.items():
        exam = inceput_de_text(RADACINA / c, CARACTERE_EXAMEN)
        with (RADACINA / c).open(encoding="utf-8") as f:
            tot = f.read(len(exam) + caractere + 50_000)
        if not tot.startswith(exam):
            raise RuntimeError(f"{c}: începutul nu e bucata examenului")
        rest = tot[len(exam):]
        if rest.startswith(SEPARATOR):
            rest = rest[len(SEPARATOR):]
        bucata = taie_texte_intregi(rest, caractere)
        rez[n] = {"fisier": c, "de_la_litera": len(tot) - len(rest), "litere": len(bucata),
                  "octeti": len(bucata.encode("utf-8")),
                  "sha256": hashlib.sha256(bucata.encode("utf-8")).hexdigest(), "text": bucata}
    return rez


def logp_text(model: Any, ids: list[int]) -> tuple[np.ndarray, np.ndarray]:
    """log p (nats) al fiecărui simbol 1 … n−1, cu EXACT bucățile din ModelGPT.biti_pentru (ctx simboluri, fără suprapunere),
    și indicele bucății (pentru jumătăți)."""
    import torch
    import torch.nn.functional as F
    idx = torch.tensor(ids, dtype=torch.long)
    ctx = model.setari["context"]
    lp = np.zeros(len(ids) - 1, dtype=np.float64)
    buc = np.zeros(len(ids) - 1, dtype=np.int64)
    model.retea.eval()
    starturi = list(range(0, len(ids) - 1, ctx))
    with torch.no_grad():
        for j0 in range(0, len(starturi), 16):
            grup = starturi[j0:j0 + 16]
            intregi = [s for s in grup if s + ctx + 1 <= len(ids)]
            for g in ([intregi] if intregi else []) + [[s] for s in grup if s + ctx + 1 > len(ids)]:
                n = min(ctx, len(ids) - 1 - g[0])
                x = torch.stack([idx[s:s + n] for s in g])
                y = torch.stack([idx[s + 1:s + n + 1] for s in g])
                with model._autocast():
                    logits = model.retea(x, None)
                l = F.log_softmax(logits.float(), dim=-1).gather(-1, y.unsqueeze(-1)).squeeze(-1).double().numpy()
                for r, s in enumerate(g):
                    lp[s:s + n] = l[r]
                    buc[s:s + n] = s // ctx
    return lp, buc


def logp_raspuns(model: Any, p: dict[str, Any]) -> tuple[np.ndarray, np.ndarray, int]:
    """Ca unelte.examen_ec1.biti_raspuns: (simbolurile ferestrei, log p ale ultimelor n, octeții răspunsului)."""
    import torch
    import torch.nn.functional as F
    from unelte.examen_ec1 import parti, simboluri_notate
    ids, n = simboluri_notate(model.tok, p, model.setari["context"])
    x = torch.tensor([ids[:-1]], dtype=torch.long)
    y = torch.tensor(ids[1:], dtype=torch.long)
    with torch.no_grad():
        logits = model.retea(x, None)[0].float()
    lp = F.log_softmax(logits[-n:], dim=-1).gather(-1, y[-n:].unsqueeze(-1)).squeeze(-1).double().numpy()
    return np.asarray(ids, dtype=np.int64), lp, len(parti(p)[1].encode("utf-8"))


# --- felul simbolului (unde ajută) ------------------------------------------------------------------------------------

def fel_simbol(tok_text: list[str], ids: np.ndarray, p: int) -> str:
    s = tok_text[int(ids[p])]
    if any(ch.isdigit() for ch in s):
        return "cifre"
    inainte = tok_text[int(ids[p - 1])] if p > 0 else "\n"
    incepe = s[:1].isspace() or inainte[-1:].isspace()
    litera = next((ch for ch in s if not ch.isspace()), "")
    if not litera.isalpha():
        return "altele"
    if not incepe:
        return "continuare"
    # nume: literă mare la început de cuvânt, dar nu la început de propoziție
    prec = (inainte + s[: len(s) - len(s.lstrip())]).rstrip()
    j = p - 1
    while not prec and j > 0:
        j -= 1
        prec = tok_text[int(ids[j])].rstrip()
    if litera.isupper() and prec[-1:] not in (".", "!", "?", ":", "\"", "„", "”", "»", "«", "") and not prec.endswith(">"):
        return "nume"
    return "inceput"


# --- rularea -------------------------------------------------------------------------------------------------------

def _lucrator(arg: tuple) -> dict[str, Any]:
    sir, bucata, inceputuri_cale, lungime, cer_cale, intervale_om = arg
    import pickle
    with open(cer_cale, "rb") as f:
        cer = pickle.load(f)
    inceputuri = np.load(inceputuri_cale, mmap_mode="r")
    a, b = int(bucata["inceput"]), int(bucata["inceput"]) + int(bucata["simboluri"])
    margine = VAZUT_LUNG + 1
    start = max(0, a - margine)
    t = citeste_sir(Path(sir), start, b)
    om = None
    if intervale_om is not None:
        om = np.zeros(len(t), dtype=bool)
        for lo, hi in intervale_om:
            l, h = max(lo, start), min(hi, b)
            if l < h:
                om[l - start:h - start] = True
    lo = np.searchsorted(inceputuri, a - VAZUT_LUNG - lungime - 2)
    hi = np.searchsorted(inceputuri, b)
    t0 = time.time()
    r = numara(t, start, a, b, np.asarray(inceputuri[lo:hi]), lungime, cer, om)
    r["secunde_bucata"] = time.time() - t0
    return r


def citeste_sir(sir: Path, a: int, b: int) -> np.ndarray:
    """Simbolurile [a, b) ale șirului unic (int16 little-endian, pe bucăți după index.json)."""
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    parti = []
    for bu in index["bucati"]:
        lo, n = int(bu["inceput"]), int(bu["simboluri"])
        l, h = max(a, lo), min(b, lo + n)
        if l < h:
            m = np.memmap(sir / bu["fisier"], dtype="<i2", mode="r")
            parti.append(np.asarray(m[l - lo:h - lo]).astype(np.int64))
    return np.concatenate(parti)


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for bu in iter(lambda: f.read(1 << 22), b""):
            h.update(bu)
    return h.hexdigest()


def bpb(biti: np.ndarray, octeti: int, biti_primul: float = 0.0) -> float:
    return float((biti_primul + biti.sum()) / octeti)


def ruleaza(args: argparse.Namespace) -> dict[str, Any]:
    import pickle
    import torch
    from multiprocessing import Pool
    from unelte import pachet_os as po
    from unelte.examen_ec1 import SET, citeste_jsonl
    from unelte.martori_date import incarca

    iesire = Path(args.iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu rulez a doua oară")
    lucru = iesire.parent / (iesire.stem + "_lucru")
    lucru.mkdir(parents=True, exist_ok=True)
    T0 = time.time()

    def spune(*x: Any) -> None:
        print(time.strftime("%H:%M:%S"), *x, flush=True)

    torch.set_num_threads(max(1, (os.cpu_count() or 2) - 2))
    sha = sha256(Path(args.model))
    if sha != args.sha:
        raise SystemExit(f"modelul are suma {sha}, nu {args.sha}: nimic notat")
    model = incarca(args.model, "cpu")
    assert not model._are_pozitii()
    tok = model.tok
    V = tok.marime
    assert V == 1 << V_BITI, V
    tok_text = [tok.decodeaza([i]) for i in range(V)]
    biti_primul = math.log2(V)

    # 1) textele și log p ale modelului
    spune("model: log p pe română, reglaj, N1")
    t = time.time()
    rom = texte_romana()
    reg = texte_reglaj()
    seturi: dict[str, dict[str, Any]] = {}
    for nume, text in rom.items():
        ids = tok.codifica(text)
        lp, buc = logp_text(model, ids)
        seturi[f"romana/{nume}"] = {"ids": np.asarray(ids), "poz": np.arange(1, len(ids)), "lp": lp, "buc": buc,
                                    "octeti": len(text.encode("utf-8")), "primul": True}
    for nume, d in reg.items():
        ids = tok.codifica(d["text"])
        lp, buc = logp_text(model, ids)
        seturi[f"reglaj/{nume}"] = {"ids": np.asarray(ids), "poz": np.arange(1, len(ids)), "lp": lp, "buc": buc,
                                    "octeti": d["octeti"], "primul": True}
    perechi = citeste_jsonl(RADACINA / SET)
    for p in perechi:
        ids, lp, o = logp_raspuns(model, p)
        seturi[f"n1/{p['id']}"] = {"ids": ids, "poz": np.arange(len(ids) - len(lp), len(ids)), "lp": lp,
                                   "buc": np.zeros(len(lp), dtype=np.int64), "octeti": o, "primul": False,
                                   "fel_n1": p["fel"]}
    secunde_model = time.time() - t
    spune(f"model gata în {secunde_model:.0f} s; {len(seturi)} secvențe")

    nume_seturi = list(seturi)
    cer = Cereri([seturi[n]["ids"] for n in nume_seturi], [seturi[n]["poz"] for n in nume_seturi])
    felii = {}
    j = 0
    for n in nume_seturi:
        m = len(seturi[n]["poz"])
        felii[n] = slice(j, j + m)
        j += m
    lp_tot = np.concatenate([seturi[n]["lp"] for n in nume_seturi])
    spune(f"cereri: {cer.n} poziții; contexte " + ", ".join(f"{k}: {len(cer.ctx[k])}" for k in cer.ctx)
          + "; perechi " + ", ".join(f"{k}: {len(cer.per[k])}" for k in cer.per))

    # 2) numărarea
    t = time.time()
    fe = po.citeste_ferestre(Path(args.pachet) / "ferestre.bin")
    inceputuri = np.sort(fe["inceputuri"][: args.vazute])
    if len(inceputuri) != args.vazute:
        raise SystemExit(f"pachetul are doar {len(fe['inceputuri'])} ferestre")
    np.save(lucru / "inceputuri.npy", inceputuri)
    with open(lucru / "cereri.pkl", "wb") as f:
        pickle.dump(cer.pentru_lucrator(), f)
    sir = Path(args.sir)
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    intervale_om = None
    if args.t2:
        harta = json.loads((RADACINA / args.harta).read_text(encoding="utf-8"))
        intervale_om = [(int(s["simbol_inceput"]), int(s["simbol_sfarsit"])) for s in harta["surse"]
                        if s["sursa"] in SURSE_T2]
        assert len(intervale_om) == len(SURSE_T2), intervale_om
    sarcini = [(str(sir), bu, str(lucru / "inceputuri.npy"), args.lungime, str(lucru / "cereri.pkl"), intervale_om)
               for bu in index["bucati"]]
    with Pool(args.procese) as pool:
        bucati = []
        for i, r in enumerate(pool.imap_unordered(_lucrator, sarcini)):
            bucati.append(r)
            spune(f"bucata {i + 1}/{len(sarcini)} ({r.get('secunde_bucata', 0):.0f} s)")
    num = aduna(bucati)
    secunde_numarare = time.time() - t
    spune(f"numărare gata în {secunde_numarare / 60:.1f} min; poziții {num['pozitii']}")

    # 3) grila pe reglaj, apoi notele
    vazut = np.zeros(cer.n, dtype=bool)
    if len(num["h12_gasite"]):
        i = np.searchsorted(num["h12_gasite"], cer.h12)
        i[i >= len(num["h12_gasite"])] = 0
        vazut = cer.are12 & (num["h12_gasite"][i] == cer.h12)

    def nota(prefix: str, biti: np.ndarray, masca: np.ndarray | None = None) -> float:
        b_tot = o_tot = 0.0
        for n in nume_seturi:
            if not n.startswith(prefix):
                continue
            s = seturi[n]
            bb = biti[felii[n]]
            if masca is not None:
                bb = bb[masca[felii[n]]]
            b_tot += bb.sum() + (biti_primul if s["primul"] and masca is None else 0.0)
            o_tot += s["octeti"]
        return b_tot / o_tot

    def biti_pe(prefix: str, biti: np.ndarray, masca: np.ndarray) -> tuple[float, int]:
        idx = np.concatenate([np.arange(cer.n)[felii[n]] for n in nume_seturi if n.startswith(prefix)])
        idx = idx[masca[idx]]
        return float(biti[idx].sum()), int(len(idx))

    rez_tab: dict[str, Any] = {}
    for tab, t2 in (("T1", False),) + ((("T2", True),) if args.t2 else ()):
        grila = []
        qs = {}
        for alfa in GRILA_ALFA:
            q = q_tabel(cer, num, alfa, t2)
            qs[alfa] = q
            for lam in GRILA_LAMBDA:
                grila.append({"alfa": alfa, "lambda": lam, "reglaj_bpb": nota("reglaj/", biti_amestec(lp_tot, q, lam))})
        cel = min(grila, key=lambda g: g["reglaj_bpb"])
        q = qs[cel["alfa"]]
        b0 = biti_amestec(lp_tot, q, 0.0)
        b1 = biti_amestec(lp_tot, q, cel["lambda"])
        r: dict[str, Any] = {"ales": cel, "grila": grila,
                             "reglaj_bpb_model": nota("reglaj/", b0), "reglaj_bpb_amestec": cel["reglaj_bpb"]}
        rom0, rom1 = nota("romana/", b0), nota("romana/", b1)
        r["romana_model"], r["romana_amestec"] = rom0, rom1
        r["castig_romana_procente"] = 100 * (rom0 - rom1) / rom0
        r["pe_text"] = {n.split("/")[1]: {"model": nota(n, b0), "amestec": nota(n, b1)} for n in nume_seturi
                        if n.startswith("romana/")}
        # jumătățile: bucățile pare / impare (de câte 512 simboluri), pe toate cele trei texte
        par = np.zeros(cer.n, dtype=bool)
        for n in nume_seturi:
            par[felii[n]] = seturi[n]["buc"] % 2 == 0
        jum = {}
        for nume_j, m in (("pare", par), ("impare", ~par)):
            x0, c0 = biti_pe("romana/", b0, m)
            x1, _ = biti_pe("romana/", b1, m)
            jum[nume_j] = {"simboluri": c0, "castig_procente": 100 * (x0 - x1) / x0}
        r["jumatati"] = jum
        r["zgomot_procente"] = abs(jum["pare"]["castig_procente"] - jum["impare"]["castig_procente"])
        n10, n11 = nota("n1/", b0), nota("n1/", b1)
        r["N1_model"], r["N1_amestec"], r["N1_diferenta"] = n10, n11, n11 - n10
        # văzut / nevăzut și „unde ajută” (doar română)
        rom_idx = np.concatenate([np.arange(cer.n)[felii[n]] for n in nume_seturi if n.startswith("romana/")])
        vz = {}
        for nume_v, m in (("vazut", vazut), ("nevazut", cer.are12 & ~vazut)):
            mm = np.zeros(cer.n, dtype=bool)
            mm[rom_idx] = m[rom_idx]
            x0, c0 = biti_pe("romana/", b0, mm)
            x1, _ = biti_pe("romana/", b1, mm)
            vz[nume_v] = {"simboluri": c0, "biti_model": x0, "biti_amestec": x1,
                          "castig_procente": 100 * (x0 - x1) / x0 if x0 else None}
        r["vazut_nevazut"] = vz
        r["unde_ajuta"] = {}
        if tab == "T1":
            fel = np.empty(cer.n, dtype=object)
            for n in nume_seturi:
                if n.startswith("romana/"):
                    s = seturi[n]
                    fel[felii[n]] = [fel_simbol(tok_text, s["ids"], int(p)) for p in s["poz"]]
            rez_tab["_fel"] = fel
        fel = rez_tab["_fel"]
        for f in FELURI:
            mm = np.zeros(cer.n, dtype=bool)
            mm[rom_idx] = fel[rom_idx] == f
            x0, c0 = biti_pe("romana/", b0, mm)
            x1, _ = biti_pe("romana/", b1, mm)
            r["unde_ajuta"][f] = {"simboluri": c0, "biti_model": x0, "biti_amestec": x1,
                                  "castig_procente": 100 * (x0 - x1) / x0 if x0 else None}
        rez_tab[tab] = r
        spune(f"{tab}: α {cel['alfa']} λ {cel['lambda']}; română {rom0:.6f} → {rom1:.6f} "
              f"({r['castig_romana_procente']:.3f} %, zgomot {r['zgomot_procente']:.3f}); N1 {n10:.4f} → {n11:.4f}")
    rez_tab.pop("_fel", None)

    # 4) costul: memoria tabelului ținut, viteza căutării simbol cu simbol
    octeti_tab = sum(v.nbytes for v in cer.ctx.values()) + sum(v.nbytes for v in cer.per.values()) + sum(
        v.nbytes for c, v in num.items() if isinstance(v, np.ndarray) and c != "h12_gasite")
    alfa = rez_tab["T1"]["ales"]["alfa"]
    s = seturi[nume_seturi[0]]
    ids = s["ids"]
    t = time.perf_counter()
    nr = min(2000, len(ids) - ORDIN_MAX - 1)
    for p in range(ORDIN_MAX, ORDIN_MAX + nr):
        w = int(ids[p])
        q = (num["uni"][w] + 1.0) / (num["uni_N"] + V)
        for k in range(1, ORDIN_MAX + 1):
            ch = int(chei_context(ids, np.array([p]), k)[0])
            i = int(np.searchsorted(cer.ctx[k], ch))
            if i < len(cer.ctx[k]) and cer.ctx[k][i] == ch:
                pk = i * V + w
                jj = int(np.searchsorted(cer.per[k], pk))
                chw = num[f"per{k}"][jj] if jj < len(cer.per[k]) and cer.per[k][jj] == pk else 0.0
                q = (chw + alfa * q) / (num[f"ctx{k}"][i] + alfa)
    ms_simbol = (time.perf_counter() - t) * 1000 / nr

    rez = {
        "ce_este": "S229 A-2: memoria numărată la ieșire, pe modelul nopții 1 a brațului A (doar procesor)",
        "model": args.model, "sha256_model": sha, "sha256_model_dupa": sha256(Path(args.model)),
        "pachet": args.pachet, "sha256_ferestre": sha256(Path(args.pachet) / "ferestre.bin"),
        "sir": args.sir, "vazute": args.vazute, "lungime_fereastra": args.lungime,
        "reglaj": {n: {k: v for k, v in d.items() if k != "text"} for n, d in reg.items()},
        "grila": {"alfa": GRILA_ALFA, "lambda": GRILA_LAMBDA}, "ordin_max": ORDIN_MAX,
        "cereri": {"pozitii": cer.n, "contexte": {k: int(len(v)) for k, v in cer.ctx.items()},
                   "perechi": {k: int(len(v)) for k, v in cer.per.items()}},
        "numarare": {"pozitii_sir": num["pozitii"], "vederi_unigrame": num["uni_N"],
                     "t2_simboluri": num.get("t2_simboluri")},
        "rezultate": rez_tab,
        "cost": {"octeti_tabel_tinut": int(octeti_tab), "gb_tabel_tinut": octeti_tab / 1e9,
                 "secunde_numarare": round(secunde_numarare, 1), "secunde_model": round(secunde_model, 1),
                 "ms_pe_simbol_cautare": ms_simbol, "procese": args.procese},
        "secunde_total": round(time.time() - T0, 1),
    }
    iesire.write_bytes(json.dumps(rez, ensure_ascii=False, indent=1, default=float).encode("utf-8"))
    spune(f"scris {iesire}")
    return rez


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comanda", required=True)
    sub.add_parser("reglaj")
    r = sub.add_parser("ruleaza")
    r.add_argument("--model", required=True)
    r.add_argument("--sha", required=True)
    r.add_argument("--pachet", required=True)
    r.add_argument("--sir", required=True)
    r.add_argument("--vazute", type=int, required=True)
    r.add_argument("--lungime", type=int, default=516)
    r.add_argument("--harta", default="lucru/laborator/harta_surse_w2.json")
    r.add_argument("--t2", action="store_true")
    r.add_argument("--procese", type=int, default=8)
    r.add_argument("--iesire", required=True)
    a = ap.parse_args(argv)
    if a.comanda == "reglaj":
        for n, d in texte_reglaj().items():
            print(n, {k: v for k, v in d.items() if k != "text"})
        return 0
    ruleaza(a)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
