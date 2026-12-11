"""S165 (C-183 A0): `unelte/kgr1_in_model_pt.py` (model.pt ↔ KGR1 F32, dus-întors) și `unelte/pachet_os.py`
(ferestrele = exact cele trase de `ModelDate.bucla_date`, startul = greutățile de la pasul 0, rețeta = toate argumentele).
Totul pe procesor, cu modele mici."""

from __future__ import annotations

import argparse
import hashlib
import json
import time

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from module.model_trepte import ModelTrepte  # noqa: E402
from unelte import exporta_greutati as eg  # noqa: E402
from unelte import kgr1_in_model_pt as kmp  # noqa: E402
from unelte import laborator_date as ld  # noqa: E402
from unelte import pachet_os as po  # noqa: E402

MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 16, "context": 16, "lot": 3, "dispozitiv": "cpu", "samanta": 7,
       "tokenizer": "litere", "rata_invatare": 1e-3, "abatere_incorporari": 0.02}
LITERE = list("abcdefghijklmnopqrstuvwxyz ")


def _gata(cls=ld.ModelDate, **setari):
    m = cls(**{**MIC, **setari})
    m.vocabular = list(LITERE) + ["�"]
    m._pregateste_reteaua()
    return m


def _sha(p) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# --- (a) dus-întors model.pt → KGR1 F32 → model.pt ------------------------------------------------------------------

def test_dus_intors_bit_cu_bit_si_aceeasi_pierdere(tmp_path):
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    m = _gata(adunare_loturi=2, pasi_max=3, k_bucata=4, minute_bucati=1e6)
    m.bucla_date(sir, 1e9, samanta_loturi=5)  # greutăți antrenate, nu doar inițiale
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    original = m.salveaza(str(tmp_path / "a" / "model"))
    kmp.model_pt_in_kgr1(original, tmp_path / "m.kgr")
    inapoi = kmp.kgr1_in_model_pt(tmp_path / "m.kgr", tmp_path / "b" / "model.pt")
    assert _sha(tmp_path / "a" / "model.pt") == _sha(tmp_path / "b" / "model.pt")  # octet cu octet

    x = sir[:200].reshape(-1, 20)[:, :17]
    pierderi = []
    for cale in (original, inapoi):
        n = ModelTrepte(dispozitiv="cpu")
        n.incarca(cale)
        with torch.no_grad():
            pierderi.append(n.pierdere_simboluri(x[:, :16], x[:, 1:17]).item())
    assert pierderi[0] == pierderi[1]


def test_kgr1_are_cheile_obisnuite_si_capul_legat(tmp_path):
    m = _gata()
    (tmp_path / "a").mkdir()
    cale = m.salveaza(str(tmp_path / "a" / "model"))
    kmp.model_pt_in_kgr1(cale, tmp_path / "m.kgr")
    chei, tensori = eg.citeste(tmp_path / "m.kgr")
    assert chei["fel"] == "f32" and chei["cap_legat"] == 1 and chei["n_straturi"] == 2 and chei["vocabular"] == 28
    assert "cap.weight" not in tensori and "cap.weight" in json.loads(chei["kronos.ordine"])
    s = kmp.kgr1_in_salvat(tmp_path / "m.kgr")["stare"]
    assert s["cap.weight"].data_ptr() == s["emb_token.weight"].data_ptr()
    with pytest.raises(SystemExit):  # nu scrie peste
        kmp.model_pt_in_kgr1(cale, tmp_path / "m.kgr")


# --- (b) ferestrele = cele trase de bucla reală, 200 de pași, peste trecerea din faza pe bucăți -----------------------

INTERVALE = {g: [] for g in ld.GRUPE}
INTERVALE.update({"en": [[0, 1500]], "wiki": [[1500, 2500]], "cod": [[2500, 2510], [2510, 4000]], "numere": [[4000, 5000]]})
PONDERI = {g: 0.0 for g in ld.GRUPE}
PONDERI.update({"en": 0.4, "wiki": 0.2, "cod": 0.3, "numere": 0.1})


class _Ceas:
    """Ceasul buclei, mutat de mână: fiecare citire = +0,01 s, ca trecerea din faza pe bucăți să cadă la un pas știut."""

    def __init__(self) -> None:
        self.t = 0.0

    def __call__(self) -> float:
        self.t += 0.01
        return self.t


@pytest.mark.parametrize("cu_amestec", [True, False])
def test_ferestrele_sunt_cele_ale_buclei_reale(monkeypatch, cu_amestec):
    sir = torch.randint(len(LITERE), (5000,), generator=torch.Generator().manual_seed(9))
    k, adunare, lot, pasi = 4, 2, 3, 200
    m = _gata(adunare_loturi=adunare, lot=lot, pasi_max=pasi, k_bucata=k, minute_bucati=1.0 / 60)  # 1 s pe bucăți
    setari = {"context": 16, "k_bucata": k}
    ar = argparse.Namespace(amestec="x" if cu_amestec else None)
    harta = {"simboluri_total": len(sir), "grupe": {g: {"intervale": INTERVALE[g]} for g in ld.GRUPE}}
    monkeypatch.setattr(ld, "citeste_amestec", lambda text, h: dict(PONDERI))
    trage, nume = po.tragator(ar, setari, harta)
    poz, grupe = po.trage_ferestre(trage, 5, pasi, adunare, lot)

    am = ld.Amestec(ld.TragereGrupe(INTERVALE, 16 + k), dict(PONDERI)) if cu_amestec else None
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas())
    r = m.bucla_date(sir, 1e9, trage=am.trage if am else None, samanta_loturi=5)
    assert r["pasi"] == pasi and r["pe_faza"]["bucati"]["pasi"] > 0 and r["pe_faza"]["simboluri"]["pasi"] > 0
    reale = torch.cat(m.pozitii_trase).numpy()
    assert np.array_equal(reale, poz)
    if cu_amestec:
        assert np.array_equal(np.concatenate(am.trase[0]), grupe)
        assert set(np.unique(grupe)) <= {nume.index(g) for g in ("en", "wiki", "cod", "numere")}
    else:
        assert (grupe == po.FARA_GRUPA).all()


def test_ferestre_bin_dus_intors(tmp_path):
    poz = np.arange(24, dtype=np.int64) * 1_000_000_007
    grupe = (np.arange(24) % 7).astype(np.uint8)
    po.scrie_ferestre(tmp_path / "f.bin", poz, grupe, 4, 2, 3, 512, 4, list(ld.GRUPE))
    f = po.citeste_ferestre(tmp_path / "f.bin")
    assert (f["pasi"], f["adunare"], f["lot"], f["context"], f["k"]) == (4, 2, 3, 512, 4)
    assert f["grupe"] == list(ld.GRUPE)
    assert np.array_equal(f["inceputuri"], poz) and np.array_equal(f["grupa"], grupe)
    with pytest.raises(ValueError):
        po.scrie_ferestre(tmp_path / "g.bin", poz, grupe, 5, 2, 3, 512, 4, list(ld.GRUPE))


# --- (c) start_f32.kgr = greutățile de la pasul 0 ale buclei, bit cu bit --------------------------------------------

def test_startul_e_pasul_0_al_buclei(tmp_path):
    setari = {**MIC, "k_bucata": 4, "minute_bucati": 1.0, "adunare_loturi": 2}
    start = _gata(**setari)
    kmp.salvat_in_kgr1(po.salvat_din_model(start), tmp_path / "start_f32.kgr")
    din_fisier = kmp.kgr1_in_salvat(tmp_path / "start_f32.kgr")["stare"]

    bucla = _gata(**setari)  # o rulare nouă, aceeași sămânță: greutățile ei chiar înainte de primul pas
    pas0 = {n: t.detach().clone() for n, t in bucla.retea.state_dict().items()}
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    bucla.pasi_max = 1
    bucla.bucla_date(sir, 1e9, samanta_loturi=5)
    assert any(not torch.equal(pas0[n], t) for n, t in bucla.retea.state_dict().items())  # pasul chiar a schimbat ceva
    assert list(din_fisier) == list(pas0)
    for n, t in pas0.items():
        assert torch.equal(din_fisier[n], t), n


# --- (d) rețeta are toate argumentele rulării -----------------------------------------------------------------------

def _rulare_falsa(tmp_path, **arg):
    args = vars(ld.argumente(["--reteta", "1", "--k", "4", "--minute", "38", "--minute-bucati", "15.2",
                              "--incalzire-minute", "1.9", "--racire-minute", "9.5", "--adunare", "2", "--fara-r1",
                              "--amestec", "natural", "--martori", "--iesire", "lucru/laborator/x"]))
    args.update(arg)
    d = tmp_path / "rulare"
    d.mkdir()
    (d / "rezultat.json").write_text(json.dumps({
        "argumente": args, "bucla": {"pasi": 1000, "secunde_bucla": 2280.0,
                                     "pe_faza": {"bucati": {"pasi": 600}, "simboluri": {"pasi": 400}}}}), encoding="utf-8")
    return d


def test_reteta_are_toate_argumentele(tmp_path):
    d = _rulare_falsa(tmp_path)
    a = po.argumente_din_rulare(d, samanta=1164)
    toate = set(vars(ld.parser().parse_args(["--reteta", "0", "--iesire", "x"])))
    assert set(vars(a)) == toate
    assert a.samanta == 1164 and a.minute == 38 and a.adunare == 2 and a.amestec == "natural"
    linie = po._argv_din(a)
    inapoi = ld.argumente(linie)
    assert vars(inapoi) == vars(a)  # comanda din rețetă dă exact aceleași argumente
    ref = po.referinta([str(d)])
    assert ref["pasi_ceruti"] == 1300 and ref["rulari"][0]["pasi_bucati"] == 600


def test_rulare_cu_amestec_2_refuzata(tmp_path):
    d = _rulare_falsa(tmp_path, amestec_2="natural", minut_schimb=5.0)
    with pytest.raises(SystemExit):
        po.argumente_din_rulare(d)


def test_rulare_cu_l3_refuzata(tmp_path):
    """S179: o rulare cu `--ferestre-trepte` (L3) nu poate fi descrisă de formatul v1 → refuz clar, nu pachet greșit."""
    d = _rulare_falsa(tmp_path, ferestre_trepte="128:0.2,256:0.6")
    with pytest.raises(SystemExit, match="L3"):
        po.argumente_din_rulare(d)


def test_rulare_fara_l3_merge_ca_inainte(tmp_path):
    """S179: fără L3 (`ferestre_trepte` = None), argumentele trec exact ca înainte."""
    d = _rulare_falsa(tmp_path)
    a = po.argumente_din_rulare(d)
    assert a.ferestre_trepte is None
    assert vars(ld.argumente(po._argv_din(a))) == vars(a)


def test_fara_placa_startul_cere_alegere(tmp_path, monkeypatch):
    d = _rulare_falsa(tmp_path)
    monkeypatch.setattr(torch.cuda, "is_available", lambda: False)
    with pytest.raises(SystemExit, match="placă"):
        po.main(["--din-rulare", str(d), "--rulari-referinta", str(d), "--iesire", str(tmp_path / "p")])
    assert not (tmp_path / "p").exists()
