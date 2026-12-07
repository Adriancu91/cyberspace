"""S155 (C-175 D0): harta surselor (regula „\\r\\n”), `unelte/laborator_date.py` (ponderi pe grupe, granițele, aceeași
sămânță, fără --amestec = laborator_trepte) și felii fixe în `unelte/martori_date.py`."""

from __future__ import annotations

import json

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from module.model_trepte import ModelTrepte  # noqa: E402
from unelte import harta_surse_w2 as hs  # noqa: E402
from unelte import laborator_date as ld  # noqa: E402
from unelte import martori_date as md  # noqa: E402

# --- harta: regula „\r\n” -------------------------------------------------------------------------------------------


def test_numara_crlf_pe_surse_si_peste_felii(tmp_path):
    cale = tmp_path / "a.txt"
    a, b = b"ab\r\ncd\r\n\r\n", b"x\ry\r\n"
    cale.write_bytes(a + b)
    for felie in (1, 2, 3, 1 << 20):  # „\r\n” rupt între felii se numără o dată
        assert hs.numara_crlf(cale, [len(a), len(b)], felie=felie) == [
            {"octeti": len(a), "crlf": 3, "cr_singur": 0}, {"octeti": len(b), "crlf": 1, "cr_singur": 1}]
    assert hs.tradu("a\r\nb\rc\n") == "a\nb\nc\n"


def _harta_mica(tmp_path, sursa_a: str, sursa_b: str):
    """Un W2 în miniatură: două surse (una cu „\\r\\n”), amestecul brut, simbolurile textului TRADUS (ca read_text)."""
    from module.tokenizer_bpe import antreneaza_bpe

    (tmp_path / "wikipedia_ro.txt").write_bytes(sursa_a.encode("utf-8"))
    (tmp_path / "numere.txt").write_bytes(sursa_b.encode("utf-8"))
    brut = (sursa_a + sursa_b).encode("utf-8")
    (tmp_path / "antrenare.txt").write_bytes(brut)
    (tmp_path / "info.json").write_text(json.dumps({"octeti": len(brut), "surse": {
        "wikipedia_ro": {"octeti": len(sursa_a.encode("utf-8"))}, "numere": {"octeti": len(sursa_b.encode("utf-8"))}}}),
        encoding="utf-8")
    tradus = hs.tradu(sursa_a + sursa_b)
    tok = antreneaza_bpe(tradus, marime=300)
    tok.salveaza(tmp_path / "tok.json")
    sim = np.array(tok.codifica(tradus), dtype="<i2")
    (tmp_path / "b").mkdir()
    sim.tofile(tmp_path / "b" / "b0.bin")
    (tmp_path / "b" / "index.json").write_text(json.dumps({"tip": "int16", "ordine_octeti": "little", "sha256_tot": "x",
                                                           "bucati": [{"fisier": "b0.bin", "inceput": 0,
                                                                       "simboluri": len(sim)}]}), encoding="utf-8")
    return hs.construieste(radacina=tmp_path, bucati_dir="b", amestec="antrenare.txt", info="info.json",
                           tokenizer="tok.json", grupe={"wiki": ["wikipedia_ro"], "numere": ["numere"]},
                           caractere=20, cale_surse=lambda s: tmp_path / f"{s}.txt")


def test_harta_mica_cu_crlf_trece_dupa_regula_a(tmp_path):
    a = "Ana are mere multe.\r\nBob are pere.\r\n" * 30
    b = "Doi plus trei fac cinci.\n" * 30
    h = _harta_mica(tmp_path, a, b)
    v = h["verificari"]
    assert v["toate_ok"], v
    assert v["crlf_total"] == 60 and v["marime_minus_crlf"] == v["total_octeti_simboluri"]
    wiki, numere = h["surse"]
    assert wiki["crlf"] == 60 and numere["crlf"] == 0
    assert wiki["simbol_sfarsit"] == numere["simbol_inceput"] and numere["simbol_sfarsit"] == h["simboluri_total"]
    assert abs(h["grupe"]["wiki"]["parte_reala"] + h["grupe"]["numere"]["parte_reala"] - 1) < 1e-12


def test_harta_mica_pica_la_cr_singur(tmp_path):
    a = "Ana are mere.\rBob are pere.\n" * 30  # un „\r” singur: traducerea îl schimbă fără să scadă octeți
    b = "Doi plus trei.\n" * 30
    v = _harta_mica(tmp_path, a, b)["verificari"]
    assert not v["fara_cr_singur"] and not v["toate_ok"]


# --- laborator_date: ponderile și tragerea --------------------------------------------------------------------------

# un șir de 1.000.000 de simboluri (marginile ferestrelor de 516 contează sub 0,1 puncte), cu o sursă mai scurtă decât
# fereastra (720.000–720.100)
INTERVALE = {"en": [[0, 400_000]], "wiki": [[400_000, 520_000]], "web": [[520_000, 610_000]],
             "carti": [[610_000, 640_000]], "ro_alt": [[640_000, 700_000], [700_000, 720_000], [720_000, 720_100]],
             "cod": [[720_100, 900_000], [900_000, 915_000]], "numere": [[915_000, 1_000_000]]}
TOTAL = 1_000_000


def _harta_falsa() -> dict:
    grupe = {g: {"intervale": xs, "parte_reala": sum(b - a for a, b in xs) / TOTAL} for g, xs in INTERVALE.items()}
    return {"grupe": grupe, "simboluri_total": TOTAL, "verificari": {"toate_ok": True}}


def _trage_multe(tragere, n: int, samanta: int, lot: int = 1000):
    g = torch.Generator().manual_seed(samanta)
    pozitii, grupe = [], []
    for _ in range(n // lot):
        p, gi = tragere.trage(lot, g)
        pozitii.append(p.numpy())
        grupe.append(gi)
    return np.concatenate(pozitii), np.concatenate(grupe)


def test_ponderile_naturale_dau_partile_din_harta():
    harta = _harta_falsa()
    tragere = ld.TragereGrupe(INTERVALE, 516)
    tragere.seteaza_ponderi(ld.citeste_amestec("natural", harta))
    _, grupe = _trage_multe(tragere, 100_000, 3)
    parti = ld.numaratoare(tragere.grupe, grupe)["parti"]
    for g in ld.GRUPE:
        assert abs(parti[g] - harta["grupe"][g]["parte_reala"]) <= 0.005, g


def test_nicio_fereastra_peste_granita_unei_surse():
    lungime = 516
    tragere = ld.TragereGrupe(INTERVALE, lungime)
    tragere.seteaza_ponderi({"en": 0.1, "wiki": 0.1, "web": 0.1, "carti": 0.1, "ro_alt": 0.3, "cod": 0.2, "numere": 0.1})
    pozitii, grupe = _trage_multe(tragere, 50_000, 11)
    surse = [(a, b, g) for g, xs in INTERVALE.items() for a, b in xs]
    for p, gi in zip(pozitii, grupe):
        g = ld.GRUPE[int(gi)]
        assert any(a <= p and p + lungime <= b for a, b, gg in surse if gg == g), (p, g)
    # sursa de 100 de simboluri (mai scurtă decât fereastra) nu dă nicio fereastră
    assert not ((pozitii >= 720_000) & (pozitii < 720_100)).any()


def test_aceeasi_samanta_aceleasi_ferestre():
    t1, t2 = ld.TragereGrupe(INTERVALE, 516), ld.TragereGrupe(INTERVALE, 516)
    for t in (t1, t2):
        t.seteaza_ponderi(ld.citeste_amestec("natural", _harta_falsa()))
    p1, g1 = _trage_multe(t1, 5000, 1163)
    p2, g2 = _trage_multe(t2, 5000, 1163)
    p3, _ = _trage_multe(t1, 5000, 1164)
    assert np.array_equal(p1, p2) and np.array_equal(g1, g2) and not np.array_equal(p1, p3)


def test_fara_amestec_partile_sunt_ale_tragerii_uniforme():
    """Tragerea lui laborator_trepte (uniform pe șir) și „natural” dau aceleași părți pe grupe (± 0,5 puncte)."""
    harta = _harta_falsa()
    tragere = ld.TragereGrupe(INTERVALE, 516)
    g = torch.Generator().manual_seed(5)
    uniforme = torch.randint(TOTAL - 512 - 4, (100_000,), generator=g).numpy()
    parti_u = ld.numaratoare(tragere.grupe, tragere.grupa_pozitiilor(uniforme, INTERVALE))["parti"]
    tragere.seteaza_ponderi(ld.citeste_amestec("natural", harta))
    _, grupe = _trage_multe(tragere, 100_000, 6)
    parti_n = ld.numaratoare(tragere.grupe, grupe)["parti"]
    for gr in ld.GRUPE:
        assert abs(parti_u[gr] - parti_n[gr]) <= 0.005, gr


def test_citeste_amestec():
    harta = _harta_falsa()
    p = ld.citeste_amestec("en=0.5,cod=0.25,numere=0.25", harta)
    assert p["en"] == 0.5 and p["wiki"] == 0.0 and abs(sum(p.values()) - 1) < 1e-12
    for gresit in ("en=0.5", "en=0.5,necunoscut=0.5", "en=1.5,cod=-0.5", "en"):
        with pytest.raises(ValueError):
            ld.citeste_amestec(gresit, harta)


def test_al_doilea_amestec_de_la_minutul_de_schimb():
    tragere = ld.TragereGrupe(INTERVALE, 516)
    am = ld.Amestec(tragere, ld.citeste_amestec("en=1", _harta_falsa()), ld.citeste_amestec("cod=1", _harta_falsa()),
                    secunde_schimb=60.0)
    g = torch.Generator().manual_seed(1)
    inainte = am.trage(200, g, 59.9).numpy()
    dupa = am.trage(200, g, 60.0).numpy()
    assert (inainte < 400_000).all() and ((dupa >= 720_100) & (dupa < 915_000)).all()
    d = am.descriere()
    assert d["faze"][0]["trase"]["pe_grupe"]["en"] == 200 and d["faze"][1]["trase"]["pe_grupe"]["cod"] == 200
    assert d["trase_total"]["ferestre"] == 400


def test_argumentele_cer_perechea_amestec_2_minut_schimb():
    with pytest.raises(SystemExit):
        ld.argumente(["--reteta", "0", "--iesire", "x", "--amestec", "natural", "--amestec-2", "natural"])
    a = ld.argumente(["--reteta", "1", "--k", "4", "--minute-bucati", "1", "--iesire", "x"])
    assert a.amestec is None and not a.martori


# --- laborator_date: fără --amestec = bucla lui laborator_trepte ----------------------------------------------------

MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 16, "context": 16, "lot": 3, "dispozitiv": "cpu", "samanta": 7,
       "tokenizer": "litere", "rata_invatare": 1e-3}
LITERE = list("abcdefghijklmnopqrstuvwxyz ")


def _gata(cls, **setari):
    m = cls(**{**MIC, **setari})
    m.vocabular = list(LITERE) + ["�"]
    m._pregateste_reteaua()
    return m


@pytest.mark.parametrize("k", [1, 4])
def test_fara_amestec_aceleasi_greutati_ca_modeltrepte(k):
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    setari = {"adunare_loturi": 2, "pasi_max": 3, "k_bucata": k, "minute_bucati": 1e6 if k > 1 else 0.0}
    azi = _gata(ModelTrepte, **setari)
    r_azi = azi.bucla(sir, 1e9, samanta_loturi=5)
    nou = _gata(ld.ModelDate, **setari)
    r_nou = nou.bucla_date(sir, 1e9, trage=None, samanta_loturi=5)
    assert r_nou["pasi"] == r_azi["pasi"] == 3
    for f in ("bucati", "simboluri"):
        assert r_nou["pe_faza"][f]["pasi"] == r_azi["pe_faza"][f]["pasi"]
    assert r_nou["pierdere_finala"] == r_azi["pierdere_finala"]
    for a, b in zip(azi.retea.parameters(), nou.retea.parameters()):
        assert torch.equal(a, b)


def test_cu_amestec_ferestrele_vin_din_tragere():
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    intervale = {g: [] for g in ld.GRUPE}
    intervale["en"], intervale["cod"] = [[0, 1000]], [[1000, 3000]]
    tragere = ld.TragereGrupe(intervale, 16 + 1)
    am = ld.Amestec(tragere, {g: (1.0 if g == "cod" else 0.0) for g in ld.GRUPE})
    m = _gata(ld.ModelDate, adunare_loturi=2, pasi_max=3)
    r = m.bucla_date(sir, 1e9, trage=am.trage, samanta_loturi=5)
    poz = torch.cat(m.pozitii_trase).numpy()
    assert r["pasi"] == 3 and len(poz) == 3 * 2 * 3 and (poz >= 1000).all() and (poz + 17 <= 3000).all()
    assert am.descriere()["trase_total"]["pe_grupe"]["cod"] == 18


# --- S168: ferestrele în trepte (--ferestre-trepte) ----------------------------------------------------------------

class _Ceas:
    """Ceas simulat pentru `time.perf_counter`: fiecare citire avansează cu `pas` secunde."""

    def __init__(self, pas: float) -> None:
        self.t, self.pas = 0.0, pas

    def __call__(self) -> float:
        self.t += self.pas
        return self.t


@pytest.mark.parametrize("k", [1, 4])
def test_fara_trepte_exact_ca_azi_bit_cu_bit(monkeypatch, k):
    """(i) `trepte=None` (și pasul suprascris în ModelDate) = ModelTrepte: aceleași ferestre, aceleași greutăți."""
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    setari = {"adunare_loturi": 2, "pasi_max": 4, "k_bucata": k, "minute_bucati": (0.05 if k > 1 else 0.0)}
    # ceas simulat (1 s pe citire), bucăți 3 s: primul pas pe bucăți, apoi pe simboluri (ambele faze)
    azi = _gata(ModelTrepte, **setari)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(1.0))
    r_azi = azi.bucla(sir, 1e9, samanta_loturi=5)
    nou = _gata(ld.ModelDate, **setari)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(1.0))
    r_nou = nou.bucla_date(sir, 1e9, trage=None, samanta_loturi=5, trepte=None)
    assert "pe_treapta" not in r_nou and r_nou["pe_faza"] == r_azi["pe_faza"]
    if k > 1:
        assert r_azi["pe_faza"]["bucati"]["pasi"] >= 1 and r_azi["pe_faza"]["simboluri"]["pasi"] >= 1
    assert r_nou["pasi"] == r_azi["pasi"] == 4 and r_nou["simboluri_vazute"] == r_azi["simboluri_vazute"]
    assert r_nou["pierdere_finala"] == r_azi["pierdere_finala"]
    for a, b in zip(azi.retea.parameters(), nou.retea.parameters()):
        assert torch.equal(a, b)
    # și argumentele: fără opțiune, nimic nou în afară de cheia goală
    assert ld.argumente(["--reteta", "1", "--k", "4", "--minute-bucati", "1", "--iesire", "x"]).ferestre_trepte is None


def test_forma_loturilor_pe_trepte_la_marimea_reala():
    """(ii) lot 12, context 512, K 4: 48 × 129 / 24 × 257 / 12 × 513 (simboluri), + K la bucăți; simboluri pe pas egale."""
    asteptat = {("simboluri", 128): (48, 129), ("simboluri", 256): (24, 257), ("simboluri", 512): (12, 513),
                ("bucati", 128): (48, 132), ("bucati", 256): (24, 260), ("bucati", 512): (12, 516)}
    for (faza, c), forma in asteptat.items():
        lot, lung = ld.fereastra_treptei(12, 512, c, 4, faza)
        assert (lot, lung) == forma
        assert lot * c == 12 * 512
    assert ld.citeste_trepte("128:0.2,256:0.6", 512, 4) == [(128, 0.2), (256, 0.6)]
    for gresit in ("128", "100:0.2", "512:0.2", "256:0.2,128:0.6", "128:0.6,256:0.2", "128:0", "128:1.5", "130:0.2", ""):
        with pytest.raises(ValueError):
            ld.citeste_trepte(gresit, 512, 4)
    with pytest.raises(SystemExit):
        ld.argumente(["--reteta", "1", "--k", "4", "--minute-bucati", "1", "--iesire", "x", "--ferestre-trepte", "100:0.2"])


@pytest.mark.parametrize("faza_bucla", ["bucati", "simboluri"])
def test_forma_loturilor_in_bucla_si_simbolurile_pe_pas(monkeypatch, faza_bucla):
    """(ii) în buclă (model mic: context 16, lot 3, K 4, treptele 4 → 8 → 16): forma fiecărui lot pe treaptă și pe fază,
    simbolurile pe pas = adunare × lot × context, fără NaN."""
    k = 4
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    m = _gata(ld.ModelDate, adunare_loturi=2, k_bucata=k, minute_bucati=(1e6 if faza_bucla == "bucati" else 0.0))
    forme: list[tuple[str, tuple[int, ...]]] = []
    pas_vechi = m.pas_optimizator

    def pas_spion(loturi, faza, rata=None):
        forme.extend((faza, tuple(f.shape)) for f in loturi)
        return pas_vechi(loturi, faza, rata)

    monkeypatch.setattr(m, "pas_optimizator", pas_spion)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(0.25))
    r = m.bucla_date(sir, 30.0, trage=None, samanta_loturi=5, trepte=ld.citeste_trepte("4:0.2,8:0.6", 16, k))
    plus = k if faza_bucla == "bucati" else 1
    permise = {(faza_bucla, (12, 4 + plus)), (faza_bucla, (6, 8 + plus)), (faza_bucla, (3, 16 + plus))}
    assert set(forme) == permise  # toate trei treptele, doar formele lor
    pe_t = r["pe_treapta"]
    assert set(pe_t) == {"4", "8", "16"} and all(t["pasi"] > 0 for t in pe_t.values())
    for t in pe_t.values():
        assert t["simboluri"] == t["pasi"] * 2 * 3 * 16 and t[f"pasi_{faza_bucla}"] == t["pasi"]
    assert r["simboluri_vazute"] == r["pasi"] * 2 * 3 * 16 == sum(t["simboluri"] for t in pe_t.values())
    assert r["oprit"] is None and np.isfinite(r["pierdere_finala"])


def test_treptele_schimba_exact_la_20_si_60_la_suta_din_ceas(monkeypatch):
    """(iii) contextul după ceas: < 20 % → 128, < 60 % → 256, apoi 512; în buclă (ceas simulat) fiecare pas e pe
    treapta ceasului de la începutul lui (lotul tras spune treapta)."""
    trepte = [(128, 0.2), (256, 0.6)]
    buget = 38 * 60.0
    for secunde, c in ((0.0, 128), (0.2 * buget - 1e-9, 128), (0.2 * buget, 256), (0.6 * buget - 1e-9, 256),
                       (0.6 * buget, 512), (buget, 512)):
        assert ld.context_dupa_ceas(trepte, secunde, buget, 512) == c, secunde
    assert ld.context_dupa_ceas(None, 0.0, buget, 512) == 512

    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    m = _gata(ld.ModelDate, adunare_loturi=1, k_bucata=4, minute_bucati=1e6)
    vazute: list[tuple[float, int]] = []

    def trage(lot, generator, secunde):
        vazute.append((secunde, lot))
        return torch.randint(3000 - 16 - 4, (lot,), generator=generator)

    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(0.1))
    m.bucla_date(sir, 20.0, trage=trage, samanta_loturi=5, trepte=ld.citeste_trepte("4:0.2,8:0.6", 16, 4))
    assert vazute
    for secunde, lot in vazute:
        assert lot == (12 if secunde < 4.0 else 6 if secunde < 12.0 else 3), (secunde, lot)
    assert {lot for _, lot in vazute} == {12, 6, 3}


# --- S169: Q și K normate (--qk-norm) ------------------------------------------------------------------------------

def _fara_qk(nume: str) -> bool:
    return ".qn." not in nume and ".kn." not in nume


@pytest.mark.parametrize("k", [1, 4])
def test_fara_qk_norm_exact_ca_azi_bit_cu_bit(monkeypatch, k):
    """(i) `qk_norm=False` = ModelTrepte, bit cu bit (aceeași sămânță → aceleași greutăți după câțiva pași, ambele faze)."""
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    setari = {"adunare_loturi": 2, "pasi_max": 4, "k_bucata": k, "minute_bucati": (0.05 if k > 1 else 0.0)}
    azi = _gata(ModelTrepte, **setari)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(1.0))
    r_azi = azi.bucla(sir, 1e9, samanta_loturi=5)
    nou = _gata(ld.ModelDate, qk_norm=False, **setari)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(1.0))
    r_nou = nou.bucla_date(sir, 1e9, trage=None, samanta_loturi=5)
    assert all(type(s) is ld._Bloc for s in nou.retea.straturi) and nou.parametri_qk_norm == 0
    assert r_nou["pe_faza"] == r_azi["pe_faza"] and r_nou["pierdere_finala"] == r_azi["pierdere_finala"]
    if k > 1:
        assert r_azi["pe_faza"]["bucati"]["pasi"] >= 1 and r_azi["pe_faza"]["simboluri"]["pasi"] >= 1
    na, nn_ = list(azi.retea.named_parameters()), list(nou.retea.named_parameters())
    assert [n for n, _ in na] == [n for n, _ in nn_]
    for (_, a), (_, b) in zip(na, nn_):
        assert torch.equal(a, b)
    assert ld.argumente(["--reteta", "1", "--k", "4", "--minute-bucati", "1", "--iesire", "x"]).qk_norm is False
    assert ld.argumente(["--reteta", "1", "--k", "4", "--minute-bucati", "1", "--iesire", "x", "--qk-norm"]).qk_norm


def test_calea_noua_fara_normare_da_atentia_lui_multiheadattention():
    """(ii) `atentie_qk` fără qn/kn = `nn.MultiheadAttention` cu masca cauzală (Q/K/V și capetele tăiate corect)."""
    torch.manual_seed(3)
    bloc = ld._Bloc(48, 4, 20, 0.0)
    for p in bloc.parameters():  # greutăți ne-banale (bias-urile pornesc la 0)
        torch.nn.init.normal_(p, 0.0, 0.2)
    h = torch.randn(3, 20, 48)
    for t in (1, 7, 20):
        asteptat, _ = bloc.atentie(h[:, :t], h[:, :t], h[:, :t], attn_mask=bloc.masca[:t, :t], need_weights=False)
        assert torch.allclose(ld.atentie_qk(bloc.atentie, h[:, :t]), asteptat, atol=1e-5), t


def test_cu_qk_norm_greutatile_de_inceput_si_optimizatorul():
    """(iii) greutățile de început (în afară de qn/kn) = cele fără opțiune; qn/kn pornesc la 1, primesc gradient și sunt
    în AdamW; numărul de parametri noi = 2 × d_cap × straturi."""
    fara = _gata(ld.ModelDate)
    cu = _gata(ld.ModelDate, qk_norm=True)
    d_cap = MIC["n_emb"] // MIC["n_capete"]
    assert cu.parametri_qk_norm == 2 * d_cap * MIC["n_straturi"]
    assert sum(p.numel() for p in cu.retea.parameters()) == \
        sum(p.numel() for p in fara.retea.parameters()) + cu.parametri_qk_norm
    p_fara = dict(fara.retea.named_parameters())
    p_cu = dict(cu.retea.named_parameters())
    assert {n for n in p_cu if _fara_qk(n)} == set(p_fara)
    for n, p in p_fara.items():
        assert torch.equal(p, p_cu[n]), n
    noi = [p for n, p in p_cu.items() if not _fara_qk(n)]
    assert len(noi) == 2 * MIC["n_straturi"] and all(torch.equal(p, torch.ones(d_cap)) for p in noi)
    in_optimizator = {id(p) for g in cu.optimizator.param_groups for p in g["params"]}
    assert all(id(p) in in_optimizator for p in p_cu.values())
    assert all(type(s) is ld._BlocQK for s in cu.retea.straturi)
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    fereastra = torch.stack([sir[i : i + 17] for i in (0, 100, 200)])
    cu.optimizator.zero_grad()
    cu.pierdere_simboluri(fereastra[:, :16], fereastra[:, 1:]).backward()
    assert all(p.grad is not None and p.grad.abs().sum() > 0 for p in noi)
    cu.pas_optimizator([fereastra], "simboluri", 1e-2)
    assert any(not torch.equal(p, torch.ones(d_cap)) for p in noi)
    # normarea chiar schimbă ieșirea (față de același model fără ea)
    with torch.no_grad():
        assert not torch.allclose(_gata(ld.ModelDate, qk_norm=True).retea(fereastra[:, :16]),
                                  fara.retea(fereastra[:, :16]))


def test_cu_qk_norm_cauzalitatea_pe_simboluri_si_pe_bucati():
    """(iv) schimbarea simbolului (sau a bucății) de la poziția j nu schimbă ieșirile pozițiilor < j."""
    m = _gata(ld.ModelDate, qk_norm=True, k_bucata=4)
    for p in m.retea.parameters():
        torch.nn.init.normal_(p, 1.0, 0.3) if p.dim() == 1 else torch.nn.init.normal_(p, 0.0, 0.3)
    m.retea.eval()
    x = torch.randint(len(LITERE), (2, 16), generator=torch.Generator().manual_seed(1))
    b = torch.randint(len(LITERE), (2, 4, 4), generator=torch.Generator().manual_seed(2))
    with torch.no_grad():
        for j in (1, 5, 15):
            y = x.clone()
            y[:, j] = (y[:, j] + 1) % len(LITERE)
            a, c = m.retea(x), m.retea(y)
            assert torch.allclose(a[:, :j], c[:, :j], atol=1e-6) and not torch.allclose(a[:, j], c[:, j])
        for j in (1, 3):
            e = b.clone()
            e[:, j] = (e[:, j] + 1) % len(LITERE)
            a, c = m.retea.inainte_bucati(b), m.retea.inainte_bucati(e)
            assert torch.allclose(a[:, :j], c[:, :j], atol=1e-6) and not torch.allclose(a[:, j], c[:, j])


@pytest.mark.parametrize("faza_bucla", ["bucati", "simboluri"])
def test_qk_norm_merge_cu_ferestrele_in_trepte(monkeypatch, faza_bucla):
    """(v) `qk_norm` + treptele: aceleași forme ale loturilor (12 × … / 6 × … / 3 × …, ca 48 × 129 / 24 × 257 /
    12 × 513 la mărimea reală), fără NaN; la mărimea reală formele vin din `fereastra_treptei` (testat mai sus)."""
    k = 4
    sir = torch.randint(len(LITERE), (3000,), generator=torch.Generator().manual_seed(9))
    m = _gata(ld.ModelDate, qk_norm=True, adunare_loturi=2, k_bucata=k,
              minute_bucati=(1e6 if faza_bucla == "bucati" else 0.0))
    forme: list[tuple[str, tuple[int, ...]]] = []
    pas_vechi = m.pas_optimizator

    def pas_spion(loturi, faza, rata=None):
        forme.extend((faza, tuple(f.shape)) for f in loturi)
        return pas_vechi(loturi, faza, rata)

    monkeypatch.setattr(m, "pas_optimizator", pas_spion)
    monkeypatch.setattr(ld.time, "perf_counter", _Ceas(0.25))
    inainte = [p.detach().clone() for n, p in m.retea.named_parameters() if not _fara_qk(n)]
    r = m.bucla_date(sir, 30.0, trage=None, samanta_loturi=5, trepte=ld.citeste_trepte("4:0.2,8:0.6", 16, k))
    plus = k if faza_bucla == "bucati" else 1
    assert set(forme) == {(faza_bucla, (12, 4 + plus)), (faza_bucla, (6, 8 + plus)), (faza_bucla, (3, 16 + plus))}
    assert r["oprit"] is None and np.isfinite(r["pierdere_finala"])
    dupa = [p for n, p in m.retea.named_parameters() if not _fara_qk(n)]
    assert any(not torch.equal(a, b) for a, b in zip(inainte, dupa))  # qn/kn se învață și pe bucăți / pe trepte


def test_qk_norm_salvat_se_incarca_inapoi(tmp_path):
    """Modelul salvat are qn/kn; `ModelDate(qk_norm=True)` îl încarcă înapoi cu aceleași ieșiri."""
    m = _gata(ld.ModelDate, qk_norm=True)
    with torch.no_grad():
        for n, p in m.retea.named_parameters():
            if not _fara_qk(n):
                p.mul_(1.5)
    cale = m.salveaza(str(tmp_path / "model"))
    doi = ld.ModelDate(**{**MIC, "qk_norm": True})
    doi.incarca(cale)
    x = torch.randint(len(LITERE), (2, 16), generator=torch.Generator().manual_seed(1))
    m.retea.eval()
    doi.retea.eval()
    with torch.no_grad():
        assert torch.equal(m.retea(x), doi.retea(x))


# --- martorii -------------------------------------------------------------------------------------------------------

def test_feliile_martorilor_sunt_fixe_si_taiate_la_text_intreg(tmp_path):
    from unelte.validari_text import SEPARATOR

    texte = {"cod": ("def f():\n    return 1\n" + SEPARATOR + "\n") * 400, "fabule": "O vulpe.\r\nUn corb.\r\n" * 600}
    validari = {}
    for n, t in texte.items():
        (tmp_path / f"{n}.txt").write_bytes(t.encode("utf-8"))
        validari[n] = str(tmp_path / f"{n}.txt")
    f1 = md.felii(2000, validari)
    f2 = md.felii(2000, validari)
    assert set(f1) == {"cod", "fabule", "numere"}
    for n in f1:
        assert f1[n]["sha256"] == f2[n]["sha256"] and 0 < f1[n]["caractere"] <= 2000
    assert "\r" not in f1["fabule"]["text"] and f1["cod"]["text"].endswith("\n")
    # numerele martorului nu sunt cele din antrenare (altă sămânță)
    from unelte.numere_ws import text_numere

    assert not text_numere(6000, samanta=0).startswith(f1["numere"]["text"][:200])


def test_referintele_si_pragul():
    mas = {"a": {"martori": {"cod": {"biti_pe_octet": 1.00}, "numere": {"biti_pe_octet": 0.50}}},
           "b": {"martori": {"cod": {"biti_pe_octet": 1.02}, "numere": {"biti_pe_octet": 0.52}}}}
    r = md.referinte(mas)
    assert r["cod"]["referinta"] == pytest.approx(1.01) and r["cod"]["zgomot"] == pytest.approx(0.02)
    assert r["cod"]["prag"] == pytest.approx(0.06) and r["numere"]["prag"] == pytest.approx(0.06)
    mas["b"]["martori"]["cod"]["biti_pe_octet"] = 1.005
    assert md.referinte(mas)["cod"]["prag"] == pytest.approx(0.03)
