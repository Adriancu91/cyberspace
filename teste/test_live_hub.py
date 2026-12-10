"""S162: unelte/live_hub.py — fără rețea, cu un trimițător fals."""
import datetime as dt
import importlib.util
from pathlib import Path

_cale = Path(__file__).resolve().parents[1] / "unelte" / "live_hub.py"
_spec = importlib.util.spec_from_file_location("live_hub", _cale)
live_hub = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(live_hub)

RANDURI = (
    "Pornesc...\n"
    "[  1.00 min] bucati    pași    531  eroare 6.6218  3321.0 MB 56.0 °C\n"
    "ceva zgomot\n"
    "[ 12.40 min] bucati    pași   6600  eroare 4.1234  3330.0 MB 61.0 °C\n"
)


def test_citeste_ultimul_rand(tmp_path):
    f = tmp_path / "r.log"
    f.write_text(RANDURI, encoding="utf-8")
    d = live_hub.citeste_progres(f)
    assert d == {"minut": 12.4, "faza": "bucati", "pas": 6600, "pierdere": 4.1234,
                 "memorie_mb": 3330, "temperatura_c": 61}


def test_rand_l3_cu_ctx(tmp_path):
    """S177: rândurile rulărilor cu L3 au `ctx <n>` între fază și „pași”."""
    f = tmp_path / "r.log"
    f.write_text("[  1.00 min] bucati    ctx  128 pași    496  eroare 7.3637\n", encoding="utf-8")
    d = live_hub.citeste_progres(f)
    assert d == {"minut": 1.0, "faza": "bucati", "pas": 496, "pierdere": 7.3637, "ctx": 128}
    s = live_hub.construieste("S175", "S175_L3_t38_s1165", 38, d, acum=dt.datetime(2026, 12, 10, 10, 0))
    assert s["minut"] == 1.0 and s["pas"] == 496 and s["ctx"] == 128 and s["sfarsit_estimat"] == "10:37"


def test_rand_fara_ctx_neschimbat(tmp_path):
    """S177: rândul fără `ctx` dă exact ce dădea înainte; în starea trimisă ctx e null."""
    f = tmp_path / "r.log"
    f.write_text("[  1.00 min] bucati    pași    516  eroare 7.4031\n", encoding="utf-8")
    d = live_hub.citeste_progres(f)
    assert d == {"minut": 1.0, "faza": "bucati", "pas": 516, "pierdere": 7.4031}
    s = live_hub.construieste("S175", "S175_A_t38_s1165", 38, d, acum=dt.datetime(2026, 12, 10, 10, 0))
    assert s["pas"] == 516 and s["ctx"] is None


def test_fara_rand_sau_fara_fisier(tmp_path):
    f = tmp_path / "r.log"
    f.write_text("Pornesc...\n", encoding="utf-8")
    assert live_hub.citeste_progres(f) is None
    assert live_hub.citeste_progres(tmp_path / "lipsa.log") is None


def test_json_antrenare_si_liber():
    acum = dt.datetime(2026, 12, 5, 19, 12, 0)
    prog = {"minut": 12.4, "faza": "bucati", "pas": 6600, "pierdere": 4.1, "memorie_mb": 3330,
            "temperatura_c": 61}
    d = live_hub.construieste("S160", "S160_A_t40", 40, prog, {"memorie_mb": 3400}, acum=acum)
    assert d["stare"] == "ANTRENARE" and d["pas"] == 6600 and d["memorie_mb"] == 3400
    assert d["sfarsit_estimat"] == "19:39"  # 27,6 min rămase
    assert d["actualizat"] == "2026-12-05 19:12:00"
    l = live_hub.construieste("S160", "S160_A_t40", 40, None, acum=acum, stare="LIBER")
    assert l == {"sarcina": "S160", "rulare": "S160_A_t40", "stare": "LIBER",
                 "actualizat": "2026-12-05 19:12:00"}


def test_bucla_trimite_apoi_liber(tmp_path):
    f = tmp_path / "r.log"
    f.write_text(RANDURI, encoding="utf-8")
    trimise, ture = [], iter([False, False, True])
    rez = live_hub.bucla(f, trimise.append, "S160", "x", 40, gata=lambda: next(ture),
                         dormi=lambda s: None, cu_placa=False, jurnal=lambda s: None)
    assert [d["stare"] for d in trimise] == ["ANTRENARE", "ANTRENARE", "LIBER"]
    assert rez == {"trimise": 3, "sarite": 0}


def test_reteaua_cazuta_sare_minutul(tmp_path):
    f = tmp_path / "r.log"
    f.write_text(RANDURI, encoding="utf-8")

    def cade(d):
        raise OSError("rețea căzută")

    ture = iter([False, False, False, True])
    rez = live_hub.bucla(f, cade, "S160", "x", 40, gata=lambda: next(ture),
                         dormi=lambda s: None, cu_placa=False, jurnal=lambda s: None)
    assert rez == {"trimise": 0, "sarite": 4}


def test_trimitatorul_cu_adresa_gresita_arunca_si_bucla_il_prinde(tmp_path):
    # adresă care nu răspunde: trimițătorul aruncă, bucla doar numără „sărit”
    t = live_hub.TrimitatorGitHub("x", api="http://127.0.0.1:9", timeout=2)
    ture = iter([False, True])
    rez = live_hub.bucla(tmp_path / "lipsa.log", t, "S160", "x", None, gata=lambda: next(ture),
                         dormi=lambda s: None, cu_placa=False, jurnal=lambda s: None)
    assert rez == {"trimise": 0, "sarite": 2}
