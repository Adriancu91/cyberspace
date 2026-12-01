"""S146 (C-170 K3): `unelte/laborator_reteta.py` — implicitele = pasul S135 (0), programul ratei scalat cu durata,
curba (ceasul antrenării oprit cât se măsoară, felia identică între rulări), unealta cap-coadă pe procesor."""

from __future__ import annotations

import argparse
import csv
import json

import pytest

torch = pytest.importorskip("torch")

from module.examen_romana import sha256  # noqa: E402
from module.model_trepte import ModelTrepte  # noqa: E402
from unelte import laborator_reteta as lr  # noqa: E402
from unelte import laborator_trepte as lt  # noqa: E402

MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 16, "context": 16, "lot": 3, "dispozitiv": "cpu", "samanta": 7,
       "tokenizer": "litere", "rata_invatare": 1e-3}
LITERE = list("abcdefghijklmnopqrstuvwxyz ")


def _gata(**setari):
    m = ModelTrepte(**{**MIC, **setari})
    m.vocabular = list(LITERE) + ["�"]  # + semnul necunoscut, ca biti_pentru să poată coda textul
    m._pregateste_reteaua()
    return m


def _sir(n: int = 3000, samanta: int = 9) -> torch.Tensor:
    return torch.randint(len(LITERE), (n,), generator=torch.Generator().manual_seed(samanta))


def _felii(tmp_path, texte: dict[str, str]) -> tuple[dict[str, str], dict[str, str]]:
    validari, amprente = {}, {}
    for nume, text in texte.items():
        cale = tmp_path / f"{nume}.txt"
        cale.write_text(text, encoding="utf-8")
        validari[nume] = str(cale)
        amprente[str(cale)] = sha256(cale)
    return validari, amprente


# (a) implicitele = S135 (0) --------------------------------------------------------------------------------------

def test_implicitele_la_60_de_minute_sunt_setarile_s135_0():
    a = lr.argumente(["--iesire", "x"])
    assert a.minute == 60.0 and a.incalzire_minute == pytest.approx(3.0) and a.racire_minute == pytest.approx(15.0)
    assert a.adunare == 8 and a.rata == 6e-4 and a.beta2 == 0.999 and a.scadere == 0.1 and a.memorie_max_gb == 5.9
    # argumentele implicite ale lui laborator_trepte.py cu --reteta 0 (citite din unealta veche, neschimbată)
    s135 = argparse.Namespace(reteta=0, minute=60.0, k=4, minute_bucati=40.0, samanta=1163, dispozitiv="cuda",
                              straturi=12, capete=12, n_emb=768, context=512, lot=12, adunare=8, rata=6e-4,
                              incalzire_minute=3.0, racire_minute=15.0)
    assert lr.setari_model(a) == lt.setari_model(s135)
    assert lr.setari_model(a)["k_bucata"] == 1 and lr.setari_model(a)["minute_bucati"] == 0.0


@pytest.mark.parametrize("cu_masurare", [False, True])
def test_trei_pasi_identici_cu_bucla_s135(cu_masurare):
    """Aceleași trageri, același pas: greutățile după 3 pași = ModelTrepte.bucla (rata fixă, ca să nu depindă de ceas).
    Și cu o măsurare a feliei după fiecare pas: măsurarea nu schimbă antrenarea."""
    sir = _sir()
    azi = _gata(adunare_loturi=2, pasi_max=3)
    r_azi = azi.bucla(sir, 1e9, samanta_loturi=5)
    nou = _gata(adunare_loturi=2)
    lr.aplica_optimizatorul(nou, 0.999, 0.1)
    masurari = []
    masoara = (lambda s: masurari.append(nou.biti_pentru("abc def ghi jkl mno"))) if cu_masurare else None
    r_nou = lr.bucla(nou, sir, 1e9, samanta_loturi=5, masoara=masoara, secunde_curba=1e-12, pasi_max=3)
    assert r_nou["pasi"] == r_azi["pasi"] == 3
    assert r_nou["pierdere_finala"] == r_azi["pierdere_finala"]
    for a, b in zip(azi.retea.parameters(), nou.retea.parameters()):
        assert torch.equal(a, b)
    for p in nou.retea.parameters():
        assert int(nou.optimizator.state[p]["step"]) == 3
    if cu_masurare:
        assert len(masurari) == r_nou["masurari"] >= 4 and nou.retea.training


def test_beta2_si_scaderea_ajung_in_adamw():
    m = _gata()
    lr.aplica_optimizatorul(m, 0.95, 0.05)
    for g in m.optimizator.param_groups:
        assert g["betas"] == (0.9, 0.95) and g["weight_decay"] == 0.05 and g["eps"] == 1e-8


# (b) programul ratei scalat ---------------------------------------------------------------------------------------

def test_programul_ratei_scalat_cu_durata():
    a = lr.argumente(["--iesire", "x", "--minute", "20"])
    assert a.incalzire_minute == pytest.approx(1.0) and a.racire_minute == pytest.approx(5.0)
    s = lr.setari_model(a)
    m = ModelTrepte(**{**MIC, "rata_invatare": 6e-4, "incalzire_secunde": s["incalzire_secunde"],
                       "racire_secunde": s["racire_secunde"]})
    buget = 20 * 60.0
    # de mână: încălzire 60 s (0 → 6e-4), constantă, răcire liniară la 0 în ultimele 300 s
    assert m.rata_dupa_ceas(0, buget) == 0.0
    assert m.rata_dupa_ceas(30, buget) == pytest.approx(3e-4)
    assert m.rata_dupa_ceas(60, buget) == pytest.approx(6e-4)
    assert m.rata_dupa_ceas(600, buget) == pytest.approx(6e-4)
    assert m.rata_dupa_ceas(900, buget) == pytest.approx(6e-4)
    assert m.rata_dupa_ceas(1050, buget) == pytest.approx(3e-4)
    assert m.rata_dupa_ceas(1200, buget) == 0.0
    # 15 minute: 0,75 / 3,75 (ca proba (1)-15 din R0); valorile date de mână rămân neatinse
    b = lr.argumente(["--iesire", "x", "--minute", "15"])
    assert (b.incalzire_minute, b.racire_minute) == pytest.approx((0.75, 3.75))
    c = lr.argumente(["--iesire", "x", "--minute", "15", "--incalzire-minute", "2", "--racire-minute", "0"])
    assert (c.incalzire_minute, c.racire_minute) == (2.0, 0.0)
    with pytest.raises(SystemExit):
        lr.argumente(["--iesire", "x", "--minute", "10", "--incalzire-minute", "6", "--racire-minute", "5"])


# (c) curba: ceasul oprit la măsurare, felia identică ---------------------------------------------------------------

class _CeasFals:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


def test_ceasul_antrenarii_se_opreste_cat_se_masoara():
    m = _gata()
    ceas = _CeasFals()
    rate = []

    def pas_fals(loturi, faza, rata=None):
        rate.append(rata)
        ceas.t += 10.0  # un pas = 10 s
        return {"pierdere": 1.0, "norma_gradient": 0.0}

    m.pas_optimizator = pas_fals
    m.racire_secunde = 300.0
    puncte = []

    def masoara(s):
        puncte.append(s["secunde"])
        ceas.t += 100.0  # o măsurare = 100 s de ceas, care nu se socotesc

    r = lr.bucla(m, _sir(), 600.0, masoara=masoara, secunde_curba=300.0, ceas=ceas)
    assert puncte == [0.0, 300.0, 600.0]
    assert r["pasi"] == 60 and r["masurari"] == 3
    assert r["secunde_antrenare"] == 600.0 and r["secunde_pauza_masurare"] == 300.0 and r["secunde_ceas"] == 900.0
    # rata după ceasul antrenării: răcirea începe la 300 s de antrenare, nu de ceas
    assert rate[29] == pytest.approx(1e-3) and rate[30] == pytest.approx(1e-3) and rate[45] == pytest.approx(5e-4)


def test_felia_identica_intre_rulari_si_taiata_ca_judecatorul(tmp_path):
    texte = {"a": "Ana are mere.\n\nIon are pere.\n\n" * 50, "b": "Ploua peste dealuri.\n\n" * 80}
    validari, amprente = _felii(tmp_path, texte)
    f1 = lr.Felie(300, validari, amprente)
    f2 = lr.Felie(300, validari, amprente)
    assert f1.sha256 == f2.sha256 and f1.texte == f2.texte
    assert all(len(t) <= 300 for t in f1.texte.values())
    assert f1.octeti == sum(len(t.encode("utf-8")) for t in f1.texte.values())
    assert lr.Felie(400, validari, amprente).sha256 != f1.sha256
    m = _gata()
    m.vocabular = sorted(set("".join(texte.values()))) + ["�"]
    m._pregateste_reteaua()
    assert f1.noteaza(m) == f2.noteaza(m) > 0
    # un fișier schimbat → felia refuză (amprenta judecătorului)
    (tmp_path / "a.txt").write_text("altceva", encoding="utf-8")
    from module.examen_romana import AmprentaGresita
    with pytest.raises(AmprentaGresita):
        lr.Felie(300, validari, amprente)


def test_minutele_pana_la_tinta_interpolat():
    curba = [{"minut": 0, "nota_felie": 3.0}, {"minut": 5, "nota_felie": 2.0}, {"minut": 10, "nota_felie": 1.0}]
    assert lr.minute_pana_la_tinta(curba, 1.5) == pytest.approx(7.5)
    assert lr.minute_pana_la_tinta(curba, 2.0) == pytest.approx(5.0)
    assert lr.minute_pana_la_tinta(curba, 0.5) is None
    assert lr.minute_pana_la_tinta(curba, None) is None
    assert lr.minute_pana_la_tinta(curba, 3.5) == 0.0


def test_tinta_implicita_doar_pentru_felia_judecatorului():
    t = lr.tinta_implicita(2000)
    assert t["valoare"] is None and "calibrăm din R0" in t["sursa"]


# (d) cap-coadă pe procesor ----------------------------------------------------------------------------------------

def test_unealta_cap_coada(tmp_path, monkeypatch):
    from teste.bucati_mici import TEXT, scrie_bucati

    s = scrie_bucati(tmp_path / "date")
    monkeypatch.setattr(lt, "BUCATI", s["director"])
    monkeypatch.setattr(lt, "VALIDARE", s["cale_validare"])
    monkeypatch.setattr(lt, "TOKENIZER", s["cale_tokenizer"])
    validari, amprente = _felii(tmp_path, {"felie_1": TEXT, "felie_2": TEXT[500:]})
    monkeypatch.setattr(lr, "VALIDARI_FELIE", validari)
    monkeypatch.setattr(lr, "AMPRENTE_FELIE", amprente)
    iesire = tmp_path / "S146_mic"
    argv = ["--minute", "0.1", "--minute-curba", "0.025", "--dispozitiv", "cpu", "--straturi", "1", "--capete", "2",
            "--n-emb", "16", "--context", "32", "--lot", "2", "--adunare", "2", "--rata", "3e-3",
            "--caractere-felie", "1500", "--secunde-intre-randuri", "1", "--fara-examene", "--iesire", str(iesire)]
    assert lr.main(argv) == 0
    r = json.loads((iesire / "rezultat.json").read_text(encoding="utf-8"))
    assert r["setari_model"]["k_bucata"] == 1 and r["bucla"]["pasi"] > 0 and r["bucla"]["oprit"] is None
    assert r["felie"]["caractere"] == 1500 and len(r["felie"]["sha256"]) == 64
    assert r["tinta_felie"]["valoare"] is None and r["minute_pana_la_tinta"] == "n-a ajuns"
    with (iesire / "curba.csv").open(encoding="utf-8") as f:
        curba = list(csv.DictReader(f))
    minute = [float(p["minut"]) for p in curba]
    assert len(curba) >= 4 and minute[0] == 0.0 and minute == sorted(minute)
    assert minute[-1] == pytest.approx(0.1, abs=0.02)
    assert float(curba[-1]["nota_felie"]) < float(curba[0]["nota_felie"])  # nota scade
    with (iesire / "progres.csv").open(encoding="utf-8") as f:
        progres = list(csv.DictReader(f))
    assert len(progres) >= 2 and float(progres[-1]["eroare"]) < float(progres[0]["eroare"])  # eroarea scade
    assert (iesire / "model.pt").exists()
    with pytest.raises(SystemExit):  # nu scrie peste o ieșire existentă
        lr.main(argv)
