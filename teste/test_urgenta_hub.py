"""S191 / C-200: oprirea de urgență din hub (unelte/live_hub.py) — fără rețea, cu procese false."""
import datetime as dt
import importlib.util
import json
from pathlib import Path

_cale = Path(__file__).resolve().parents[1] / "unelte" / "live_hub.py"
_spec = importlib.util.spec_from_file_location("live_hub_urgenta", _cale)
live_hub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(live_hub)

ACUM = lambda: dt.datetime(2026, 12, 14, 20, 0, 0)  # noqa: E731
LAB = [".venv/Scripts/python", "-X", "utf8", "unelte/laborator_date.py", "--minute", "608"]
ORCH = [".venv/Scripts/python", "-X", "utf8", "unelte/antrenare_lunga.py", "--config", "config/x.toml", "--ore", "3"]


class Fals:
    """Înregistrează opririle cerute, fără să atingă vreun proces."""

    def __init__(self):
        self.orch, self.proc = [], []

    def opreste_orch(self, config):
        self.orch.append(config)
        return f"buton apăsat ({config})"

    def opreste_proc(self, pid):
        self.proc.append(pid)
        return f"procesul {pid} oprit"


def _urgenta(tmp_path, text, comanda=LAB, pid=1234, instalat=True):
    jurnal = tmp_path / "luate.json"
    if instalat:
        jurnal.write_text(json.dumps({"luate": []}), encoding="utf-8")
    sursa = {"text": text}
    f = Fals()
    u = live_hub.Urgenta(lambda: sursa["text"], pid, comanda, jurnal, opreste_orch=f.opreste_orch,
                         opreste_proc=f.opreste_proc, jurnal=lambda s: None, acum=ACUM)
    return u, f, sursa, jurnal


def test_rand_bun_opreste_laboratorul(tmp_path):
    u, f, _, jurnal = _urgenta(tmp_path, "# Urgență\n\n- 3 · nou · opreste · placa prea caldă\n")
    c = u.tura()
    assert c["nr"] == 3 and f.proc == [1234] and f.orch == []
    assert u.raspuns["nr"] == 3 and u.raspuns["stare"] == "gata" and "laborator" in u.raspuns["ce"]
    j = json.loads(jurnal.read_text(encoding="utf-8"))
    assert [x["nr"] for x in j["luate"]] == [3] and j["luate"][0]["motiv"] == "placa prea caldă"


def test_acelasi_numar_a_doua_oara_nimic(tmp_path):
    u, f, _, _ = _urgenta(tmp_path, "- 3 · nou · opreste · x\n")
    u.tura()
    assert u.tura() is None and u.tura() is None
    assert f.proc == [1234]


def test_numar_mai_mic_nimic(tmp_path):
    u, f, sursa, _ = _urgenta(tmp_path, "- 5 · nou · opreste · x\n")
    u.tura()
    sursa["text"] = "- 5 · nou · opreste · x\n- 4 · nou · opreste · alt motiv\n"
    assert u.tura() is None
    assert f.proc == [1234]
    sursa["text"] += "- 6 · nou · opreste · iar\n"
    assert u.tura()["nr"] == 6 and f.proc == [1234, 1234]


def test_alt_nivel_sau_text_strain_refuzat(tmp_path):
    text = ("- 7 · nou · reporneste · nu\n"
            "- 8 · vechi · opreste · nu\n"
            "-9 · nou · opreste · fără spațiu\n"
            "- x · nou · opreste · fără număr\n"
            "- 10 · nou · opreste\n"
            "- 11 · nou · OPRESTE · altă scriere\n")
    u, f, _, jurnal = _urgenta(tmp_path, text)
    assert u.tura() is None
    assert f.proc == [] and f.orch == []
    assert u.raspuns["stare"] == "refuzat"
    assert json.loads(jurnal.read_text(encoding="utf-8")) == {"luate": []}


def test_fisier_gol_sau_nicio_cerere_nimic(tmp_path):
    for text in ("", "# Urgență Windows\n\nÎncă nicio cerere.\n", None):
        u, f, _, _ = _urgenta(tmp_path, text)
        assert u.tura() is None and f.proc == [] and u.raspuns is None


def test_hubul_care_nu_raspunde_sare_tura(tmp_path):
    jurnal = tmp_path / "luate.json"
    jurnal.write_text(json.dumps({"luate": []}), encoding="utf-8")
    f = Fals()

    def cade():
        raise OSError("hub căzut")

    u = live_hub.Urgenta(cade, 1234, LAB, jurnal, opreste_orch=f.opreste_orch, opreste_proc=f.opreste_proc,
                         jurnal=lambda s: None, acum=ACUM)
    assert u.tura() is None and f.proc == []
    # și bucla merge mai departe: trimite stările ca de obicei
    log = tmp_path / "r.log"
    log.write_text("[  1.00 min] bucati    pași    531  eroare 6.6218\n", encoding="utf-8")
    trimise, ture = [], iter([False, False, False, True])
    rez = live_hub.bucla(log, trimise.append, "S193", "x", 608, gata=lambda: next(ture), dormi=lambda s: None,
                         cu_placa=False, jurnal=lambda s: None, urgenta=u)
    assert rez == {"trimise": 4, "sarite": 0} and f.proc == []
    assert all("urgenta" not in d for d in trimise)


def test_instalarea_trece_numerele_existente_fara_actiune(tmp_path):
    u, f, sursa, jurnal = _urgenta(tmp_path, "- 1 · nou · opreste · veche\n- 2 · nou · opreste · veche\n",
                                   instalat=False)
    assert u.tura() is None and f.proc == []
    j = json.loads(jurnal.read_text(encoding="utf-8"))
    assert [x["nr"] for x in j["luate"]] == [1, 2]
    assert all("instalare" in x["ce"] for x in j["luate"])
    sursa["text"] += "- 3 · nou · opreste · nouă\n"
    assert u.tura()["nr"] == 3 and f.proc == [1234]


def test_mai_multe_noi_deodata_se_executa_doar_cea_mai_mare(tmp_path):
    u, f, _, jurnal = _urgenta(tmp_path, "- 1 · nou · opreste · a\n- 2 · nou · opreste · b\n")
    assert u.tura()["nr"] == 2 and f.proc == [1234]
    j = json.loads(jurnal.read_text(encoding="utf-8"))
    assert [x["nr"] for x in j["luate"]] == [1, 2]


def test_alegerea_a_sau_b_dupa_felul_rularii(tmp_path):
    assert live_hub.fel_rulare(ORCH) == {"fel": "orchestrator", "config": "config/x.toml"}
    rec = ["python", "unelte\\antrenare_recalcul.py", "--config", "config/y.toml", "--ore", "5"]
    assert live_hub.fel_rulare(rec) == {"fel": "orchestrator", "config": "config/y.toml"}
    assert live_hub.fel_rulare(LAB) == {"fel": "proces", "unde": "laborator"}
    assert live_hub.fel_rulare(["python", "lucru/cascada/S99_proba/s99.py"])["fel"] == "proces"
    assert live_hub.fel_rulare(None) == {"fel": "proces", "unde": "necunoscut"}
    # (a): butonul Kronos, „preluat” până se încheie rularea, apoi „gata”
    u, f, _, jurnal = _urgenta(tmp_path, "- 1 · nou · opreste · test", comanda=ORCH)
    u.tura()
    assert f.orch == ["config/x.toml"] and f.proc == [] and u.raspuns["stare"] == "preluat"
    u.incheie()
    assert u.raspuns["stare"] == "gata"
    assert json.loads(jurnal.read_text(encoding="utf-8"))["luate"][0]["stare"] == "gata"


def test_fara_pid_refuzat(tmp_path):
    u, f, _, _ = _urgenta(tmp_path, "- 1 · nou · opreste · x", pid=None)
    u.tura()
    assert f.proc == [] and u.raspuns["stare"] == "refuzat"


def test_comanda_dupa_pid(tmp_path):
    (tmp_path / "S193.json").write_text(json.dumps({"sarcina": "S193", "comanda": LAB, "pid": 77,
                                                    "pornita": "2026-12-14T19:05:00"}), encoding="utf-8")
    (tmp_path / "S10.json").write_text(json.dumps({"sarcina": "S10", "comanda": ["x"], "pid": 77,
                                                   "pornita": "2026-10-21T08:29:00", "cod": 0}), encoding="utf-8")
    assert live_hub.comanda_dupa_pid(77, tmp_path) == LAB
    assert live_hub.comanda_dupa_pid(78, tmp_path) is None


def test_opreste_proces_fara_F_apoi_cu_F():
    comenzi = []
    stare = {"viu": True}

    def ruleaza(cmd, **kw):
        comenzi.append(cmd)
        if "/F" in cmd:
            stare["viu"] = False

    msg = live_hub.opreste_proces(55, viu=lambda p: stare["viu"], ruleaza=ruleaza, dormi=lambda s: None,
                                  asteptare=10, pas=5)
    assert comenzi == [["taskkill", "/PID", "55", "/T"], ["taskkill", "/PID", "55", "/T", "/F"]]
    assert "/F" in msg and "nevalidă" in msg
    comenzi.clear()
    stare["viu"] = False
    live_hub.opreste_proces(55, viu=lambda p: stare["viu"], ruleaza=ruleaza, dormi=lambda s: None)
    assert comenzi == [["taskkill", "/PID", "55", "/T"]]


def test_raspunsul_ajunge_in_live_kronos_json(tmp_path):
    u, f, _, _ = _urgenta(tmp_path, "- 2 · nou · opreste · proba")
    log = tmp_path / "r.log"
    log.write_text("[  1.00 min] bucati    pași    531  eroare 6.6218\n", encoding="utf-8")
    trimise, ture = [], iter([False, False, True])
    live_hub.bucla(log, trimise.append, "S193", "x", 608, gata=lambda: next(ture), dormi=lambda s: None,
                   cu_placa=False, jurnal=lambda s: None, urgenta=u)
    assert trimise[0]["urgenta"]["nr"] == 2 and trimise[0]["urgenta"]["stare"] == "gata"
    assert trimise[-1]["stare"] == "LIBER" and trimise[-1]["urgenta"]["nr"] == 2
    assert f.proc == [1234]


def test_cititorul_local(tmp_path):
    c = live_hub.cititor_local(tmp_path / "u.md")
    assert c() == ""
    (tmp_path / "u.md").write_text("- 1 · nou · opreste · proba\n", encoding="utf-8")
    assert live_hub.analizeaza_urgenta(c())[0][0]["nr"] == 1
