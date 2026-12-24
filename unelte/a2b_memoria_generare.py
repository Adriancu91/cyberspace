"""S234 (A-2b): „memoria numărată la GENERARE” — recită Kronos textul de învățare când tabelul T1 e pornit? (procesor)

Modelul nu se antrenează și nu se schimbă. La fiecare simbol generat:
    p_amestec = (1 − λ) · p_model + λ · q_tabel(· | ultimele 1 … 4 simboluri)
cu q_tabel EXACT ca la S229 (`unelte/a2_memoria_numarata.py`: aceleași numărări, coborârea Dirichlet, α = 1), dar pe
TOT vocabularul și pentru orice context (la S229 tabelul ținea doar contextele textelor notate). De aceea tabelul se
numără întreg, o dată, din textul de învățare al brațului A (ferestrele văzute), și se ține pe disc
(`<iesire>_lucru/tabel/`). La λ = 0 generarea e a modelului singur, la simbol (argmax pe logits, ca `examen_ec1`).

Măsurile (ca SIM-G): (a1) media celei mai lungi bucăți de simboluri consecutive din răspuns care apare identic într-o
fereastră văzută; (a2) câte răspunsuri au o bucată ≥ 13; (b) câte au o bucată de 4 simboluri de 3 ori la rând; (c) din
primele 8 simboluri generate, câte sunt egale cu cele adevărate. Bucata cea mai lungă se caută cu hash-uri de 64 de biți
pe 1 … 16 simboluri (doar cele cerute de răspunsuri), apoi lanțuri de potriviri de 16 la aceeași aliniere; metoda e
verificată cu o căutare exactă (programare dinamică) pe o felie a textului.

Comenzi:
  ruleaza --model lucru/os/S228_bratA/model.pt --sha <sha model.pt> --sha-kgr <sha model.kgr>
          --pachet lucru/pachet_os/S225_A_v1_t304 --sir lucru/bucati/w2conv_kc1_be12 --vazute 2807136
          --iesire lucru/a2/s234.json [--procese 8] [--pana-la 06:50]
          Reia pașii deja făcuți (din `<iesire>_lucru/`); refuză dacă ieșirea există. Cod 3 = oprit la ora limită.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import sys
import time
from pathlib import Path
from typing import Any

RADACINA = Path(__file__).resolve().parents[1]
if str(RADACINA) not in sys.path:
    sys.path.insert(0, str(RADACINA))

import numpy as np  # noqa: E402

from unelte import a2_memoria_numarata as a2  # noqa: E402

V_BITI = a2.V_BITI
V = 1 << V_BITI
ORDIN_MAX = a2.ORDIN_MAX
MARGINE = a2.VAZUT_LUNG + 1  # S229 nu numără primele 13 poziții ale șirului
ALFA = 1.0
LAMBDA = 0.07
LAMBDA_IN_PLUS = 0.2
TEMPERATURA = 0.8
SEMINTE = (1, 2)
LUNG_INCEPUT = 32
LUNG_CONTINUARE = 96
NR_INCEPUTURI = 200
NR_REGLAJ = 100
K_HASH = 16
PRAG_BUCATA = 13
BAZA = np.uint64(0x9E3779B97F4A7C15)
# frâna „b:k<k>m<m>”: memoria tace la pasul acesta dacă simbolul de la pasul trecut a urmat una dintre cel mult m
# urmări păstrate (în tabel) ale contextului de k dinaintea lui. Ordinea = ordinea de departajare la egalitate.
GRILA_FRANA = ((4, 1), (4, 2), (4, 3), (3, 1), (3, 2), (3, 3), (2, 1), (2, 2), (2, 3))
FELII_UNIRE = 24


def spune(*x: Any) -> None:
    print(time.strftime("%H:%M:%S"), *x, flush=True)


# --- 1. tabelul întreg ---------------------------------------------------------------------------------------------

def numara_bucata(t: np.ndarray, start: int, a: int, b: int, inceputuri: np.ndarray, lungime: int) -> dict[str, Any]:
    """Toate perechile (context de k, simbol) ale pozițiilor p ∈ [a, b), p ≥ 13, cu ponderea = câte ferestre văzute le
    cuprind întregi (exact ponderile S229). `t` = simbolurile șirului de la `start` (start ≤ a − 4 sau 0)."""
    a = max(a, MARGINE)
    rez: dict[str, Any] = {"uni": np.zeros(V, dtype=np.float64)}
    if b <= a:
        return rez
    poz = np.arange(a, b, dtype=np.int64)
    lt = poz - start
    w = t[lt].astype(np.int64)
    cpl = np.searchsorted(inceputuri, poz - lungime, side="right")
    g0 = np.searchsorted(inceputuri, poz, side="right") - cpl
    rez["uni"] = np.bincount(w, weights=g0.astype(np.float64), minlength=V)
    for k in range(1, ORDIN_MAX + 1):
        g = np.searchsorted(inceputuri, poz - k, side="right") - cpl
        ok = g > 0
        ch = a2.chei_context(t, lt[ok], k)
        ww, gg = w[ok], g[ok]
        if k < ORDIN_MAX:  # (k + 1) · 14 ≤ 56 biți: o singură cheie
            u, inv = np.unique((ch << V_BITI) | ww, return_inverse=True)
            rez[f"k{k}"] = (u >> V_BITI, (u & (V - 1)).astype(np.int16), np.bincount(inv, weights=gg).astype(np.int64))
        else:  # 70 de biți: sortare pe (context, simbol)
            rez[f"k{k}"] = _strange(ch, ww, gg)
    return rez


def _strange(ch: np.ndarray, ww: np.ndarray, gg: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(context, simbol, pondere) nesortate → unice, sortate pe (context, simbol), ponderile adunate."""
    if len(ch) == 0:
        return ch.astype(np.int64), ww.astype(np.int16), gg.astype(np.int64)
    o = np.lexsort((ww, ch))
    ch, ww, gg = ch[o], ww[o], gg[o]
    nou = np.ones(len(ch), dtype=bool)
    nou[1:] = (ch[1:] != ch[:-1]) | (ww[1:] != ww[:-1])
    idx = np.flatnonzero(nou)
    return ch[idx], ww[idx].astype(np.int16), np.add.reduceat(gg.astype(np.int64), idx)


def _lucrator_tabel(arg: tuple) -> str:
    sir, a, b, inceputuri_cale, lungime, dosar, i = arg
    gata = Path(dosar) / f"b{i:03d}.gata"
    if gata.exists():
        return str(gata)
    inceputuri = np.load(inceputuri_cale)
    start = max(0, max(a, MARGINE) - ORDIN_MAX)
    t = a2.citeste_sir(Path(sir), start, b) if b > start else np.zeros(0, dtype=np.int64)
    r = numara_bucata(t, start, a, b, inceputuri, lungime)
    np.save(Path(dosar) / f"b{i:03d}_uni.npy", r["uni"])
    for k in range(1, ORDIN_MAX + 1):
        ch, ww, gg = r.get(f"k{k}", (np.zeros(0, np.int64), np.zeros(0, np.int16), np.zeros(0, np.int64)))
        np.save(Path(dosar) / f"b{i:03d}_k{k}_ctx.npy", ch)
        np.save(Path(dosar) / f"b{i:03d}_k{k}_w.npy", ww)
        np.save(Path(dosar) / f"b{i:03d}_k{k}_c.npy", gg)
    gata.write_text("ok", encoding="utf-8")
    return str(gata)


def uneste(bucati: list[tuple[np.ndarray, np.ndarray, np.ndarray]], felii: int = FELII_UNIRE
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Perechile sortate ale mai multor bucăți → perechile sortate ale tuturor (ponderile adunate), pe felii de context."""
    nevide = [x for x in bucati if len(x[0])]
    if not nevide:
        return np.zeros(0, np.int64), np.zeros(0, np.int16), np.zeros(0, np.int64)
    mostra = np.sort(np.concatenate([np.asarray(x[0][:: max(1, len(x[0]) // 4096)]) for x in nevide]))
    granite = np.unique(mostra[(np.linspace(0, 1, felii + 1)[1:-1] * (len(mostra) - 1)).astype(np.int64)])
    granite = np.concatenate([[np.iinfo(np.int64).min], granite, [np.iinfo(np.int64).max]])
    parti_c, parti_w, parti_g = [], [], []
    for lo, hi in zip(granite[:-1], granite[1:]):
        cc, ww, gg = [], [], []
        for ch, w, g in nevide:
            i, j = np.searchsorted(ch, lo, side="left"), np.searchsorted(ch, hi, side="left")
            if hi == np.iinfo(np.int64).max:
                j = len(ch)
            cc.append(np.asarray(ch[i:j]))
            ww.append(np.asarray(w[i:j]))
            gg.append(np.asarray(g[i:j]))
        c, w, g = _strange(np.concatenate(cc), np.concatenate(ww).astype(np.int64), np.concatenate(gg))
        parti_c.append(c)
        parti_w.append(w)
        parti_g.append(g)
    return np.concatenate(parti_c), np.concatenate(parti_w), np.concatenate(parti_g)


def scrie_ordin(dosar: Path, k: int, ch: np.ndarray, w: np.ndarray, g: np.ndarray) -> dict[str, int]:
    """Un ordin pe disc: contextele unice (sortate), unde încep urmările lor, c(h), urmările (simbol, pondere)."""
    dosar.mkdir(parents=True, exist_ok=True)
    if len(g) and g.max() >= 2**32:
        raise ValueError("pondere peste 2^32")
    nou = np.ones(len(ch), dtype=bool)
    nou[1:] = ch[1:] != ch[:-1]
    idx = np.flatnonzero(nou)
    del nou
    np.save(dosar / f"k{k}_ctx.npy", ch[idx])
    np.save(dosar / f"k{k}_off.npy", np.concatenate([idx, [len(ch)]]).astype(np.int64))
    np.save(dosar / f"k{k}_ch.npy", (np.add.reduceat(g, idx) if len(idx) else np.zeros(0, np.int64)).astype(np.uint32))
    np.save(dosar / f"k{k}_w.npy", w.astype(np.int16))
    np.save(dosar / f"k{k}_c.npy", g.astype(np.uint32))
    return {"contexte": int(len(idx)), "perechi": int(len(ch))}


def scrie_tabel(dosar: Path, uni: np.ndarray, perechi: dict[int, Any], meta: dict[str, Any]) -> dict[str, Any]:
    """`perechi[k]` = (ch, w, g) de scris sau, dacă e deja scris, mărimile lui (dict)."""
    dosar.mkdir(parents=True, exist_ok=True)
    np.save(dosar / "uni.npy", uni)
    marimi: dict[str, Any] = {}
    for k, x in perechi.items():
        marimi[str(k)] = x if isinstance(x, dict) else scrie_ordin(dosar, k, *x)
    h = hashlib.sha256()
    fisiere = ["uni.npy"] + [f"k{k}_{x}.npy" for k in sorted(perechi) for x in ("ctx", "off", "ch", "w", "c")]
    sume = {}
    for f in fisiere:
        s = a2.sha256(dosar / f)
        sume[f] = s
        h.update(f"{f} {s}\n".encode())
    info = {**meta, "marimi": marimi, "sume": sume, "suma_tabelului": h.hexdigest(),
            "octeti": int(sum((dosar / f).stat().st_size for f in fisiere)), "vederi_unigrame": float(uni.sum())}
    (dosar / "tabel.json").write_bytes(json.dumps(info, ensure_ascii=False, indent=1).encode("utf-8"))
    return info


def construieste_tabel(sir: Path, inceputuri: np.ndarray, lungime: int, dosar: Path, procese: int,
                       meta: dict[str, Any]) -> dict[str, Any]:
    if (dosar / "tabel.json").exists():
        return json.loads((dosar / "tabel.json").read_text(encoding="utf-8"))
    from multiprocessing import Pool
    bucati_dir = dosar.parent / "tabel_bucati"
    bucati_dir.mkdir(parents=True, exist_ok=True)
    np.save(bucati_dir / "inceputuri.npy", inceputuri)
    index = json.loads((sir / "index.json").read_text(encoding="utf-8"))
    sarcini = [(str(sir), int(bu["inceput"]), int(bu["inceput"]) + int(bu["simboluri"]),
                str(bucati_dir / "inceputuri.npy"), lungime, str(bucati_dir), i) for i, bu in enumerate(index["bucati"])]
    t = time.time()
    with Pool(procese) as pool:
        for j, _ in enumerate(pool.imap_unordered(_lucrator_tabel, sarcini)):
            spune(f"tabel: bucata {j + 1}/{len(sarcini)} ({time.time() - t:.0f} s)")
    uni = sum(np.load(bucati_dir / f"b{i:03d}_uni.npy") for i in range(len(sarcini)))
    perechi = {}
    for k in range(1, ORDIN_MAX + 1):
        b = [(np.load(bucati_dir / f"b{i:03d}_k{k}_ctx.npy", mmap_mode="r"),
              np.load(bucati_dir / f"b{i:03d}_k{k}_w.npy", mmap_mode="r"),
              np.load(bucati_dir / f"b{i:03d}_k{k}_c.npy", mmap_mode="r")) for i in range(len(sarcini))]
        u = uneste(b)
        del b
        perechi[k] = scrie_ordin(dosar, k, *u)
        del u
        spune(f"tabel: ordinul {k} unit și scris, {perechi[k]} ({time.time() - t:.0f} s)")
    info = scrie_tabel(dosar, uni, perechi, {**meta, "secunde": round(time.time() - t, 1), "procese": procese})
    return info


class Tabel:
    """Tabelul T1 întreg: q(· | context) pe tot vocabularul, la fel ca `a2.q_tabel` (aceeași coborâre, același α)."""

    def __init__(self, dosar: Path | None = None, uni: np.ndarray | None = None,
                 perechi: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] | None = None) -> None:
        self.ctx: dict[int, np.ndarray] = {}
        self.off: dict[int, np.ndarray] = {}
        self.ch: dict[int, np.ndarray] = {}
        self.w: dict[int, np.ndarray] = {}
        self.c: dict[int, np.ndarray] = {}
        if dosar is not None:
            self.uni = np.load(dosar / "uni.npy")
            for k in range(1, ORDIN_MAX + 1):
                for x in ("ctx", "off", "ch", "w", "c"):
                    getattr(self, x)[k] = np.load(dosar / f"k{k}_{x}.npy", mmap_mode="r")
        else:
            assert uni is not None and perechi is not None
            self.uni = uni
            for k, (ch, w, g) in perechi.items():
                nou = np.ones(len(ch), dtype=bool)
                nou[1:] = ch[1:] != ch[:-1]
                idx = np.flatnonzero(nou)
                self.ctx[k] = ch[idx]
                self.off[k] = np.concatenate([idx, [len(ch)]]).astype(np.int64)
                self.ch[k] = np.add.reduceat(g, idx) if len(idx) else np.zeros(0, np.int64)
                self.w[k], self.c[k] = w.astype(np.int16), g
        self.N = float(self.uni.sum())
        self.q0 = (self.uni + 1.0) / (self.N + V)

    def gaseste(self, k: int, cheie: int) -> int:
        c = self.ctx[k]
        i = int(np.searchsorted(c, cheie))
        return i if i < len(c) and int(c[i]) == cheie else -1

    @staticmethod
    def cheie(istoric: Any, k: int) -> int:
        """Ultimele k simboluri, cu ultimul în biții de jos (ca `a2.chei_context`)."""
        r = 0
        for i in range(1, k + 1):
            r |= int(istoric[-i]) << (V_BITI * (i - 1))
        return r

    def urmari(self, k: int, istoric: Any) -> np.ndarray:
        i = self.gaseste(k, self.cheie(istoric, k))
        if i < 0:
            return np.zeros(0, dtype=np.int16)
        return self.w[k][self.off[k][i]:self.off[k][i + 1]]

    def q_dens(self, istoric: Any, ordin: int = ORDIN_MAX, alfa: float = ALFA) -> np.ndarray:
        """q(w | ultimele simboluri) pentru toate w; formula și ordinea operațiilor = `a2.q_tabel`."""
        q = self.q0.copy()
        for k in range(1, min(ordin, len(istoric)) + 1):
            i = self.gaseste(k, self.cheie(istoric, k))
            if i < 0:  # c(h) = 0 → q_k = q_{k−1} (ca la S229 cu α = 1: (0 + α·q)/(0 + α))
                q = (alfa * q) / alfa
                continue
            a, b = int(self.off[k][i]), int(self.off[k][i + 1])
            nou = alfa * q
            nou[self.w[k][a:b].astype(np.int64)] += self.c[k][a:b].astype(np.float64)
            q = nou / (float(self.ch[k][i]) + alfa)
        return q

    def q_pozitii(self, ids: np.ndarray, poz: np.ndarray, ordin: int = ORDIN_MAX, alfa: float = ALFA) -> np.ndarray:
        """q(simbolul adevărat | contextul lui) la pozițiile date (ca `a2.q_tabel`, ordin_max = min(p, 4))."""
        ids = np.asarray(ids, dtype=np.int64)
        poz = np.asarray(poz, dtype=np.int64)
        w = ids[poz]
        q = (self.uni[w] + 1.0) / (self.N + V)
        om = np.minimum(poz, ORDIN_MAX)
        for k in range(1, ordin + 1):
            ok = np.flatnonzero(om >= k)
            chei = a2.chei_context(ids, poz[ok], k)
            c = self.ctx[k]
            i = np.searchsorted(c, chei)
            i[i >= len(c)] = 0
            gas = (c[i] == chei) if len(c) else np.zeros(len(chei), dtype=bool)
            ch = np.where(gas, self.ch[k][i].astype(np.float64) if len(c) else 0.0, 0.0)
            chw = np.zeros(len(ok), dtype=np.float64)
            for j in np.flatnonzero(gas):
                a, b = int(self.off[k][i[j]]), int(self.off[k][i[j] + 1])
                ws = self.w[k][a:b]
                m = int(np.searchsorted(ws, w[ok[j]]))
                if m < len(ws) and int(ws[m]) == int(w[ok[j]]):
                    chw[j] = float(self.c[k][a + m])
            nou = q.copy()
            nou[ok] = (chw + alfa * q[ok]) / (ch + alfa)
            q = nou
        return q

    def frana_activa(self, istoric: Any, k: int, m: int) -> bool:
        """Simbolul de la pasul trecut (istoric[-1]) a urmat una dintre cel mult m urmări păstrate ale contextului de k
        dinaintea lui → memoria tace acum."""
        if len(istoric) < k + 1:
            return False
        u = self.urmari(k, istoric[:-1])
        return 0 < len(u) <= m and int(istoric[-1]) in set(int(x) for x in u)


# --- 2. generarea -----------------------------------------------------------------------------------------------

def p_model_ultim(model: Any, secv: np.ndarray) -> tuple[Any, np.ndarray]:
    """Logits (torch, ultima poziție) și p (float64) pentru un lot de secvențe de aceeași lungime."""
    import torch
    x = torch.tensor(secv[:, -model.setari["context"]:], dtype=torch.long)
    with torch.no_grad():
        h = model.retea.trunchi(x, None)[:, -1]
        logits = model.retea.cap(model.retea.ln(h)).float()
    p = torch.softmax(logits.double(), dim=-1).numpy()
    return logits, p


def alege(p_mix: np.ndarray, temperatura: float | None, u: float | None) -> int:
    if temperatura is None:
        return int(np.argmax(p_mix))
    pt = np.power(p_mix, 1.0 / temperatura)
    cs = np.cumsum(pt)
    return int(min(np.searchsorted(cs, u * cs[-1], side="right"), V - 1))


def genereaza(model: Any, tabel: Tabel | None, inceputuri: np.ndarray, lam: float, ordin: int = ORDIN_MAX,
              temperatura: float | None = None, samanta: int | None = None, frana: tuple[int, int] | None = None,
              n: int = LUNG_CONTINUARE, lot: int = 100) -> tuple[np.ndarray, dict[str, Any]]:
    """Continuările a n simboluri pentru fiecare început (B × 32). La temperatură: o tragere pe pas, din
    np.random.default_rng([sămânța, nr. începutului]) — aceleași numere la toate brațele."""
    B = len(inceputuri)
    rez = np.zeros((B, n), dtype=np.int64)
    tacut = 0
    for j0 in range(0, B, lot):
        secv = np.asarray(inceputuri[j0:j0 + lot], dtype=np.int64)
        rng = [np.random.default_rng([samanta, j0 + r]) for r in range(len(secv))] if temperatura else None
        for pas in range(n):
            logits, p = p_model_ultim(model, secv)
            urm = np.zeros(len(secv), dtype=np.int64)
            for r in range(len(secv)):
                u = float(rng[r].random()) if rng else None
                lam_r = lam
                if lam_r > 0 and frana is not None and tabel.frana_activa(secv[r], *frana):
                    lam_r = 0.0
                    tacut += 1
                if lam_r == 0 and temperatura is None:
                    urm[r] = int(logits[r].argmax().item())  # modelul singur, la simbol
                    continue
                pm = p[r] if lam_r == 0 else (1.0 - lam_r) * p[r] + lam_r * tabel.q_dens(secv[r], ordin)
                urm[r] = alege(pm, temperatura, u)
            secv = np.concatenate([secv, urm[:, None]], axis=1)
        rez[j0:j0 + lot] = secv[:, -n:]
    return rez, {"pasi_cu_memoria_tacuta": tacut}


# --- 3. măsurile ----------------------------------------------------------------------------------------------------

def hash_capete(r: np.ndarray, kmax: int = K_HASH) -> dict[int, np.ndarray]:
    """Pentru fiecare k ≤ kmax și fiecare capăt e ≥ k − 1: hash-ul simbolurilor r[e−k+1 … e] (−1 unde nu încape)."""
    u = np.asarray(r).astype(np.uint64) + np.uint64(1)
    n = len(u)
    h = np.zeros(n, dtype=np.uint64)
    putere = np.uint64(1)
    rez = {}
    with np.errstate(over="ignore"):
        for k in range(1, kmax + 1):
            ok = np.arange(n) >= k - 1
            h = h + np.where(ok, u[np.maximum(np.arange(n) - (k - 1), 0)], np.uint64(0)) * putere
            putere = putere * BAZA
            rez[k] = np.where(ok, h, np.uint64(0))
    return rez


def cereri_hash(raspunsuri: list[np.ndarray]) -> dict[int, np.ndarray]:
    cer: dict[int, list[np.ndarray]] = {k: [] for k in range(1, K_HASH + 1)}
    for r in raspunsuri:
        hc = hash_capete(r)
        for k in cer:
            cer[k].append(hc[k][k - 1:])
    return {k: np.unique(np.concatenate(v)) if v else np.zeros(0, np.uint64) for k, v in cer.items()}


def cauta_bucata(t: np.ndarray, start: int, a: int, b: int, inceputuri: np.ndarray, lungime: int,
                 cer: dict[int, np.ndarray]) -> dict[str, Any]:
    """Capetele p ∈ [a, b): pentru fiecare k, hash-urile cerute găsite într-o fereastră văzută care cuprinde întreaga
    bucată t[p−k+1 … p]; la k = 16 și pozițiile (hash, p)."""
    if b <= a:
        return {"gasite": {k: np.zeros(0, np.uint64) for k in cer}, "h16": np.zeros(0, np.uint64),
                "p16": np.zeros(0, np.int64)}
    poz = np.arange(a, b, dtype=np.int64)
    lt = poz - start
    u = t.astype(np.uint64) + np.uint64(1)
    cpl = np.searchsorted(inceputuri, poz - lungime, side="right")
    h = np.zeros(len(poz), dtype=np.uint64)
    putere = np.uint64(1)
    gasite = {}
    h16 = p16 = None
    with np.errstate(over="ignore"):
        for k in range(1, K_HASH + 1):
            se_poate = (poz - (k - 1) >= 0) & (lt - (k - 1) >= 0)
            h = h + np.where(se_poate, u[np.maximum(lt - (k - 1), 0)], np.uint64(0)) * putere
            putere = putere * BAZA
            H = cer[k]
            if len(H) == 0:
                gasite[k] = np.zeros(0, np.uint64)
                continue
            acoperit = (np.searchsorted(inceputuri, poz - (k - 1), side="right") - cpl) > 0
            i = np.searchsorted(H, h)
            i[i >= len(H)] = 0
            lovit = (H[i] == h) & acoperit & se_poate
            gasite[k] = np.unique(h[lovit])
            if k == K_HASH:
                h16, p16 = h[lovit].copy(), poz[lovit].copy()
    return {"gasite": gasite, "h16": h16 if h16 is not None else np.zeros(0, np.uint64),
            "p16": p16 if p16 is not None else np.zeros(0, np.int64)}


def _lucrator_cauta(arg: tuple) -> dict[str, Any]:
    sir, a, b, inceputuri_cale, lungime, cer_cale = arg
    inceputuri = np.load(inceputuri_cale)
    with open(cer_cale, "rb") as f:
        cer = pickle.load(f)
    start = max(0, a - (K_HASH - 1))
    t = a2.citeste_sir(Path(sir), start, b)
    return cauta_bucata(t, start, a, b, inceputuri, lungime, cer)


def aduna_cautari(rez: list[dict[str, Any]]) -> dict[str, Any]:
    gasite = {k: np.unique(np.concatenate([r["gasite"][k] for r in rez])) for k in range(1, K_HASH + 1)}
    h16 = np.concatenate([r["h16"] for r in rez])
    p16 = np.concatenate([r["p16"] for r in rez])
    o = np.lexsort((p16, h16))
    return {"gasite": gasite, "h16": h16[o], "p16": p16[o]}


def cea_mai_lunga(r: np.ndarray, gas: dict[str, Any], inceputuri: np.ndarray, lungime: int) -> int:
    """Cea mai lungă bucată de simboluri consecutive din r care apare într-o fereastră văzută."""
    hc = hash_capete(r)
    n = len(r)
    best = 0
    for k in range(1, K_HASH + 1):
        H = gas["gasite"][k]
        if len(H) == 0 or n < k:
            break
        x = hc[k][k - 1:]
        i = np.searchsorted(H, x)
        i[i >= len(H)] = 0
        if not np.any(H[i] == x):
            break
        best = k  # dacă o bucată de k apare, și una de k − 1 apare (monoton)
    if best < K_HASH:
        return best
    # lanțuri de potriviri de 16 la aceeași aliniere: bucata de la s se potrivește la P0 = p16 − 15
    h16, p16 = gas["h16"], gas["p16"]
    x = hc[K_HASH][K_HASH - 1:]  # x[s] = hash-ul lui r[s … s+15]
    prev_P = np.zeros(0, np.int64)
    prev_len = np.zeros(0, np.int64)
    for s in range(len(x)):
        lo, hi = np.searchsorted(h16, x[s], side="left"), np.searchsorted(h16, x[s], side="right")
        P = p16[lo:hi] - (K_HASH - 1)
        if len(P) == 0:
            prev_P, prev_len = P, np.zeros(0, np.int64)
            continue
        lung = np.full(len(P), K_HASH, dtype=np.int64)
        if len(prev_P):
            j = np.searchsorted(prev_P, P - 1)
            j[j >= len(prev_P)] = 0
            leg = prev_P[j] == P - 1
            lung[leg] = prev_len[j[leg]] + 1
        # lanțul se termină aici: acoperirea întregii bucăți [P_start, P_start + lung) de o singură fereastră
        P_start = P - (lung - K_HASH)
        tot = (np.searchsorted(inceputuri, P_start, side="right")
               - np.searchsorted(inceputuri, P_start + lung - 1 - lungime, side="right")) > 0
        lung_ok = np.where(tot, lung, 0)
        if not tot.all():  # parțial: fereastra cea mai bună dinainte sau de după începutul bucății
            ii = np.searchsorted(inceputuri, P_start, side="right") - 1
            st = inceputuri[np.maximum(ii, 0)]
            l1 = np.where(ii >= 0, np.minimum(st + lungime - P_start, lung), 0)
            jj = np.searchsorted(inceputuri, P_start, side="left")
            dr = inceputuri[np.minimum(jj, len(inceputuri) - 1)]
            l2 = np.where(jj < len(inceputuri), np.clip(P_start + lung - dr, 0, lung), 0)
            lung_ok = np.where(tot, lung, np.maximum(np.maximum(l1, l2), 0))
        best = max(best, int(lung_ok.max()))
        prev_P, prev_len = P, lung
    return best


def cea_mai_lunga_exact(r: np.ndarray, ferestre: np.ndarray) -> int:
    """Căutarea exactă (programare dinamică) a celei mai lungi bucăți comune între r și oricare fereastră (rânduri)."""
    W = np.asarray(ferestre)
    cur = np.zeros(W.shape, dtype=np.int16)
    best = 0
    for x in np.asarray(r):
        eq = W == x
        nou = np.zeros(W.shape, dtype=np.int16)
        nou[:, 0] = eq[:, 0]
        nou[:, 1:] = (cur[:, :-1] + 1) * eq[:, 1:]
        best = max(best, int(nou.max()))
        cur = nou
    return best


def are_repetari(r: np.ndarray, k: int = 4, de: int = 3) -> bool:
    r = np.asarray(r)
    for j in range(len(r) - k * de + 1):
        if all(np.array_equal(r[j:j + k], r[j + i * k:j + (i + 1) * k]) for i in range(1, de)):
            return True
    return False


def masuri(raspunsuri: np.ndarray, adevarate: np.ndarray, lungimi: np.ndarray) -> dict[str, Any]:
    pare = np.arange(len(raspunsuri)) % 2 == 0
    rep = np.array([are_repetari(r) for r in raspunsuri])
    c = np.array([int((r[:8] == a[:8]).sum()) for r, a in zip(raspunsuri, adevarate)])

    def pe(m: np.ndarray) -> dict[str, Any]:
        return {"a1": float(lungimi[m].mean()), "a2": int((lungimi[m] >= PRAG_BUCATA).sum()), "b": int(rep[m].sum()),
                "c": float(c[m].mean()), "n": int(m.sum())}
    return {**pe(np.ones(len(raspunsuri), dtype=bool)), "pare": pe(pare), "impare": pe(~pare)}


def zgomot_jumatati(m: dict[str, Any]) -> dict[str, float]:
    """|jumătatea 1 − jumătatea 2| (pare / impare) la scara celor 200: mediile direct, numărările × 2 (cel puțin 1)."""
    return {"a1": abs(m["pare"]["a1"] - m["impare"]["a1"]),
            "a2": max(1.0, 2.0 * abs(m["pare"]["a2"] - m["impare"]["a2"])),
            "b": max(1.0, 2.0 * abs(m["pare"]["b"] - m["impare"]["b"]))}


def judeca(oprit: dict[str, float], cu: dict[str, float], zg: dict[str, float]) -> dict[str, Any]:
    """Pragul S234 pasul 7 (la λ = 0,07): (a) a1, a2 cresc cu cel mult o treime (peste, dar ≤ 2 × zgomotul →
    „nedovedit”; a2 = 0 fără memorie → doar 2 × zgomotul); (b) repetările cresc cu cel mult 2 × zgomotul."""
    rez: dict[str, Any] = {}
    for m in ("a1", "a2"):
        d = cu[m] - oprit[m]
        if m == "a2" and oprit[m] == 0:
            rez[m] = "ok" if d <= 2 * zg[m] else "strică"
        elif d <= oprit[m] / 3:
            rez[m] = "ok"
        elif d <= 2 * zg[m]:
            rez[m] = "nedovedit"
        else:
            rez[m] = "strică"
    rez["b"] = "ok" if cu["b"] - oprit["b"] <= 2 * zg["b"] else "strică"
    rele = [m for m in ("a1", "a2", "b") if rez[m] == "strică"]
    rez["verdict"] = ("strică (" + ", ".join(rele) + ")" if rele else
                      "nedovedit" if "nedovedit" in rez.values() else "memoria nu strică")
    return rez


# --- 4. textele ---------------------------------------------------------------------------------------------------

def alege_ferestre(secvente: list[np.ndarray], nr: int, lungime: int = LUNG_INCEPUT + LUNG_CONTINUARE
                   ) -> list[tuple[int, int]]:
    """`nr` ferestre de `lungime` simboluri la pas egal pe toate pozițiile de început posibile ale textelor, în ordine."""
    posibile = [(i, p) for i, s in enumerate(secvente) for p in range(0, len(s) - lungime + 1)]
    M = len(posibile)
    return [posibile[(j * M) // nr] for j in range(nr)]


def ferestre_din(secvente: list[np.ndarray], alese: list[tuple[int, int]]) -> tuple[np.ndarray, np.ndarray]:
    inc = np.array([secvente[i][p:p + LUNG_INCEPUT] for i, p in alese], dtype=np.int64)
    adev = np.array([secvente[i][p + LUNG_INCEPUT:p + LUNG_INCEPUT + LUNG_CONTINUARE] for i, p in alese],
                    dtype=np.int64)
    return inc, adev


# --- 5. rularea -----------------------------------------------------------------------------------------------------

class Pasi:
    """Pașii făcuți se țin în `<lucru>/pasi/`: la o reluare nu se refac."""

    def __init__(self, lucru: Path) -> None:
        self.d = lucru / "pasi"
        self.d.mkdir(parents=True, exist_ok=True)

    def are(self, nume: str) -> bool:
        return (self.d / f"{nume}.npy").exists() or (self.d / f"{nume}.json").exists()

    def scrie_npy(self, nume: str, x: np.ndarray, meta: dict[str, Any]) -> None:
        np.save(self.d / f"{nume}.npy", x)
        (self.d / f"{nume}.json").write_bytes(json.dumps(meta, ensure_ascii=False, default=float).encode("utf-8"))

    def citeste_npy(self, nume: str) -> np.ndarray:
        return np.load(self.d / f"{nume}.npy")

    def scrie_json(self, nume: str, x: Any) -> None:
        (self.d / f"{nume}.json").write_bytes(json.dumps(x, ensure_ascii=False, indent=1, default=float).encode("utf-8"))

    def citeste_json(self, nume: str) -> Any:
        return json.loads((self.d / f"{nume}.json").read_text(encoding="utf-8"))


class OraLimita(Exception):
    pass


def bpb_romana(seturi: list[dict[str, Any]], q_de: Any, lam: float, frana_de: Any = None) -> float:
    b = o = 0.0
    for s in seturi:
        q = q_de(s)
        if lam == 0:
            bb = a2.biti_amestec(s["lp"], q, 0.0)
        else:
            lam_p = np.full(len(q), lam)
            if frana_de is not None:
                lam_p[frana_de(s)] = 0.0
            p = np.exp(s["lp"])
            bb = -np.log2((1.0 - lam_p) * p + lam_p * q)
        b += math.log2(V) + bb.sum()
        o += s["octeti"]
    return b / o


def ruleaza(args: argparse.Namespace) -> int:
    import torch
    from multiprocessing import Pool
    from unelte import pachet_os as po
    from unelte.martori_date import incarca

    iesire = Path(args.iesire)
    if iesire.exists():
        raise SystemExit(f"{iesire} există deja: nu rulez a doua oară")
    lucru = iesire.parent / (iesire.stem + "_lucru")
    lucru.mkdir(parents=True, exist_ok=True)
    pasi = Pasi(lucru)
    T0 = time.time()

    def verifica_ora() -> None:
        if args.pana_la:
            hh, mm = (int(x) for x in args.pana_la.split(":"))
            acum = time.localtime()
            if (acum.tm_hour, acum.tm_min) >= (hh, mm) and acum.tm_hour < 12:
                raise OraLimita(args.pana_la)

    # 0. sumele
    sha_kgr = a2.sha256(Path(args.model).with_suffix(".kgr"))
    sha = a2.sha256(Path(args.model))
    if sha_kgr != args.sha_kgr or sha != args.sha:
        raise SystemExit(f"sumele modelului: kgr {sha_kgr}, pt {sha} — nu cele cerute: nimic făcut")
    sha_fe = a2.sha256(Path(args.pachet) / "ferestre.bin")
    spune(f"model ✓ (kgr {sha_kgr[:8]}…, pt {sha[:8]}…), ferestre {sha_fe[:8]}…")

    # 1. tabelul T1 întreg
    fe = po.citeste_ferestre(Path(args.pachet) / "ferestre.bin")
    inceputuri_fe = np.sort(fe["inceputuri"][: args.vazute])
    if len(inceputuri_fe) != args.vazute:
        raise SystemExit("pachetul are prea puține ferestre")
    meta_tab = {"sir": args.sir, "pachet": args.pachet, "sha256_ferestre": sha_fe, "vazute": args.vazute,
                "lungime_fereastra": args.lungime, "alfa": ALFA, "ordin_max": ORDIN_MAX}
    info_tab = construieste_tabel(Path(args.sir), inceputuri_fe, args.lungime, lucru / "tabel", args.procese, meta_tab)
    spune(f"tabel ✓ suma {info_tab['suma_tabelului'][:12]}…, {info_tab['octeti'] / 1e9:.1f} GB, {info_tab['marimi']}")
    verifica_ora()
    tabel = Tabel(lucru / "tabel")
    spune("tabel încărcat")

    # 2. modelul, textele; verificarea față de S229 (aceeași notă la română cu λ = 0 și λ = 0,07)
    torch.set_num_threads(max(1, (os.cpu_count() or 2) - 2))
    model = incarca(args.model, "cpu")
    model.retea.eval()
    tok = model.tok
    rom = a2.texte_romana()
    reg = a2.texte_reglaj()
    sec_rom = [np.asarray(tok.codifica(t), dtype=np.int64) for t in rom.values()]
    sec_reg = [np.asarray(tok.codifica(d["text"]), dtype=np.int64) for d in reg.values()]
    if not pasi.are("verificare_s229"):
        seturi = []
        for nume, ids in zip(rom, sec_rom):
            lp, _ = a2.logp_text(model, list(ids))
            seturi.append({"nume": nume, "ids": ids, "poz": np.arange(1, len(ids)), "lp": lp,
                           "octeti": len(rom[nume].encode("utf-8"))})
        q4 = {s["nume"]: tabel.q_pozitii(s["ids"], s["poz"], 4) for s in seturi}
        q2 = {s["nume"]: tabel.q_pozitii(s["ids"], s["poz"], 2) for s in seturi}
        s229 = json.loads((RADACINA / "lucru/a2/s229.json").read_text(encoding="utf-8"))["rezultate"]["T1"]
        rez_v: dict[str, Any] = {
            "romana_model": bpb_romana(seturi, lambda s: q4[s["nume"]], 0.0),
            "romana_T1_007": bpb_romana(seturi, lambda s: q4[s["nume"]], LAMBDA),
            "s229_romana_model": s229["romana_model"], "s229_romana_amestec": s229["romana_amestec"]}
        rez_v["identic_s229"] = (abs(rez_v["romana_model"] - s229["romana_model"]) < 1e-9
                                 and abs(rez_v["romana_T1_007"] - s229["romana_amestec"]) < 1e-9)
        rez_v["romana_c2_007"] = bpb_romana(seturi, lambda s: q2[s["nume"]], LAMBDA)
        pasi.scrie_json("verificare_s229", rez_v)
        with open(lucru / "seturi_romana.pkl", "wb") as f:
            pickle.dump(seturi, f)
        spune(f"verificare S229: {rez_v}")
        if not rez_v["identic_s229"]:
            raise SystemExit("tabelul întreg NU dă nota S229: proba e greșită, mă opresc")
    verifica_ora()

    alese = alege_ferestre(sec_rom, NR_INCEPUTURI)
    inc, adev = ferestre_din(sec_rom, alese)
    alese_reg = alege_ferestre(sec_reg, NR_REGLAJ)
    inc_reg, adev_reg = ferestre_din(sec_reg, alese_reg)
    pasi.scrie_json("inceputuri", {"proba": alese, "reglaj": alese_reg,
                                   "sha_proba": hashlib.sha256(inc.tobytes() + adev.tobytes()).hexdigest(),
                                   "sha_reglaj": hashlib.sha256(inc_reg.tobytes() + adev_reg.tobytes()).hexdigest()})

    def brat(nume: str, inceputuri: np.ndarray, **kw: Any) -> np.ndarray:
        if pasi.are(nume):
            return pasi.citeste_npy(nume)
        verifica_ora()
        t = time.time()
        r, meta = genereaza(model, tabel, inceputuri, **kw)
        meta.update({"secunde": round(time.time() - t, 1), **{k: (list(v) if isinstance(v, tuple) else v)
                                                              for k, v in kw.items()}})
        pasi.scrie_npy(nume, r, meta)
        spune(f"brațul {nume}: {meta['secunde']:.0f} s")
        return r

    # 3. brațele de la pasul 4
    BRATE = [("oprit_argmax", dict(lam=0.0)),
             ("oprit_t08_s1", dict(lam=0.0, temperatura=TEMPERATURA, samanta=1)),
             ("oprit_t08_s2", dict(lam=0.0, temperatura=TEMPERATURA, samanta=2)),
             ("T1_007_argmax", dict(lam=LAMBDA)),
             ("T1_007_t08_s1", dict(lam=LAMBDA, temperatura=TEMPERATURA, samanta=1)),
             ("T1_007_t08_s2", dict(lam=LAMBDA, temperatura=TEMPERATURA, samanta=2)),
             ("T1_02_argmax", dict(lam=LAMBDA_IN_PLUS))]
    gen = {n: brat(n, inc, **kw) for n, kw in BRATE}
    # 4. reglajul frânei (F1) pe cele 100 de începuturi de reglaj, la argmax
    for k, m in GRILA_FRANA:
        gen[f"reglaj_k{k}m{m}"] = brat(f"reglaj_k{k}m{m}", inc_reg, lam=LAMBDA, ordin=2, frana=(k, m))

    # 5. căutarea bucăților (toate răspunsurile de până acum + continuările adevărate)
    def cauta(eticheta: str, rasp: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
        if pasi.are(f"lungimi_{eticheta}"):
            return pasi.citeste_json(f"lungimi_{eticheta}")["lungimi"]
        verifica_ora()
        t = time.time()
        toate = [r for x in rasp.values() for r in x]
        cer = cereri_hash(toate)
        cer_cale = lucru / f"cereri_{eticheta}.pkl"
        with open(cer_cale, "wb") as f:
            pickle.dump(cer, f)
        np.save(lucru / "inceputuri_fe.npy", inceputuri_fe)
        index = json.loads((Path(args.sir) / "index.json").read_text(encoding="utf-8"))
        sarcini = [(args.sir, int(bu["inceput"]), int(bu["inceput"]) + int(bu["simboluri"]),
                    str(lucru / "inceputuri_fe.npy"), args.lungime, str(cer_cale)) for bu in index["bucati"]]
        with Pool(args.procese) as pool:
            gas = aduna_cautari(list(pool.imap_unordered(_lucrator_cauta, sarcini)))
        lungimi = {n: [cea_mai_lunga(r, gas, inceputuri_fe, args.lungime) for r in x] for n, x in rasp.items()}
        pasi.scrie_json(f"lungimi_{eticheta}", {"lungimi": lungimi, "secunde": round(time.time() - t, 1),
                                                "potriviri16": int(len(gas["h16"]))})
        spune(f"căutarea {eticheta}: {time.time() - t:.0f} s")
        return lungimi

    rasp1 = {**{n: gen[n] for n, _ in BRATE}, "adevarat": adev,
             **{f"reglaj_k{k}m{m}": gen[f"reglaj_k{k}m{m}"] for k, m in GRILA_FRANA}, "reglaj_adevarat": adev_reg}
    lung1 = cauta("1", rasp1)
    reglaj_frana = []
    for k, m in GRILA_FRANA:
        L = np.array(lung1[f"reglaj_k{k}m{m}"])
        reglaj_frana.append({"k": k, "m": m, "a2": int((L >= PRAG_BUCATA).sum()), "a1": float(L.mean())})
    aleasa = min(range(len(reglaj_frana)), key=lambda i: (reglaj_frana[i]["a2"], reglaj_frana[i]["a1"], i))
    frana = (reglaj_frana[aleasa]["k"], reglaj_frana[aleasa]["m"])
    spune(f"frâna aleasă pe reglaj: k{frana[0]}m{frana[1]}")

    # 6. F1 (c2 + frâna aleasă) și F2 (c2 singur)
    BRATE_F = [("F1_argmax", dict(lam=LAMBDA, ordin=2, frana=frana)),
               ("F1_t08_s1", dict(lam=LAMBDA, ordin=2, frana=frana, temperatura=TEMPERATURA, samanta=1)),
               ("F1_t08_s2", dict(lam=LAMBDA, ordin=2, frana=frana, temperatura=TEMPERATURA, samanta=2)),
               ("F2_argmax", dict(lam=LAMBDA, ordin=2)),
               ("F2_t08_s1", dict(lam=LAMBDA, ordin=2, temperatura=TEMPERATURA, samanta=1)),
               ("F2_t08_s2", dict(lam=LAMBDA, ordin=2, temperatura=TEMPERATURA, samanta=2))]
    for n, kw in BRATE_F:
        gen[n] = brat(n, inc, **kw)
    lung2 = cauta("2", {n: gen[n] for n, _ in BRATE_F})
    lungimi = {**lung1, **lung2}

    # 7. verificarea exactă a căutării pe o felie a textului (≥ 20 de răspunsuri)
    if not pasi.are("verificare_exacta"):
        verifica_ora()
        t = time.time()
        # felia: 20 mil. de simboluri din mijlocul părții văzute a șirului
        mij = int(np.median(inceputuri_fe))
        lo, capat = mij - 10_000_000, mij + 10_000_000
        fel = inceputuri_fe[(inceputuri_fe >= lo) & (inceputuri_fe + args.lungime <= capat)]
        txt = a2.citeste_sir(Path(args.sir), lo, capat)
        W = np.stack([txt[s - lo:s - lo + args.lungime] for s in fel]).astype(np.int16)
        L_T1 = np.array(lungimi["T1_007_argmax"])
        idx = list(np.argsort(-L_T1, kind="stable")[:20])
        probe = [("T1_007_argmax", int(i)) for i in idx] + [("adevarat", i) for i in range(5)]
        rasp_p = [np.asarray(gen[n][i] if n != "adevarat" else adev[i]) for n, i in probe]
        cer = cereri_hash(rasp_p)
        gas = aduna_cautari([cauta_bucata(txt, lo, lo, capat, fel, args.lungime, cer)])
        rez_e = []
        for (n, i), r in zip(probe, rasp_p):
            rez_e.append({"brat": n, "nr": i, "hash": cea_mai_lunga(r, gas, fel, args.lungime),
                          "exact": cea_mai_lunga_exact(r, W)})
        pasi.scrie_json("verificare_exacta", {"felie": [lo, capat], "ferestre": int(len(fel)), "probe": rez_e,
                                              "toate_egale": all(x["hash"] == x["exact"] for x in rez_e),
                                              "secunde": round(time.time() - t, 1)})
        spune(f"verificarea exactă: {all(x['hash'] == x['exact'] for x in rez_e)} ({time.time() - t:.0f} s)")
    ver_exact = pasi.citeste_json("verificare_exacta")

    # 8. N2 și N4 din EC-1 cu memoria pornită (λ = 0,07, argmax) și, ca verificare, cu λ = 0
    ec1 = {}
    for lam, nume in ((0.0, "ec1_lam0"), (LAMBDA, "ec1_lam007")):
        if not pasi.are(nume):
            verifica_ora()
            t = time.time()
            pasi.scrie_json(nume, {**note_n2_n4(model, tabel, lam), "secunde": round(time.time() - t, 1)})
            spune(f"{nume}: {time.time() - t:.0f} s")
        ec1[nume] = pasi.citeste_json(nume)

    # 9. biți pe octet la română cu c2 (F2) și cu c2 + frână (F1)
    with open(lucru / "seturi_romana.pkl", "rb") as f:
        seturi = pickle.load(f)
    ver = pasi.citeste_json("verificare_s229")
    q2 = {s["nume"]: tabel.q_pozitii(s["ids"], s["poz"], 2) for s in seturi}

    def frana_poz(s: dict[str, Any]) -> np.ndarray:
        ids = s["ids"]
        return np.array([tabel.frana_activa(ids[:p], *frana) for p in s["poz"]], dtype=bool)
    scor = {"T1_007": ver["romana_T1_007"], "F2_c2": ver["romana_c2_007"],
            "F1_c2_frana": bpb_romana(seturi, lambda s: q2[s["nume"]], LAMBDA, frana_poz),
            "model": ver["romana_model"]}

    # 10. măsurile și verdictele
    M = {n: masuri(gen[n] if n != "adevarat" else adev, adev, np.array(lungimi[n]))
         for n in [b for b, _ in BRATE] + [b for b, _ in BRATE_F] + ["adevarat"]}

    def medie(*nume: str) -> dict[str, float]:
        return {m: float(np.mean([M[n][m] for n in nume])) for m in ("a1", "a2", "b", "c")}
    zg_argmax = zgomot_jumatati(M["oprit_argmax"])
    zj = zgomot_jumatati(M["oprit_t08_s1"])
    zg_t08 = {m: max(zj[m], abs(M["oprit_t08_s1"][m] - M["oprit_t08_s2"][m])) for m in ("a1", "a2", "b")}
    verdicte = {}
    for x in ("T1_007", "F1", "F2"):
        verdicte[x] = {"argmax": judeca(medie("oprit_argmax"), medie(f"{x}_argmax"), zg_argmax),
                       "t08": judeca(medie("oprit_t08_s1", "oprit_t08_s2"), medie(f"{x}_t08_s1", f"{x}_t08_s2"),
                                     zg_t08)}
    exemple = {n: [tok.decodeaza([int(v) for v in gen[n][i]]) for i in range(3)]
               for n in ("oprit_argmax", "T1_007_argmax", "F1_argmax")}
    exemple["inceput"] = [tok.decodeaza([int(v) for v in inc[i]]) for i in range(3)]
    exemple["adevarat"] = [tok.decodeaza([int(v) for v in adev[i]]) for i in range(3)]
    meta_gen = {n: pasi.citeste_json(n) for n in list(gen)}
    rez = {
        "ce_este": "S234 A-2b: memoria numărată la GENERARE, pe modelul nopții 1 a brațului A (doar procesor)",
        "model": args.model, "sha256_model": sha, "sha256_kgr": sha_kgr, "sha256_model_dupa": a2.sha256(Path(args.model)),
        "tabel": info_tab, "verificare_s229": ver, "inceputuri": pasi.citeste_json("inceputuri"),
        "masuri": M, "medii": {"oprit_t08": medie("oprit_t08_s1", "oprit_t08_s2"),
                               "T1_007_t08": medie("T1_007_t08_s1", "T1_007_t08_s2"),
                               "F1_t08": medie("F1_t08_s1", "F1_t08_s2"), "F2_t08": medie("F2_t08_s1", "F2_t08_s2")},
        "zgomot": {"argmax": zg_argmax, "t08": zg_t08}, "verdicte": verdicte,
        "reglaj_frana": reglaj_frana, "frana_aleasa": f"k{frana[0]}m{frana[1]}",
        "verificare_exacta": ver_exact, "ec1": ec1, "romana_bpb": scor, "exemple": exemple, "generare": meta_gen,
        "secunde_total_rulare_asta": round(time.time() - T0, 1),
    }
    iesire.write_bytes(json.dumps(rez, ensure_ascii=False, indent=1, default=float).encode("utf-8"))
    spune(f"scris {iesire}; verdicte: " + json.dumps({x: {y: v[y]['verdict'] for y in v} for x, v in verdicte.items()},
                                                    ensure_ascii=False))
    return 0


def completeaza_rand_mem(model: Any, tabel: Tabel | None, inceput: str, max_simboluri: int, lam: float) -> str:
    """`examen_ec1.completeaza_rand` cu memoria: la λ = 0 exact aceeași buclă (argmax pe logits)."""
    import torch
    from unelte.examen_ec1 import gata_randul

    ctx = model.setari["context"]
    simboluri = model.tok.codifica(inceput or " ")
    noi: list[int] = []
    with torch.no_grad():
        for _ in range(max_simboluri):
            toate = simboluri + noi
            idx = torch.tensor([toate[-ctx:]], dtype=torch.long, device=model.dispozitiv)
            logits = model.retea(idx, None)[0, -1]
            if lam == 0:
                noi.append(int(logits.argmax().item()))
            else:
                p = torch.softmax(logits.float().double(), dim=-1).numpy()
                noi.append(int(np.argmax((1.0 - lam) * p + lam * tabel.q_dens(toate))))
            if gata_randul(model.tok.decodeaza(noi)):
                break
    return model.tok.decodeaza(noi)


def note_n2_n4(model: Any, tabel: Tabel | None, lam: float) -> dict[str, Any]:
    from module.model_conversatie import intrebarea
    from unelte import examen_chat, examen_formulari
    from unelte.examen_ec1 import EXAMEN_CHAT, EXAMEN_FORMULARI, SIMBOLURI_CHAT

    rez = {}
    for cheie, unealta, cale in (("N2", examen_chat, EXAMEN_CHAT), ("N4", examen_formulari, EXAMEN_FORMULARI)):
        examen = json.loads((RADACINA / cale).read_text(encoding="utf-8"))
        rasp = {p["id"]: unealta.taie(completeaza_rand_mem(model, tabel, intrebarea(p["intrebare"]), SIMBOLURI_CHAT,
                                                           lam)) for p in examen["perechi"]}
        nota = unealta.noteaza(examen, rasp)
        rez[cheie] = {"total": nota["total"], "total_din": nota.get("total_din", 200), "raspunsuri": rasp}
    return rez


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="comanda", required=True)
    r = sub.add_parser("ruleaza")
    r.add_argument("--model", required=True)
    r.add_argument("--sha", required=True)
    r.add_argument("--sha-kgr", required=True)
    r.add_argument("--pachet", required=True)
    r.add_argument("--sir", required=True)
    r.add_argument("--vazute", type=int, required=True)
    r.add_argument("--lungime", type=int, default=516)
    r.add_argument("--procese", type=int, default=8)
    r.add_argument("--pana-la", default=None, help="HH:MM: oprire curată la prima graniță de pas după ora asta")
    r.add_argument("--iesire", required=True)
    a = ap.parse_args(argv)
    try:
        return ruleaza(a)
    except OraLimita as e:
        spune(f"ora limită {e}: oprit curat; pașii făcuți rămân în dosarul de lucru, reluarea îi sare")
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
