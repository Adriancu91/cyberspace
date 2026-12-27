"""S251: `unelte/amestec_linia_noua.py` — ferestrele după treceri și profil (`uniform` / `apasat`), pe surse mici
făcute în test (fără date adevărate, fără model)."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pytest

pytest.importorskip("torch")

from unelte import amestec_linia_noua as al  # noqa: E402
from unelte import pachet_os as po  # noqa: E402

CTX, K = 8, 4
LUNG = CTX + K
PASI, ADUNARE, LOT = 20, 2, 10  # 400 de ferestre, 20 pe pas; primii / ultimii 10 % = 2 pași = 40 de locuri
# (nume, simboluri, treceri, profil): 16×45/12 = 60, 2×1500/12 = 250, 1×1080/12 = 90 → 400
SURSE = [("adrian", 45, 16, "apasat"), ("wikipedia", 1500, 2, "uniform"), ("web", 1080, 1, "uniform")]


def _sir(dosar, n, samanta):
    dosar.mkdir(parents=True)
    a = np.random.default_rng(samanta).integers(0, 30000, n).astype("<i2")
    b = a.tobytes()
    (dosar / "bucata_00000.bin").write_bytes(b)
    (dosar / "index.json").write_text(json.dumps({
        "versiune": 1, "tip": "int16", "ordine_octeti": "little", "marime_bucata": n, "simboluri_total": n,
        "simboluri_sursa": n, "partial": False, "sha256_tot": hashlib.sha256(b).hexdigest(), "tokenizer": None,
        "bucati": [{"fisier": "bucata_00000.bin", "inceput": 0, "simboluri": n,
                    "sha256": hashlib.sha256(b).hexdigest()}]}), encoding="utf-8")


def _reteta(tmp_path, surse=SURSE, samanta=2251, pasi=PASI, nume="r.json"):
    for i, (n, sim, _, _) in enumerate(surse):
        if not (tmp_path / n / "index.json").exists():
            _sir(tmp_path / n, sim, i)
    r = {"pasi": pasi, "adunare": ADUNARE, "lot": LOT, "context": CTX, "k": K, "samanta": samanta,
         "surse": [{"nume": n, "sir": str(tmp_path / n), "treceri": t, "profil": p} for n, _, t, p in surse]}
    cale = tmp_path / nume
    cale.write_text(json.dumps(r), encoding="utf-8")
    return cale


def _pachet(tmp_path, nume="p", **kw):
    r = _reteta(tmp_path, **kw)
    rez = al.planifica(r, tmp_path / nume)
    return r, tmp_path / nume, rez


def test_tintele_pe_sursa_exacte(tmp_path):
    r, p, rez = _pachet(tmp_path)
    assert rez["pe_grupe"] == {"adrian": 60, "wikipedia": 250, "web": 90}
    f = po.citeste_ferestre(p / "ferestre.bin")
    assert (f["pasi"], f["adunare"], f["lot"], f["context"], f["k"]) == (PASI, ADUNARE, LOT, CTX, K)
    assert f["grupe"] == ["adrian", "wikipedia", "web"]
    assert len(f["inceputuri"]) == PASI * ADUNARE * LOT
    reteta = json.loads((p / "reteta.json").read_text(encoding="utf-8"))
    assert [s["ferestre"] for s in reteta["surse"]] == [60, 250, 90]
    assert [(s["inceput"], s["sfarsit"]) for s in reteta["surse"]] == [(0, 45), (45, 1545), (1545, 2625)]
    assert set(reteta["reguli"]) >= set("abcdef")
    assert sorted(x.split("  ")[1] for x in (p / "SHA256SUMS").read_text(encoding="utf-8").splitlines()) == \
        ["FORMAT.md", "ferestre.bin", "reteta.json"]


def test_nicio_fereastra_peste_granita(tmp_path):
    _, p, _ = _pachet(tmp_path)
    f = po.citeste_ferestre(p / "ferestre.bin")
    granite = [(0, 45), (45, 1545), (1545, 2625)]
    for poz, g in zip(f["inceputuri"], f["grupa"]):
        lo, hi = granite[g]
        assert lo <= poz and poz + LUNG <= hi


def test_refuz_la_suma_gresita(tmp_path):
    surse = [SURSE[0], SURSE[1], ("web", 1080, 1.1, "uniform")]  # 99 în loc de 90 → 9 în plus
    r = _reteta(tmp_path, surse=surse)
    with pytest.raises(SystemExit, match="sunt 9 în plus"):
        al.planifica(r, tmp_path / "p")
    assert not (tmp_path / "p").exists()
    surse = [SURSE[0], SURSE[1], ("web", 1080, 0.9, "uniform")]  # 81 → lipsesc 9
    r = _reteta(tmp_path, surse=surse, nume="r2.json")
    with pytest.raises(SystemExit, match="lipsesc 9"):
        al.planifica(r, tmp_path / "p")


def test_umple_pune_diferenta_doar_pe_sursa_numita(tmp_path):
    surse = [SURSE[0], SURSE[1], ("web", 1080, 1.1, "uniform")]
    r = _reteta(tmp_path, surse=surse)
    rez = al.planifica(r, tmp_path / "p", umple="wikipedia")
    assert rez["pe_grupe"] == {"adrian": 60, "wikipedia": 241, "web": 99}
    assert rez["umplere"] == {"sursa": "wikipedia", "diferenta": -9}
    reteta = json.loads((tmp_path / "p" / "reteta.json").read_text(encoding="utf-8"))
    assert reteta["umplere"] == {"sursa": "wikipedia", "diferenta": -9}
    assert [s["ferestre_cerute"] for s in reteta["surse"]] == [60, 250, 99]
    assert al.verifica(tmp_path / "p", r)["ok"]
    with pytest.raises(SystemExit, match="nu e o sursă"):
        al.planifica(r, tmp_path / "q", umple="nu_exista")


def test_profilul_apasat_25_25_50(tmp_path):
    r, p, rez = _pachet(tmp_path)
    assert rez["parti_apasat"]["adrian"] == {"primii_10": 15, "pe_drum": 15, "ultimii_10": 30}
    for n in range(1, 200):
        a, b, c = al.parti_apasat(n)
        assert a + b + c == n and b >= 0
        assert abs(a - 0.25 * n) <= 1 and abs(c - 0.5 * n) <= 1 and abs(b - 0.25 * n) <= 1
    f = po.citeste_ferestre(p / "ferestre.bin")
    pas = np.arange(len(f["grupa"])) // (ADUNARE * LOT)
    al_ei = f["grupa"] == 0
    prim, ultim = int((al_ei & (pas < 2)).sum()), int((al_ei & (pas >= PASI - 2)).sum())
    assert prim >= 15 and ultim >= 30  # fixatele + ce a căzut din „pe drum”
    assert prim + ultim <= 15 + 30 + 15
    v = al.verifica(p, r)
    assert v["ok"], v["probleme"]
    assert v["pe_sursa"]["adrian"]["ferestre_pe_faza"] == {"primii_10": prim, "mijloc": 60 - prim - ultim,
                                                           "ultimii_10": ultim}
    # sursele uniforme nu sunt înghesuite: au ferestre în toate cele trei faze
    for g in (1, 2):
        assert len({0 if x < 2 else (2 if x >= PASI - 2 else 1) for x in pas[f["grupa"] == g]}) == 3


def test_apasat_care_nu_incape_e_refuzat(tmp_path):
    # 16 × 90 / 12 = 120 ferestre: 60 în ultimii 10 % (sunt 40 de locuri) → refuz; 120 + 2 × 1680 / 12 = 400
    surse = [("adrian", 90, 16, "apasat"), ("wikipedia", 1680, 2, "uniform")]
    r = _reteta(tmp_path, surse=surse)
    with pytest.raises(SystemExit, match="nu încape"):
        al.planifica(r, tmp_path / "p")


def test_aceeasi_samanta_aceeasi_suma_alta_samanta_alta(tmp_path):
    r1 = _reteta(tmp_path, samanta=7, nume="a.json")
    r2 = _reteta(tmp_path, samanta=7, nume="b.json")
    r3 = _reteta(tmp_path, samanta=8, nume="c.json")
    al.planifica(r1, tmp_path / "p1")
    al.planifica(r2, tmp_path / "p2")
    al.planifica(r3, tmp_path / "p3")
    b1, b2, b3 = ((tmp_path / d / "ferestre.bin").read_bytes() for d in ("p1", "p2", "p3"))
    assert hashlib.sha256(b1).hexdigest() == hashlib.sha256(b2).hexdigest()
    assert hashlib.sha256(b1).hexdigest() != hashlib.sha256(b3).hexdigest()


def test_nu_scrie_peste_un_dosar(tmp_path):
    r, p, _ = _pachet(tmp_path)
    with pytest.raises(SystemExit, match="există deja"):
        al.planifica(r, p)


def test_verifica_pica_pe_ferestre_stricate(tmp_path):
    r, p, _ = _pachet(tmp_path)
    assert al.main(["verifica", "--pachet", str(p), "--reteta", str(r)]) == 0
    f = po.citeste_ferestre(p / "ferestre.bin")
    j = int(np.flatnonzero(f["grupa"] == 0)[0])
    poz = f["inceputuri"].copy()
    poz[j] = 40  # adrian = [0, 45): 40 + 12 > 45 → peste graniță
    po.scrie_ferestre(p / "ferestre.bin", poz, f["grupa"], PASI, ADUNARE, LOT, CTX, K, f["grupe"])
    v = al.verifica(p, r)
    assert not v["ok"]
    assert v["sume"]["ferestre.bin"] is False
    assert v["peste_o_granita"] == 1
    assert al.main(["verifica", "--pachet", str(p), "--reteta", str(r)]) == 1


def test_verifica_pica_pe_ordine_schimbata_cu_sume_refacute(tmp_path):
    # cineva schimbă două ferestre între ele și reface SHA256SUMS: sumele trec, dar planul refăcut nu se potrivește
    r, p, _ = _pachet(tmp_path)
    f = po.citeste_ferestre(p / "ferestre.bin")
    poz, gr = f["inceputuri"].copy(), f["grupa"].copy()
    i, j = int(np.flatnonzero(gr == 1)[0]), int(np.flatnonzero(gr == 1)[1])
    poz[i], poz[j] = poz[j], poz[i]
    po.scrie_ferestre(p / "ferestre.bin", poz, gr, PASI, ADUNARE, LOT, CTX, K, f["grupe"])
    toate = sorted(x.name for x in p.iterdir() if x.is_file() and x.name != "SHA256SUMS")
    (p / "SHA256SUMS").write_text("".join(f"{al._sha(p / x)}  {x}\n" for x in toate), encoding="utf-8")
    v = al.verifica(p, r)
    assert not v["ok"] and v["identic_cu_planul"] is False


def test_planifica_din_linia_de_comanda(tmp_path, capsys):
    r = _reteta(tmp_path)
    assert al.main(["planifica", "--reteta", str(r), "--iesire", str(tmp_path / "p")]) == 0
    rez = json.loads(capsys.readouterr().out)
    assert rez["ferestre"] == 400
