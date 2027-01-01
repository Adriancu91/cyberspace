"""S270: unealta chatului pe stație (unelte/chat_statie.py) — cu un model fals, fără placă, fără rețea."""

from __future__ import annotations

import datetime as dt
import json
import os
import threading
import time
import urllib.request
from pathlib import Path

import pytest

from module.interfata.catalog import ROL_CREIER, ROL_OM, Catalog
from unelte import chat_statie as cs


class ModelFals:
    def __init__(self, raspuns: str) -> None:
        self.raspuns = raspuns
        self.primite: list[tuple[str, int]] = []

    def genereaza(self, inceput: str, lungime: int) -> str:
        self.primite.append((inceput, lungime))
        return (self.raspuns + " " * lungime)[:lungime]


# --- tăierea și forma ---------------------------------------------------------------------------------------------

def test_forma_intrebarii():
    assert cs.forma_intrebarii("Ce mai faci?") == "Întrebare: Ce mai faci?\nRăspuns:"


@pytest.mark.parametrize("brut, asteptat", [
    ("  Bine, mersi.  ", "Bine, mersi."),
    (" Bine.\nÎntrebare: altceva\nRăspuns: x", "Bine."),
    (" Bine.\nintrebare: altceva", "Bine."),
    (" Bine.\n  ÎNTREBARE: altceva", "Bine."),
    (" Bine.\nINTREBARE : x", "Bine."),
    (" Rând unu.\nRând doi.<|endoftext|>Întrebare: x", "Rând unu.\nRând doi."),
    (" Despre o întrebare: e bună.\nMai departe.", "Despre o întrebare: e bună.\nMai departe."),
])
def test_taie_raspuns(brut, asteptat):
    assert cs.taie_raspuns(brut) == asteptat


def test_creierul_incarca_lenes_si_taie():
    incarcari = []
    model = ModelFals(" Bucureşti.\nÎntrebare: următoarea")

    def incarcator(cale, dispozitiv):
        incarcari.append((str(cale), dispozitiv))
        return model

    creier = cs.CreierStatie("m.pt", "Kronos, noaptea 2 (pasul 5)", "cuda", incarcator)
    assert not creier.incarcat and incarcari == []
    assert creier.raspunde("Care este capitala?", 900) == "Bucureşti."
    assert creier.raspunde("Din nou?", 900) == "Bucureşti."
    assert incarcari == [("m.pt", "cuda")]
    assert model.primite[0] == ("Întrebare: Care este capitala?\nRăspuns:", 900)


# --- dialogul -----------------------------------------------------------------------------------------------------

def _catalog(tmp_path: Path) -> Catalog:
    c = Catalog(tmp_path / "d.sqlite")
    a = c.conversatie_noua("prima")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Salut")
    r1 = c.adauga_mesaj(a, ROL_CREIER, "K", "Bună.\n\n\nCe  faci?")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Bine")
    r2 = c.adauga_mesaj(a, ROL_CREIER, "K", "Mă bucur.")
    b = c.conversatie_noua("a doua")
    c.adauga_mesaj(b, ROL_OM, "Tu", "2+2?")
    r3 = c.adauga_mesaj(b, ROL_CREIER, "K", "5")
    c.adauga_mesaj(b, ROL_OM, "Tu", "fără răspuns")  # creierul n-a răspuns: nu intră
    c.apreciaza(r2["id"], 1)                           # doar bine: rămâne originalul
    c.apreciaza(r3["id"], -1, "4")                     # răspunsul corect ar fi 4
    c.apreciaza(r1["id"], None, None)
    return c


def test_strange_randuri_fara_cuvinte_schimbate():
    text = "A b.\n\n\n  \nC  d.\n\nE"
    strans = cs.strange_randuri(text)
    assert strans == "A b.\nC  d.\nE"
    assert strans.split() == text.split()


def test_dialog_original_si_indreptat(tmp_path):
    c = _catalog(tmp_path)
    d = dt.date(2027, 1, 2)
    n = cs.salveaza_dialog(c, tmp_path / "dialog", d, "a51a464f" + "0" * 56)
    assert n == 3
    orig = (tmp_path / "dialog" / "2027-01-02_noaptea2_a51a464f-original.txt").read_text(encoding="utf-8")
    ind = (tmp_path / "dialog" / "2027-01-02_noaptea2_a51a464f-indreptat.txt").read_text(encoding="utf-8")
    assert orig == ("Întrebare: Salut\nRăspuns: Bună.\nCe  faci?\nÎntrebare: Bine\nRăspuns: Mă bucur.\n\n"
                    "Întrebare: 2+2?\nRăspuns: 5\n")
    assert ind == ("Întrebare: Salut\nRăspuns: Bună.\nCe  faci?\nÎntrebare: Bine\nRăspuns: Mă bucur.\n\n"
                   "Întrebare: 2+2?\nRăspuns: 4\n")


def test_dialog_gol(tmp_path):
    assert cs.salveaza_dialog(Catalog(tmp_path / "g.sqlite"), tmp_path / "dl", dt.date(2027, 1, 2), "f" * 64) == 0
    assert (tmp_path / "dl" / "2027-01-02_noaptea2_ffffffff-original.txt").read_text(encoding="utf-8") == ""


# --- cele patru motive de oprire ----------------------------------------------------------------------------------

def _dosare(tmp_path):
    lucru, lab = tmp_path / "lucru", tmp_path / "lab"
    lucru.mkdir()
    lab.mkdir()
    return lucru, lab


def _nimic():
    return (300, 35)


def test_fara_motiv(tmp_path):
    lucru, lab = _dosare(tmp_path)
    vechi = lab / "urmatorul-test.txt"
    vechi.write_text("vechi", encoding="utf-8")
    os.utime(vechi, (time.time() - 3600, time.time() - 3600))
    (lab / "laborator-ocupat.txt").write_text("LIBER (executant)", encoding="utf-8")
    assert cs.motiv_de_oprire(time.time() - 60, lucru, lab, _nimic) is None
    (lab / "laborator-ocupat.txt").write_text("OCUPAT (executant; S271 notele N1 N2)", encoding="utf-8")
    assert cs.motiv_de_oprire(time.time() - 60, lucru, lab, _nimic) is None


@pytest.mark.parametrize("nume", ["porneste-test.txt", "urmatorul-test.txt"])
def test_oprire_a_semn_nou(tmp_path, nume):
    lucru, lab = _dosare(tmp_path)
    pornit = time.time() - 60
    (lab / nume).write_text("Centrul: lista", encoding="utf-8")
    assert nume in cs.motiv_de_oprire(pornit, lucru, lab, _nimic)


def test_oprire_b_ocupat_altcineva(tmp_path):
    lucru, lab = _dosare(tmp_path)
    (lab / "laborator-ocupat.txt").write_text("OCUPAT (centrul, proba)", encoding="utf-8")
    assert "OCUPAT" in cs.motiv_de_oprire(time.time(), lucru, lab, _nimic)


def test_oprire_c_opreste(tmp_path):
    lucru, lab = _dosare(tmp_path)
    (lucru / "OPRESTE").write_text("x", encoding="utf-8")
    assert "OPRESTE" in cs.motiv_de_oprire(time.time(), lucru, lab, _nimic)


@pytest.mark.parametrize("placa", [(7001, 50), (500, 84)])
def test_oprire_d_placa(tmp_path, placa):
    lucru, lab = _dosare(tmp_path)
    assert "placa" in cs.motiv_de_oprire(time.time(), lucru, lab, lambda: placa)


# --- serverul: doar 127.0.0.1 (+ Tailscale), niciodată 0.0.0.0 ----------------------------------------------------

def test_nu_asculta_pe_toate_adresele():
    from module.interfata import retea
    from module.interfata.server import ServerInterfata

    assert cs.retea is retea  # unealta folosește aceleași adrese ca pagina din noiembrie
    assert retea.adrese_de_ascultat("0.0.0.0") == ["127.0.0.1"]
    assert retea.adrese_de_ascultat(None) == ["127.0.0.1"]
    assert retea.adrese_de_ascultat("100.90.1.2") == ["127.0.0.1", "100.90.1.2"]
    with pytest.raises(ValueError):
        ServerInterfata("0.0.0.0", 0, None)  # type: ignore[arg-type]


def test_opreste_asteapta_randul_din_jurnal(tmp_path):
    lucru = tmp_path / "l"
    lucru.mkdir()
    cs.jurnal(lucru, "oprit: vechi; schimburi 0")

    def chat():  # ca ruleaza(): vede OPRESTE și scrie „oprit:”
        while not (lucru / "OPRESTE").exists():
            time.sleep(0.01)
        cs.jurnal(lucru, "oprit: există OPRESTE; schimburi 2")

    fir = threading.Thread(target=chat, daemon=True)
    fir.start()
    assert cs.opreste(lucru, asteapta=5, pas=0.02) is True
    assert (lucru / "OPRESTE").read_text(encoding="utf-8").startswith("executant ")
    assert cs.opreste(tmp_path / "gol", asteapta=0.1, pas=0.02) is False


def test_ruleaza_cap_la_cap(tmp_path):
    lucru, lab = _dosare(tmp_path)
    kgr = tmp_path / "model_513_pas_123819.kgr"
    kgr.write_bytes(b"kgr")
    model = ModelFals(" Răspunsul.\n\nAl doilea rând.\nÎntrebare: nu")
    rez: dict = {}

    def porneste():
        rez["motiv"] = cs.ruleaza(tmp_path / "m.pt", kgr, 900, 0, lucru, lab, "cpu", 0.05,
                                  lambda c, d: model, _nimic, tailscale=None)

    import socket
    fir = threading.Thread(target=porneste, daemon=True)
    # portul 0: îl aflăm din jurnal
    fir.start()
    capat = time.time() + 10
    while time.time() < capat and not (lucru / "jurnal_chat.txt").exists():
        time.sleep(0.05)
    rand = (lucru / "jurnal_chat.txt").read_text(encoding="utf-8")
    assert "calculatorul" in rand and "legătura privată" not in rand
    port = int(rand.split("port ")[1].split(",")[0])
    cerere = urllib.request.Request(f"http://127.0.0.1:{port}/api/mesaj", method="POST",
                                    data=json.dumps({"text": "Ce e?", "conversatie": None}).encode("utf-8"),
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(cerere, timeout=10) as r:
        raspuns = json.loads(r.read().decode("utf-8"))
    assert raspuns["raspuns"]["text"] == "Răspunsul.\n\nAl doilea rând."
    assert raspuns["raspuns"]["autor"] == "Kronos, noaptea 2 (pasul 123819)"
    (lucru / "OPRESTE").write_text("test", encoding="utf-8")
    fir.join(10)
    assert rez["motiv"] == "există OPRESTE"
    azi = dt.date.today().isoformat()
    sha8 = cs.sha256(kgr)[:8]
    orig = (lucru / "dialog" / f"{azi}_noaptea2_{sha8}-original.txt").read_text(encoding="utf-8")
    assert orig == "Întrebare: Ce e?\nRăspuns: Răspunsul.\nAl doilea rând.\n"
    jurnal = (lucru / "jurnal_chat.txt").read_text(encoding="utf-8")
    assert "oprit: există OPRESTE; schimburi 1" in jurnal
    with socket.socket() as s:
        assert s.connect_ex(("127.0.0.1", port)) != 0
