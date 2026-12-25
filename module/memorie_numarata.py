"""Portul „inferenta”: memoria numărată (tabelul T1, S229 / S234) lângă un model gata antrenat — OPRITĂ implicit (S240).

La fiecare simbol:
    p = (1 − λ) · p_model + λ · q_tabel(· | ultimele 1 … 4 simboluri)
cu q_tabel = numărări „ce simbol urmează” după contexte de 1 … 4 simboluri, cu coborâre Dirichlet ierarhică (un α):
    q_0(w)   = (c(w) + 1) / (N + V)
    q_k(w|h) = (c(h, w) + α · q_{k−1}(w|h')) / (c(h) + α)      (c(h) = 0 → q_{k−1})
Formula și ordinea operațiilor sunt cele din `unelte/a2_memoria_numarata.py` (S229) și `unelte/a2b_memoria_generare.py`
(clasa `Tabel`, S234); aici sunt copiate, ca piesa să nu depindă de unelte de probă.

**λ = 0 (implicit) = piesa oprită:** `logits` și `genereaza` întorc exact ce întoarce modelul, iar funcțiile pe vectori
întorc biții modelului; tabelul nici nu se citește dacă nu i se dă calea. Cu o cale de tabel, piesa recalculează la
încărcare suma SHA-256 a fiecăruia dintre cele 21 de fișiere și suma tabelului și refuză dacă nu e cea cerută.

Tabelul (formatul S234, `<dosar>/tabel.json` + `uni.npy` + `k<k>_{ctx,off,ch,w,c}.npy`) se deschide prin mmap.
Setări: `cale` (modelul KGR1, prin `InferentaKGR1`; poate lipsi dacă se folosesc doar funcțiile pe vectori),
`cale_tabel`, `suma_tabel`, `lam` (0 = oprită), `alfa` (1), `ordin` (4).
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

V_BITI = 14  # cheile contextelor: câte 14 biți pe simbol (vocabularul Kronos are 2^14 = 16.384 simboluri)
ORDIN_MAX = 4
PARTI = ("ctx", "off", "ch", "w", "c")


def fisierele_tabelului(ordin: int = ORDIN_MAX) -> list[str]:
    return ["uni.npy"] + [f"k{k}_{x}.npy" for k in range(1, ordin + 1) for x in PARTI]


def sha256(cale: Path) -> str:
    h = hashlib.sha256()
    with Path(cale).open("rb") as f:
        for bucata in iter(lambda: f.read(1 << 22), b""):
            h.update(bucata)
    return h.hexdigest()


def suma_din_sume(sume: dict[str, str], fisiere: list[str]) -> str:
    """Suma tabelului = SHA-256 peste rândurile „fișier suma” (ca `a2b_memoria_generare.scrie_tabel`)."""
    h = hashlib.sha256()
    for f in fisiere:
        h.update(f"{f} {sume[f]}\n".encode())
    return h.hexdigest()


def chei_context(t: np.ndarray, poz: np.ndarray, k: int) -> np.ndarray:
    """Pentru fiecare poziție p: simbolurile t[p−k … p−1] puse într-un int64 (t[p−1] în biții de jos)."""
    t = np.asarray(t).astype(np.int64, copy=False)
    cheie = np.zeros(len(poz), dtype=np.int64)
    for i in range(1, k + 1):
        cheie |= t[poz - i] << (V_BITI * (i - 1))
    return cheie


def cheie_istoric(istoric: Any, k: int) -> int:
    r = 0
    for i in range(1, k + 1):
        r |= int(istoric[-i]) << (V_BITI * (i - 1))
    return r


def _prima_pozitie(a: np.ndarray, lo: np.ndarray, hi: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Pentru fiecare i: cel mai mic m din [lo_i, hi_i) cu a[m] ≥ x_i (sau hi_i) — `searchsorted` pe felii, pe vectori."""
    lo = lo.astype(np.int64, copy=True)
    hi = hi.astype(np.int64, copy=True)
    while True:
        act = np.flatnonzero(lo < hi)
        if not len(act):
            return lo
        mid = (lo[act] + hi[act]) // 2
        mai_mic = np.asarray(a[mid]).astype(np.int64) < x[act]
        lo[act[mai_mic]] = mid[mai_mic] + 1
        hi[act[~mai_mic]] = mid[~mai_mic]


class TabelNumarat:
    """Tabelul T1 deschis (mmap) după ce i s-au verificat sumele."""

    def __init__(self, dosar: str | Path, suma: str, ordin: int = ORDIN_MAX, fire: int = 4) -> None:
        dosar = Path(dosar)
        t0 = time.perf_counter()
        if not suma:
            raise ValueError("memoria numărată: lipsește suma tabelului (fără sumă nu încarc nimic)")
        info = json.loads((dosar / "tabel.json").read_text(encoding="utf-8"))
        if int(info.get("ordin_max", ORDIN_MAX)) < ordin:
            raise ValueError(f"tabelul are ordinul {info.get('ordin_max')}, nu {ordin}")
        fisiere = fisierele_tabelului(int(info.get("ordin_max", ORDIN_MAX)))
        with ThreadPoolExecutor(max(1, fire)) as ex:
            sume = dict(zip(fisiere, ex.map(lambda f: sha256(dosar / f), fisiere)))
        gresite = [f for f in fisiere if sume[f] != info["sume"].get(f)]
        totala = suma_din_sume(sume, fisiere)
        if gresite or totala != suma or totala != info.get("suma_tabelului"):
            raise ValueError(f"memoria numărată: tabelul din {dosar} are suma {totala}, nu {suma}"
                             + (f" (fișiere schimbate: {', '.join(gresite)})" if gresite else "") + ": nu-l încarc")
        self.dosar, self.suma, self.ordin, self.info = dosar, totala, ordin, info
        self.uni = np.load(dosar / "uni.npy")
        self.V = int(len(self.uni))
        if self.V > 1 << V_BITI:
            raise ValueError(f"vocabularul {self.V} nu încape în cheile de {V_BITI} biți")
        self.ctx: dict[int, np.ndarray] = {}
        self.off: dict[int, np.ndarray] = {}
        self.ch: dict[int, np.ndarray] = {}
        self.w: dict[int, np.ndarray] = {}
        self.c: dict[int, np.ndarray] = {}
        for k in range(1, ordin + 1):
            for x in PARTI:
                getattr(self, x)[k] = np.load(dosar / f"k{k}_{x}.npy", mmap_mode="r")
        self.N = float(self.uni.sum())
        self.q0 = (self.uni + 1.0) / (self.N + self.V)
        self.octeti = int(sum((dosar / f).stat().st_size for f in fisiere))
        self.secunde_incarcare = time.perf_counter() - t0

    def gaseste(self, k: int, cheie: int) -> int:
        c = self.ctx[k]
        i = int(np.searchsorted(c, cheie))
        return i if i < len(c) and int(c[i]) == cheie else -1

    def q_dens(self, istoric: Any, alfa: float, ordin: int) -> np.ndarray:
        """q(w | ultimele simboluri) pentru toate w (ordinea operațiilor = `Tabel.q_dens` din S234)."""
        q = self.q0.copy()
        for k in range(1, min(ordin, len(istoric)) + 1):
            i = self.gaseste(k, cheie_istoric(istoric, k))
            if i < 0:
                q = (alfa * q) / alfa
                continue
            a, b = int(self.off[k][i]), int(self.off[k][i + 1])
            nou = alfa * q
            nou[np.asarray(self.w[k][a:b]).astype(np.int64)] += np.asarray(self.c[k][a:b]).astype(np.float64)
            q = nou / (float(self.ch[k][i]) + alfa)
        return q

    def q_pozitii(self, ids: np.ndarray, poz: np.ndarray, alfa: float, ordin: int) -> np.ndarray:
        """q(simbolul adevărat | contextul lui) la pozițiile date (ca `Tabel.q_pozitii` din S234, pe vectori)."""
        ids = np.asarray(ids, dtype=np.int64)
        poz = np.asarray(poz, dtype=np.int64)
        w = ids[poz]
        q = (self.uni[w] + 1.0) / (self.N + self.V)
        om = np.minimum(poz, ORDIN_MAX)
        for k in range(1, ordin + 1):
            ok = np.flatnonzero(om >= k)
            chei = chei_context(ids, poz[ok], k)
            c = self.ctx[k]
            i = np.searchsorted(c, chei)
            i[i >= len(c)] = 0
            gas = (np.asarray(c[i]) == chei) if len(c) else np.zeros(len(chei), dtype=bool)
            ch = np.where(gas, np.asarray(self.ch[k][i]).astype(np.float64) if len(c) else 0.0, 0.0)
            chw = np.zeros(len(ok), dtype=np.float64)
            j = np.flatnonzero(gas)
            if len(j):
                a = np.asarray(self.off[k][i[j]]).astype(np.int64)
                b = np.asarray(self.off[k][i[j] + 1]).astype(np.int64)
                x = w[ok[j]]
                m = _prima_pozitie(self.w[k], a, b, x)
                dinauntru = m < b
                mm = np.where(dinauntru, m, a)
                egal = dinauntru & (np.asarray(self.w[k][mm]).astype(np.int64) == x)
                chw[j[egal]] = np.asarray(self.c[k][mm[egal]]).astype(np.float64)
            nou = q.copy()
            nou[ok] = (chw + alfa * q[ok]) / (ch + alfa)
            q = nou
        return q


class MemorieNumarata:
    MANIFEST = {
        "nume": "memorie_numarata",
        "port": "inferenta",
        "versiune": "0.1.0",
        "versiune_contract": 1,
        "resurse": {"gpu": False},
        "permisiuni": [],
    }

    def __init__(self, cale: str = "", cale_tabel: str = "", suma_tabel: str = "", lam: float = 0.0,
                 alfa: float = 1.0, ordin: int = ORDIN_MAX, interior: Any = None) -> None:
        lam = float(lam)
        if not 0.0 <= lam < 1.0:
            raise ValueError("λ trebuie să fie în [0, 1)")
        if alfa <= 0 or not 1 <= int(ordin) <= ORDIN_MAX:
            raise ValueError("α > 0 și ordinul între 1 și 4")
        if lam > 0 and not cale_tabel:
            raise ValueError("memoria numărată pornită (λ > 0) cere `cale_tabel` și `suma_tabel`")
        self.cale, self.lam, self.alfa, self.ordin = cale, lam, float(alfa), int(ordin)
        self._interior = interior
        self.tabel = TabelNumarat(cale_tabel, suma_tabel, self.ordin) if cale_tabel else None

    # --- starea -----------------------------------------------------------------------------------------------------
    @property
    def pornita(self) -> bool:
        return self.lam > 0

    def cu_lam(self, lam: float) -> "MemorieNumarata":
        """O copie cu alt λ, care împarte același tabel (deja verificat) și același model."""
        lam = float(lam)
        if not 0.0 <= lam < 1.0 or (lam > 0 and self.tabel is None):
            raise ValueError("λ în [0, 1); λ > 0 cere tabelul")
        nou = copy.copy(self)
        nou.lam = lam
        return nou

    @property
    def interior(self) -> Any:
        if self._interior is None:
            if not self.cale:
                raise RuntimeError("memoria numărată: lipsește modelul (`cale` spre un fișier KGR1)")
            from module.inferenta_kgr1 import InferentaKGR1

            self._interior = InferentaKGR1(cale=self.cale)
        return self._interior

    # --- pe vectori (notare, scris în loturi) -------------------------------------------------------------------------
    def q_pozitii(self, ids: np.ndarray, poz: np.ndarray) -> np.ndarray:
        if self.tabel is None:
            raise RuntimeError("memoria numărată: fără tabel")
        return self.tabel.q_pozitii(ids, poz, self.alfa, self.ordin)

    def q_dens(self, istoric: Any) -> np.ndarray:
        if self.tabel is None:
            raise RuntimeError("memoria numărată: fără tabel")
        return self.tabel.q_dens(istoric, self.alfa, self.ordin)

    def biti_pozitii(self, logp: np.ndarray, ids: np.ndarray, poz: np.ndarray) -> np.ndarray:
        """Biții simbolurilor ids[poz], dat fiind log p (nats) al modelului pentru ele. Oprită: exact −log2 p."""
        logp = np.asarray(logp, dtype=np.float64)
        if not self.pornita:
            return -logp / math.log(2)
        q = self.q_pozitii(ids, poz)
        return -np.log2((1.0 - self.lam) * np.exp(logp) + self.lam * q)

    def amesteca(self, p_model: np.ndarray, istoric: Any) -> np.ndarray:
        """p pe tot vocabularul pentru simbolul de după `istoric`. Oprită: exact p_model."""
        if not self.pornita:
            return p_model
        return (1.0 - self.lam) * p_model + self.lam * self.q_dens(istoric)

    # --- portul „inferenta” -------------------------------------------------------------------------------------------
    def logits(self, simboluri: list[int]) -> list[float]:
        lg = self.interior.logits(simboluri)
        if not self.pornita:
            return lg
        x = np.asarray(lg, dtype=np.float64)
        p = np.exp(x - x.max())
        p /= p.sum()
        return np.log(self.amesteca(p, list(simboluri))).tolist()

    def genereaza(self, simboluri: list[int], cate: int) -> list[int]:
        if not self.pornita:
            return self.interior.genereaza(simboluri, cate)
        if cate <= 0:
            return []
        if not simboluri:
            raise ValueError("trebuie cel puțin un simbol")
        toate, noi = list(simboluri), []
        for _ in range(cate):
            lg = self.logits(toate)
            urm = max(range(len(lg)), key=lg.__getitem__)
            noi.append(urm)
            toate.append(urm)
        return noi

    def statistici(self) -> dict[str, Any]:
        st: dict[str, Any] = dict(self.interior.statistici()) if (self._interior is not None or self.cale) else {
            "vocabular": self.tabel.V if self.tabel is not None else None, "context": None, "format": ""}
        st.update({"memorie_pornita": self.pornita, "lam": self.lam, "alfa": self.alfa, "ordin": self.ordin,
                   "suma_tabel": self.tabel.suma if self.tabel is not None else "",
                   "octeti_tabel": self.tabel.octeti if self.tabel is not None else 0,
                   "secunde_incarcare_tabel": round(self.tabel.secunde_incarcare, 2) if self.tabel is not None else 0})
        return st


# --- un tabel mic (pentru teste și pentru proba de contract) ---------------------------------------------------------

def scrie_tabel(secvente: list[Any], dosar: str | Path, V: int = 1 << V_BITI, ordin: int = ORDIN_MAX) -> str:
    """Numără fiecare poziție a fiecărei secvențe o dată (pondere 1) și scrie tabelul în formatul S234. Întoarce suma."""
    dosar = Path(dosar)
    dosar.mkdir(parents=True, exist_ok=True)
    sec = [np.asarray(s, dtype=np.int64) for s in secvente]
    uni = np.bincount(np.concatenate(sec), minlength=V).astype(np.float64)
    np.save(dosar / "uni.npy", uni)
    marimi = {}
    for k in range(1, ordin + 1):
        ch = np.concatenate([chei_context(s, np.arange(k, len(s)), k) for s in sec if len(s) > k] or [np.zeros(0, np.int64)])
        w = np.concatenate([s[k:] for s in sec if len(s) > k] or [np.zeros(0, np.int64)])
        if len(ch):
            o = np.lexsort((w, ch))
            ch, w = ch[o], w[o]
            nou = np.ones(len(ch), dtype=bool)
            nou[1:] = (ch[1:] != ch[:-1]) | (w[1:] != w[:-1])
            idx = np.flatnonzero(nou)
            g = np.diff(np.concatenate([idx, [len(ch)]]))
            ch, w = ch[idx], w[idx]
        else:
            g = np.zeros(0, np.int64)
        nou = np.ones(len(ch), dtype=bool)
        nou[1:] = ch[1:] != ch[:-1]
        idx = np.flatnonzero(nou)
        np.save(dosar / f"k{k}_ctx.npy", ch[idx])
        np.save(dosar / f"k{k}_off.npy", np.concatenate([idx, [len(ch)]]).astype(np.int64))
        np.save(dosar / f"k{k}_ch.npy", (np.add.reduceat(g, idx) if len(idx) else np.zeros(0, np.int64)).astype(np.uint32))
        np.save(dosar / f"k{k}_w.npy", w.astype(np.int16))
        np.save(dosar / f"k{k}_c.npy", g.astype(np.uint32))
        marimi[str(k)] = {"contexte": int(len(idx)), "perechi": int(len(ch))}
    fisiere = fisierele_tabelului(ordin)
    sume = {f: sha256(dosar / f) for f in fisiere}
    suma = suma_din_sume(sume, fisiere)
    info = {"ordin_max": ordin, "alfa": 1.0, "marimi": marimi, "sume": sume, "suma_tabelului": suma,
            "octeti": int(sum((dosar / f).stat().st_size for f in fisiere)), "vederi_unigrame": float(uni.sum())}
    (dosar / "tabel.json").write_bytes(json.dumps(info, ensure_ascii=False, indent=1).encode("utf-8"))
    return suma
