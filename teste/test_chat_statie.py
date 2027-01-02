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


# --- S273 (a): răspunsul scurt ------------------------------------------------------------------------------------

def _e_inceput(scurt: str, intreg: str) -> bool:
    return intreg.startswith(scurt) and len(scurt) <= 280


@pytest.mark.parametrize("intreg, asteptat", [
    ("Prima frază. A doua frază! A treia frază? A patra.", "Prima frază. A doua frază!"),
    ("Doar una.", "Doar una."),
    ("Prima frază…\nA doua frază. Alta.", "Prima frază…\nA doua frază."),
    ("Ce mai faci... Bine. Foarte bine.", "Ce mai faci... Bine."),
    # „1815.” nu închide fraza: prima frază ține până la „schimbat.”
    ("Napoleon a murit în 1815. Apoi lumea s-a schimbat. Altceva. Și iar.",
     "Napoleon a murit în 1815. Apoi lumea s-a schimbat. Altceva."),
    ("Casa nr. 5 este mare. Strada este lungă. Orașul.", "Casa nr. 5 este mare. Strada este lungă."),
    ("Vezi art. 3 din lege. Citește dr. Popescu. Gata.", "Vezi art. 3 din lege. Citește dr. Popescu."),
    ("Mere, pere etc. sunt fructe bune. Legume sunt multe. Rest.", "Mere, pere etc. sunt fructe bune. Legume sunt multe."),
    ("Ai o casă la mare. E ok. Nu știu. Poate.", "Ai o casă la mare. E ok. Nu știu."),
    ("Fără niciun sfârșit de frază aici", "Fără niciun sfârșit de frază aici"),
    ("a.b.c este un nume. Altul.", "a.b.c este un nume. Altul."),
])
def test_scurteaza_fraze(intreg, asteptat):
    scurt = cs.scurteaza(intreg)
    assert scurt == asteptat
    assert _e_inceput(scurt, intreg)


def test_scurteaza_280_de_litere():
    lunga = "Aceasta " + "foarte " * 60 + "lungă. A doua."          # prima frază are peste 280 de litere
    scurt = cs.scurteaza(lunga)
    assert len(scurt) <= 280 and _e_inceput(scurt, lunga)
    assert scurt.endswith("foarte") and not scurt.endswith(" ")
    doua = "Prima propoziție e scurtă. " + "Cuvânt " * 60 + "capăt."  # a doua frază trece de 280: rămâne prima
    assert cs.scurteaza(doua) == "Prima propoziție e scurtă."


def test_scurteaza_fara_spatiu_si_gol():
    fara = "x" * 500
    assert cs.scurteaza(fara) == "x" * 280
    assert cs.scurteaza("") == ""
    # nimic închis ca frază, un singur spațiu foarte devreme: se taie la el
    assert cs.scurteaza("ab " + "y" * 400) == "ab"


def test_scurteaza_niciun_cuvant_schimbat():
    texte = ["Domnule președinte, stimați colegi. Vreau să spun ceva. Și încă ceva.",
             "Răspuns: 1. primul 2. al doilea. Apoi gata. Final.",
             "  Rând cu spații.  Altul.  ", "Ce?! Da! Nu."]
    for t in texte:
        s = cs.scurteaza(t)
        assert _e_inceput(s, t) and s.split() == t.split()[:len(s.split())]


def test_creierul_da_textul_scurt_si_pastreaza_intregul():
    intreg = " Prima frază aici. A doua frază aici. A treia frază aici.\nÎntrebare: alta"
    creier = cs.CreierStatie("m.pt", "K", "cpu", lambda c, d: ModelFals(intreg))
    assert creier.raspunde("?", 900) == "Prima frază aici. A doua frază aici."
    brut = creier.ia_brut()
    assert brut["intreg"] == "Prima frază aici. A doua frază aici. A treia frază aici."
    assert brut["generat"].startswith(intreg)
    assert creier.ia_brut() is None
    assert creier.ce_stie == cs.CE_STIE


# --- S273 (b): rândul de sus ----------------------------------------------------------------------------------------

def test_randul_de_sus_doar_in_pagina_uneltei():
    from module.interfata.server import DIRECTOR_STATIC

    fisier = DIRECTOR_STATIC / "index.html"
    inainte = fisier.read_bytes()
    pagina = cs.pagina_statie().decode("utf-8")
    assert fisier.read_bytes() == inainte                       # fișierul din module/ rămâne neschimbat
    assert pagina.count('<p id="ce-stie">') == 1
    assert "engleză simplă" not in pagina and "Kronos, modelul nopții 2: scrie în română" in pagina
    assert "engleză simplă" in inainte.decode("utf-8")
    # restul paginii e la fel
    vechi = inainte.decode("utf-8")
    a, b = vechi.split('<p id="ce-stie">', 1)
    assert pagina.startswith(a) and pagina.endswith(b.split("</p>", 1)[1])


# --- S273 (c) și (d): numărătoarea și fișierul „date” ----------------------------------------------------------------

def _catalog_note(tmp_path: Path) -> Catalog:
    c = Catalog(tmp_path / "n.sqlite")
    a = c.conversatie_noua("prima")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Î1")
    r1 = c.adauga_mesaj(a, ROL_CREIER, "K", "R1 bun")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Î2")
    r2 = c.adauga_mesaj(a, ROL_CREIER, "K", "R2 greșit")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Î3")
    r3 = c.adauga_mesaj(a, ROL_CREIER, "K", "R3 rău")
    c.adauga_mesaj(a, ROL_OM, "Tu", "Î4")
    c.adauga_mesaj(a, ROL_CREIER, "K", "R4 fără notă")
    b = c.conversatie_noua("a doua")
    c.adauga_mesaj(b, ROL_OM, "Tu", "Î5")
    r5 = c.adauga_mesaj(b, ROL_CREIER, "K", "R5 fără notă, dar scris")
    c.conversatie_noua("goală")
    p = c.conversatie_noua(cs.PROBA)
    c.adauga_mesaj(p, ROL_OM, "Tu", "Care este capitala Franței?")
    rp = c.adauga_mesaj(p, ROL_CREIER, "K", "Proba")
    c.apreciaza(r1["id"], 1)
    c.apreciaza(r2["id"], -1, "Răspunsul lui Adrian")
    c.apreciaza(r3["id"], -1)
    c.apreciaza(r5["id"], None, "Scris fără notă")
    c.apreciaza(rp["id"], 1)                                   # proba executantului: nu intră nicăieri
    return c


def test_numara(tmp_path):
    assert cs.numara(_catalog_note(tmp_path)) == {
        "discutii": 3, "discutii_cu_schimburi": 2, "schimburi": 5, "cu_raspuns_scris": 2, "cu_bine": 1,
        "cu_rau_fara_raspuns_scris": 1, "fara_nota": 1, "in_fisierul_date": 3}


def test_numara_nu_schimba_baza(tmp_path):
    c = _catalog_note(tmp_path)
    inainte = (tmp_path / "n.sqlite").read_bytes()
    cs.numara(c)
    assert (tmp_path / "n.sqlite").read_bytes() == inainte


def test_fisierul_date(tmp_path):
    c = _catalog_note(tmp_path)
    n = cs.salveaza_dialog(c, tmp_path / "dialog", dt.date(2027, 1, 2), "a51a464f" + "0" * 56)
    assert n == 6                                              # original / îndreptat: toate, ca la S270
    date = (tmp_path / "dialog" / "2027-01-02_noaptea2_a51a464f-date.txt").read_text(encoding="utf-8")
    assert date == ("Întrebare: Î1\nRăspuns: R1 bun\nÎntrebare: Î2\nRăspuns: Răspunsul lui Adrian\n\n"
                    "Întrebare: Î5\nRăspuns: Scris fără notă\n")
    orig = (tmp_path / "dialog" / "2027-01-02_noaptea2_a51a464f-original.txt").read_text(encoding="utf-8")
    assert "R3 rău" in orig and "R4 fără notă" in orig and "Proba" in orig


def test_main_numara(tmp_path, capsys):
    _catalog_note(tmp_path).conversatii()
    os.replace(tmp_path / "n.sqlite", tmp_path / "discutii.sqlite")
    assert cs.main(["numara", "--lucru", str(tmp_path)]) == 0
    rez = json.loads((tmp_path / "numaratoare.json").read_text(encoding="utf-8"))
    assert rez["schimburi"] == 5 and rez["in_fisierul_date"] == 3
    assert "Î1" not in (tmp_path / "numaratoare.json").read_text(encoding="utf-8")


def test_ocupat_permis_pentru_s273_s274(tmp_path):
    lucru, lab = _dosare(tmp_path)
    for s in ("S273 chat: unealta", "S274 numărătoare, procesor"):
        (lab / "laborator-ocupat.txt").write_text(f"OCUPAT (executant; {s})", encoding="utf-8")
        assert cs.motiv_de_oprire(time.time(), lucru, lab, _nimic) is None


def test_ruleaza_pagina_noua_si_brut(tmp_path):
    lucru, lab = _dosare(tmp_path)
    kgr = tmp_path / "model_513_pas_123819.kgr"
    kgr.write_bytes(b"kgr")
    intreg = " Prima frază lungă. A doua frază lungă. A treia frază lungă.\nÎntrebare: nu"
    rez: dict = {}
    fir = threading.Thread(target=lambda: rez.setdefault("motiv", cs.ruleaza(
        tmp_path / "m.pt", kgr, 900, 0, lucru, lab, "cpu", 0.05, lambda c, d: ModelFals(intreg), _nimic,
        tailscale=None)), daemon=True)
    fir.start()
    capat = time.time() + 10
    while time.time() < capat and not (lucru / "jurnal_chat.txt").exists():
        time.sleep(0.05)
    port = int((lucru / "jurnal_chat.txt").read_text(encoding="utf-8").split("port ")[1].split(",")[0])
    for cale in ("/", "/index.html"):
        with urllib.request.urlopen(f"http://127.0.0.1:{port}{cale}", timeout=10) as r:
            pagina = r.read().decode("utf-8")
        assert cs.CE_STIE.split(":")[0] in pagina and "engleză simplă" not in pagina
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/stare", timeout=10) as r:
        assert json.loads(r.read().decode("utf-8"))["ce_stie"] == cs.CE_STIE
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/stil.css", timeout=10) as r:
        assert r.status == 200
    cerere = urllib.request.Request(f"http://127.0.0.1:{port}/api/mesaj", method="POST",
                                    data=json.dumps({"text": "Ce e?", "conversatie": None}).encode("utf-8"),
                                    headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(cerere, timeout=10) as r:
        raspuns = json.loads(r.read().decode("utf-8"))["raspuns"]
    assert raspuns["text"] == "Prima frază lungă. A doua frază lungă."
    (lucru / "OPRESTE").write_text("test", encoding="utf-8")
    fir.join(10)
    randuri = (lucru / "brut.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(randuri) == 1
    b = json.loads(randuri[0])
    assert b["mesaj"] == raspuns["id"] and b["intreg"] == "Prima frază lungă. A doua frază lungă. A treia frază lungă."
    assert set(b) == {"ora", "mesaj", "conversatie", "intreg", "generat"}
    date = next((lucru / "dialog").glob("*-date.txt")).read_text(encoding="utf-8")
    assert date == ""                                          # fără notă: nu intră în date
