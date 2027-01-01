"""S263: `unelte/pachet_linia_noua_os.py` — pachetul liniei noi în forma OS (un dosar, fără subdosare), pe 3 surse
inventate și un model mic (2 × 64); fără date adevărate."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

pytest.importorskip("torch")

from unelte import amestec_linia_noua as al  # noqa: E402
from unelte import pachet_linia_noua_os as pl  # noqa: E402

CTX, K = 8, 4
PASI, ADUNARE, LOT = 20, 2, 10
# (nume, [simboluri pe bucată], treceri, profil): 16×45/12 = 60, 2×1500/12 = 250, 1×1080/12 = 90 → 400
SURSE = [("adrian", [45], 16, "apasat"), ("wikipedia", [900, 600], 2, "uniform"), ("web", [1080], 1, "uniform")]
TOTAL = 45 + 1500 + 1080
MIC = {"n_straturi": 2, "n_capete": 2, "n_emb": 64}
TOK = pl.RADACINA / pl.TOKENIZER
SHA_TOK = hashlib.sha256(TOK.read_bytes()).hexdigest()


def _sir(dosar, marimi, samanta):
    dosar.mkdir(parents=True)
    a = np.random.default_rng(samanta).integers(0, 16384, sum(marimi)).astype("<i2")
    bucati, poz = [], 0
    for i, n in enumerate(marimi):
        b = a[poz:poz + n].tobytes()
        (dosar / f"bucata_{i:05d}.bin").write_bytes(b)
        bucati.append({"fisier": f"bucata_{i:05d}.bin", "inceput": poz, "simboluri": n,
                       "sha256": hashlib.sha256(b).hexdigest()})
        poz += n
    (dosar / "index.json").write_text(json.dumps({
        "versiune": 1, "tip": "int16", "ordine_octeti": "little", "simboluri_total": poz, "partial": False,
        "sha256_tot": hashlib.sha256(a.tobytes()).hexdigest(), "tokenizer": {"sha256": SHA_TOK},
        "bucati": bucati}), encoding="utf-8")


@pytest.fixture
def s260b(tmp_path):
    for i, (n, marimi, _, _) in enumerate(SURSE):
        _sir(tmp_path / "sir" / n, marimi, i)
    r = {"pasi": PASI, "adunare": ADUNARE, "lot": LOT, "context": CTX, "k": K, "samanta": 2263,
         "surse": [{"nume": n, "sir": str(tmp_path / "sir" / n), "treceri": t, "profil": p} for n, _, t, p in SURSE]}
    reteta = tmp_path / "r.json"
    reteta.write_text(json.dumps(r), encoding="utf-8")
    al.planifica(reteta, tmp_path / "s260b")
    return tmp_path, reteta, tmp_path / "s260b"


def _fa(tmp_path, reteta, pachet, nume="os", samanta=20261231):
    return pl.fa(pachet, reteta, TOK, samanta, tmp_path / nume, marime=MIC, total=TOTAL, ferestre_sha=None)


def _verifica(pachet_os, reteta, s260b, samanta=20261231):
    return pl.verifica(pachet_os, reteta, TOK, marime=MIC, total=TOTAL, parametri=None, ferestre_sha=None,
                       samanta=samanta, pachet_s260b=s260b)


def test_forma_dosarului_si_verifica(s260b):
    tmp_path, reteta, pachet = s260b
    rez = _fa(tmp_path, reteta, pachet)
    d = tmp_path / "os"
    assert not [p for p in d.iterdir() if p.is_dir()]
    nume = sorted(p.name for p in d.iterdir())
    assert nume == sorted(["FORMAT.md", "SHA256SUMS", "ferestre.bin", "index.json", "reteta.json", "start_f32.kgr",
                           "bucata_00000.bin", "bucata_00001.bin", "bucata_00002.bin", "bucata_00003.bin"])
    assert rez["bucati"] == 4 and rez["legare"]["legat"] + rez["legare"]["copiat"] == 4
    index = json.loads((d / "index.json").read_text(encoding="utf-8"))
    assert [(b["inceput"], b["simboluri"]) for b in index["bucati"]] == [(0, 45), (45, 900), (945, 600), (1545, 1080)]
    assert index["simboluri_total"] == TOTAL and index["partial"] is False and index["tip"] == "int16"
    lipit = b"".join((d / b["fisier"]).read_bytes() for b in index["bucati"])
    assert hashlib.sha256(lipit).hexdigest() == index["sha256_tot"]
    sume = dict(reversed(r.split("  ")) for r in (d / "SHA256SUMS").read_text(encoding="utf-8").splitlines())
    assert sorted(sume) == [n for n in nume if n != "SHA256SUMS"]
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    assert r["sir"] == {"simboluri_total": TOTAL, "sha256_tot": index["sha256_tot"]}
    assert r["start"] == {"init_pe": "cpu", "samanta": 20261231, "de_la_zero": True}
    assert sorted(r["sha256"]) == sorted(n for n in nume if n not in ("SHA256SUMS", "reteta.json"))
    assert rez["parametri"] == pl.parametri_asteptati(2, 64, CTX, 16384)
    assert rez["kronos_setari"] == {"n_straturi": 2, "n_capete": 2, "n_emb": 64, "context": CTX, "dropout": 0.0}
    v = _verifica(d, reteta, pachet)
    assert v["ok"], v["probleme"]
    assert v["ferestre"]["peste_granita_sursei"] == 0 and v["ferestre"]["numar"] == PASI * ADUNARE * LOT
    assert 9.0 <= v["start"]["pierdere_2x_context"] <= 10.5
    assert v["start"]["nefinite"] == 0 and v["chei_diferite_de_S260b"] == []


def test_aceeasi_samanta_acelasi_start(s260b):
    tmp_path, reteta, pachet = s260b
    a = _fa(tmp_path, reteta, pachet, "a")
    b = _fa(tmp_path, reteta, pachet, "b")
    c = _fa(tmp_path, reteta, pachet, "c", samanta=7)
    assert (tmp_path / "a" / "start_f32.kgr").read_bytes() == (tmp_path / "b" / "start_f32.kgr").read_bytes()
    assert a["sha256"]["start_f32.kgr"] == b["sha256"]["start_f32.kgr"] != c["sha256"]["start_f32.kgr"]


def test_refuz_iesire_existenta(s260b):
    tmp_path, reteta, pachet = s260b
    (tmp_path / "os").mkdir()
    with pytest.raises(SystemExit, match="există deja"):
        _fa(tmp_path, reteta, pachet)


def test_refuz_suma_gresita_de_bucata(s260b):
    tmp_path, reteta, pachet = s260b
    f = tmp_path / "sir" / "wikipedia" / "bucata_00001.bin"
    b = bytearray(f.read_bytes())
    b[0] ^= 1
    f.write_bytes(bytes(b))
    with pytest.raises(SystemExit, match="altă sumă"):
        _fa(tmp_path, reteta, pachet)
    assert not (tmp_path / "os").exists()


def test_refuz_granita_diferita(s260b):
    tmp_path, reteta, pachet = s260b
    r = json.loads((pachet / "reteta.json").read_text(encoding="utf-8"))
    r["surse"][1]["inceput"] = 44
    (pachet / "reteta.json").write_text(json.dumps(r), encoding="utf-8")
    sume = (pachet / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    noua = hashlib.sha256((pachet / "reteta.json").read_bytes()).hexdigest()
    (pachet / "SHA256SUMS").write_text("".join((f"{noua}  reteta.json" if r.endswith("reteta.json") else r) + "\n"
                                               for r in sume), encoding="utf-8")
    with pytest.raises(SystemExit, match="graniță diferită"):
        _fa(tmp_path, reteta, pachet)


def test_refuz_pachet_s260b_schimbat(s260b):
    tmp_path, reteta, pachet = s260b
    (pachet / "FORMAT.md").write_text("altceva", encoding="utf-8")
    with pytest.raises(SystemExit, match="FORMAT.md"):
        _fa(tmp_path, reteta, pachet)


def test_verifica_prinde_bucata_stricata_si_subdosar(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    d = tmp_path / "os"
    f = d / "bucata_00002.bin"
    b = bytearray(f.read_bytes())
    f.unlink()  # legătura tare: rupem legătura, ca sursa să rămână neatinsă
    b[3] ^= 1
    f.write_bytes(bytes(b))
    (d / "x").mkdir()
    v = _verifica(d, reteta, pachet)
    assert not v["ok"]
    text = " ".join(v["probleme"])
    assert "subdosare" in text and "bucata_00002.bin" in text and "sha256_tot" in text


# --- S264: reteta.json în forma OS ------------------------------------------------------------------------------------

FORMA_MIC = {"straturi": 2, "capete": 2, "n_emb": 64, "context": CTX}
SCHIMBARI_MIC = {**pl.SCHIMBARI_OS, "lot": LOT, "adunare": ADUNARE, "k": K, "minute": 10.0, "minute_bucati": 4.0,
                 "incalzire_minute": 0.5, "racire_minute": 2.5}


def _reteta_b(tmp_path, rata=0.0006):
    a = pl._implicite_ld()
    a.update({"reteta": 1, "minute": 304.0, "minute_bucati": 121.6, "samanta": 1163, "iesire": "lucru/laborator/B",
              "straturi": 2, "capete": 2, "n_emb": 64, "context": CTX, "lot": 12, "adunare": 2, "rata": rata,
              "incalzire_minute": 15.2, "racire_minute": 76.0, "fara_r1": True, "martori": True,
              "amestec": "en=0.5,wiki=0.5"})
    cale = tmp_path / f"b_{rata}.json"
    cale.write_text(json.dumps({"ce_este": "B de probă", "argumente": a}), encoding="utf-8")
    return cale


def _os2(s260b, rata=0.0006, nume="os2"):
    tmp_path, reteta, pachet = s260b
    if not (tmp_path / "os").exists():
        _fa(tmp_path, reteta, pachet)
    return pl.reteta_os(tmp_path / "os", _reteta_b(tmp_path, rata), tmp_path / nume, sha_pachet=None, sha_b=None,
                        forma_b=FORMA_MIC, schimbari=SCHIMBARI_MIC)


def _rescrie(d, schimba):
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    schimba(r)
    (d / "reteta.json").write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")


def test_reteta_os_trece_verifica_os_si_verifica(s260b):
    tmp_path, reteta, pachet = s260b
    rez = _os2(s260b)
    d = tmp_path / "os2"
    s263 = tmp_path / "os"
    assert sorted(p.name for p in d.iterdir()) == sorted(p.name for p in s263.iterdir())
    assert rez["legare"]["legat"] + rez["legare"]["copiat"] == len(list(s263.iterdir())) - 2
    assert (s263 / "reteta.json").read_bytes() != (d / "reteta.json").read_bytes()
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    a = r["argumente"]
    assert list(a) == list(pl._implicite_ld())
    assert (a["lot"], a["adunare"], a["k"], a["samanta"], a["amestec"]) == (LOT, ADUNARE, K, 20261231, None)
    assert a["iesire"] == "lucru/linia_noua_16x768" and a["rata"] == 0.0006
    assert r["comanda_windows"].startswith("python -X utf8 unelte/laborator_date.py --reteta 1 --minute 10.0 ")
    assert "--amestec" not in r["comanda_windows"] and "--harta" not in r["comanda_windows"]
    assert r["faze"]["buget_secunde"] == 600.0 and r["faze"]["bucati_secunde"] == 240.0
    assert r["faze"]["lungime_fereastra_bucati"] == CTX + K and r["faze"]["lungime_fereastra_simboluri"] == CTX + 1
    assert r["ferestre"]["ferestre"] == PASI * ADUNARE * LOT == sum(r["ferestre"]["pe_grupe"].values())
    assert r["nota_os"] == pl.NOTA_OS and r["ce_este"] == pl.CE_ESTE_OS
    assert r["sir"] == json.loads((s263 / "reteta.json").read_text(encoding="utf-8"))["sir"]
    chei = {s["cheie"] for s in rez["schimbari_fata_de_B"]}
    assert {"samanta", "lot", "minute", "amestec", "iesire"} <= chei and "rata" not in chei
    v = pl.verifica_os(d)
    assert v["ok"], v["probleme"]
    vechi = _verifica(d, reteta, pachet)
    assert vechi["ok"], vechi["probleme"]
    assert pl.verifica_os(s263)["ok"] is False  # forma S263 nu are argumentele


def test_verifica_vechi_tot_prinde_alte_chei_schimbate(s260b):
    tmp_path, reteta, pachet = s260b
    _os2(s260b)
    d = tmp_path / "os2"
    _rescrie(d, lambda r: r.update({"umplere": {"sursa": "web", "diferenta": 1}}))
    v = _verifica(d, reteta, pachet)
    assert not v["ok"] and "umplere" in " ".join(v["probleme"])


def test_reteta_os_refuza_rata_b_diferita(s260b):
    tmp_path, _, _ = s260b
    with pytest.raises(SystemExit, match="rata"):
        _os2(s260b, rata=0.0005)
    assert not (tmp_path / "os2").exists()


def test_reteta_os_refuza_iesire_existenta(s260b):
    tmp_path, _, _ = s260b
    (tmp_path / "os2").mkdir()
    with pytest.raises(SystemExit, match="există deja"):
        _os2(s260b)


# --- S267: startul învățat (--start-kgr), --pierdere-start, rețeta 0 ----------------------------------------------------

def _fa_din(tmp_path, reteta, pachet, start, nume="n2", pierdere=(9.0, 10.5)):
    return pl.fa(pachet, reteta, TOK, 20270101, tmp_path / nume, marime=MIC, total=TOTAL, ferestre_sha=None,
                 start_kgr=start, pierdere_start=pierdere, parametri=None)


def test_start_kgr_copiat_la_octet_si_verifica(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    start = tmp_path / "os" / "start_f32.kgr"
    rez = _fa_din(tmp_path, reteta, pachet, start)
    d = tmp_path / "n2"
    assert (d / "start_f32.kgr").read_bytes() == start.read_bytes()
    sha = hashlib.sha256(start.read_bytes()).hexdigest()
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    assert r["start"] == {"init_pe": "fisier", "de_la_zero": False, "din": "start_f32.kgr", "sha256": sha}
    assert rez["sha256"]["start_f32.kgr"] == sha and rez["start_kgr"]["nefinite"] == 0
    assert 9.0 <= rez["start_kgr"]["pierdere_2x_context"] <= 10.5
    v = pl.verifica(d, reteta, TOK, marime=MIC, total=TOTAL, parametri=None, ferestre_sha=None, samanta=20270101,
                    pachet_s260b=pachet, pierdere_start=(9.0, 10.5))
    assert v["ok"], v["probleme"]
    # același pachet, alt interval: verifica prinde pierderea
    v2 = pl.verifica(d, reteta, TOK, marime=MIC, total=TOTAL, parametri=None, ferestre_sha=None, samanta=20270101,
                     pachet_s260b=pachet, pierdere_start=(1.5, 3.5))
    assert not v2["ok"] and "pierderea startului" in " ".join(v2["probleme"])
    # blocul start nu mai bate cu fișierul
    _rescrie(d, lambda r: r["start"].update({"sha256": "0" * 64}))
    v3 = pl.verifica(d, reteta, TOK, marime=MIC, total=TOTAL, parametri=None, ferestre_sha=None, samanta=20270101,
                     pachet_s260b=pachet, pierdere_start=(9.0, 10.5))
    assert not v3["ok"] and "blocul `start`" in " ".join(v3["probleme"])


def test_start_kgr_refuza_pierdere_in_afara(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    with pytest.raises(SystemExit, match="pierderea pe 1 lot"):
        _fa_din(tmp_path, reteta, pachet, tmp_path / "os" / "start_f32.kgr", pierdere=(1.5, 3.5))
    assert not (tmp_path / "n2").exists()


def test_start_kgr_refuza_forma_gresita(s260b):
    tmp_path, reteta, pachet = s260b
    pl.fa(pachet, reteta, TOK, 1, tmp_path / "o3", marime={"n_straturi": 3, "n_capete": 2, "n_emb": 64}, total=TOTAL,
          ferestre_sha=None)
    with pytest.raises(SystemExit, match="forma"):
        _fa_din(tmp_path, reteta, pachet, tmp_path / "o3" / "start_f32.kgr")
    assert not (tmp_path / "n2").exists()


def test_start_kgr_refuza_nefinite(s260b):
    from unelte import kgr1_in_model_pt as kmp

    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    salvat = kmp.kgr1_in_salvat(tmp_path / "os" / "start_f32.kgr")
    t = next(iter(salvat["stare"].values()))
    t.view(-1)[0] = float("nan")
    kmp.salvat_in_kgr1(salvat, tmp_path / "nan.kgr", sursa="test nan")
    with pytest.raises(SystemExit, match="nefinite"):
        _fa_din(tmp_path, reteta, pachet, tmp_path / "nan.kgr")
    assert not (tmp_path / "n2").exists()


SCHIMBARI_R0 = {**SCHIMBARI_MIC, "reteta": 0, "minute_bucati": 0.0, "samanta": 20270101, "rata": 0.0003,
                "iesire": "lucru/linia_noua_16x768_n2"}


# S268: testul S267 „rețeta 0 trece verifica --os” codifica o greșeală (OS-ul de pe cc24ac5 refuză rețeta 0 la
# noapte). Acum rețeta 0 e refuzată de `reteta-os` din prima și de `verifica --os`.

SCHIMBARI_A_SCURT = {**SCHIMBARI_R0, "reteta": 1, "minute_bucati": 1.0}


def _a_scurt(s260b, nume="n2a"):
    tmp_path, reteta, pachet = s260b
    if not (tmp_path / "os").exists():
        _fa(tmp_path, reteta, pachet)
    rez = pl.reteta_os(tmp_path / "os", _reteta_b(tmp_path), tmp_path / nume, sha_pachet=None, sha_b=None,
                       forma_b=FORMA_MIC, schimbari=SCHIMBARI_A_SCURT)
    return rez, tmp_path / nume


def test_reteta_os_refuza_reteta_0(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    for schimbari in (SCHIMBARI_R0, {**SCHIMBARI_R0, "minute_bucati": 4.0}):
        with pytest.raises(SystemExit, match="cere rețeta 1"):
            pl.reteta_os(tmp_path / "os", _reteta_b(tmp_path), tmp_path / "r0", sha_pachet=None, sha_b=None,
                         forma_b=FORMA_MIC, schimbari=schimbari)
        assert not (tmp_path / "r0").exists()


def test_reteta_os_refuza_reteta_1_fara_bucati(s260b):
    tmp_path, reteta, pachet = s260b
    _fa(tmp_path, reteta, pachet)
    with pytest.raises(SystemExit, match="minute_bucati > 0"):
        pl.reteta_os(tmp_path / "os", _reteta_b(tmp_path), tmp_path / "r1", sha_pachet=None, sha_b=None,
                     forma_b=FORMA_MIC, schimbari={**SCHIMBARI_A_SCURT, "minute_bucati": 0.0})
    assert not (tmp_path / "r1").exists()


def test_forma_a_scurt_trece_verifica_os(s260b):
    rez, d = _a_scurt(s260b)
    r = json.loads((d / "reteta.json").read_text(encoding="utf-8"))
    assert r["argumente"]["reteta"] == 1 and r["argumente"]["minute_bucati"] == 1.0 and r["argumente"]["k"] == K
    assert r["faze"]["bucati_secunde"] == 60.0 and r["faze"]["buget_secunde"] == 600.0
    assert r["faze"]["k_bucata"] == K and r["faze"]["lungime_fereastra_bucati"] == CTX + K
    assert r["setari_model"]["k_bucata"] == K and r["setari_model"]["minute_bucati"] == 1.0
    assert " --minute-bucati 1.0 " in r["comanda_windows"]
    assert r["comanda_windows"].startswith("python -X utf8 unelte/laborator_date.py --reteta 1 ")
    v = pl.verifica_os(d)
    assert v["ok"], v["probleme"]


def _ca_reteta_0(r):
    """Ce scria S267: rețeta 0, minute_bucati 0, setari_model / faze refăcute cu k_bucata 1 (forma refuzată de OS)."""
    r["argumente"].update({"reteta": 0, "minute_bucati": 0.0})
    r["comanda_windows"] = r["comanda_windows"].replace("--reteta 1", "--reteta 0").replace(" --minute-bucati 1.0", "")
    r["setari_model"].update({"k_bucata": 1, "minute_bucati": 0.0})
    r["faze"].update({"bucati_secunde": 0.0, "k_bucata": 1, "lungime_fereastra_bucati": CTX + 1})


@pytest.mark.parametrize("schimba, mesaj", [
    (_ca_reteta_0, "cere rețeta 1"),  # (a)
    (lambda r: r["argumente"].update({"minute_bucati": 0.0}), "minute_bucati > 0"),  # (b)
    (lambda r: r["argumente"].update({"k": 3}), "nu împarte contextul"),  # (b)
    (lambda r: r["faze"].update({"k_bucata": 2}), "faze.k_bucata"),  # (c)
    (lambda r: r["faze"].update({"bucati_secunde": 61.0}), "faze.bucati_secunde"),  # (d)
    (lambda r: r["faze"].update({"buget_secunde": 601.0}), "minute × 60"),  # (e)
    (lambda r: r["faze"].update({"lungime_fereastra_bucati": CTX + 1}), "context + K"),  # (f)
    (lambda r: r["argumente"].update({"k": 2}), "ferestre.bin: K = 4 în antet"),  # (g)
    (lambda r: r.update({"comanda_windows": r["comanda_windows"].replace(" --minute-bucati 1.0", "")}),
     "fără --minute-bucati"),  # (h)
    (lambda r: r["setari_model"].update({"minute_bucati": 2.0}), "setari_model.minute_bucati"),  # (i)
    (lambda r: r["setari_model"].update({"k_bucata": 1}), "setari_model.k_bucata"),  # (i)
], ids=["a_reteta_0", "b_fara_bucati", "b_k_3", "c_k_bucata", "d_bucati_secunde", "e_buget", "f_lungime",
        "g_k_antet", "h_comanda", "i_minute_bucati", "i_k_bucata"])
def test_verifica_os_reguli_noapte(s260b, schimba, mesaj):
    _, d = _a_scurt(s260b)
    _rescrie(d, schimba)
    v = pl.verifica_os(d)
    assert not v["ok"]
    assert mesaj in " ".join(v["probleme"]), v["probleme"]


@pytest.mark.parametrize("schimba, mesaj", [
    (lambda r: r.pop("argumente"), "lipsește `argumente`"),
    (lambda r: r.update({"comanda_windows": r["comanda_windows"].replace("--minute 10.0", "--minute 11.0")}),
     "comanda_windows ≠"),
    (lambda r: r["faze"].update({"buget_secunde": 601.0}), "faze.buget_secunde"),
    (lambda r: r["ferestre"]["pe_grupe"].update({"web": r["ferestre"]["pe_grupe"]["web"] + 1}), "pe_grupe"),
    (lambda r: r["setari_model"].update({"lot": 3}), "setari_model"),
], ids=["fara_argumente", "comanda_diferita", "buget_gresit", "pe_grupe_gresit", "setari_gresite"])
def test_verifica_os_refuza(s260b, schimba, mesaj):
    tmp_path, _, _ = s260b
    _os2(s260b)
    d = tmp_path / "os2"
    _rescrie(d, schimba)
    v = pl.verifica_os(d)
    assert not v["ok"]
    assert mesaj in " ".join(v["probleme"]), v["probleme"]
