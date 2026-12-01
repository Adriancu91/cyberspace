"""S144 B: `unelte/examene_q8.py` — încarcă un model Q8 salvat, îl examinează, refuză să scrie peste examene.json și nu
atinge model.pt (model mic, procesor)."""

from __future__ import annotations

import json

import pytest

torch = pytest.importorskip("torch")


def _model_mic(tmp_path, monkeypatch, treapta=3):
    from teste.bucati_mici import scrie_bucati
    from unelte import laborator_q8 as lq
    from unelte import laborator_trepte as lt

    s = scrie_bucati(tmp_path / "date")
    monkeypatch.setattr(lt, "BUCATI", s["director"])
    monkeypatch.setattr(lt, "VALIDARE", s["cale_validare"])
    monkeypatch.setattr(lt, "TOKENIZER", s["cale_tokenizer"])
    dosar = tmp_path / f"S144_Q{treapta}"
    cod = lq.main(["--treapta", str(treapta), "--pasi", "6", "--incalzire-pasi", "1", "--racire-de-la", "4",
                   "--dispozitiv", "cpu", "--straturi", "2", "--capete", "2", "--n-emb", "64", "--context", "32",
                   "--lot", "4", "--adunare", "1", "--secunde-intre-randuri", "0", "--taiere-la-fiecare", "0",
                   "--fara-examene", "--iesire", str(dosar)])
    assert cod == 0
    return dosar


def test_examene_pe_modelul_salvat(tmp_path, monkeypatch):
    from module.model_q8 import ModelQ8
    from unelte import examene_q8 as eq
    from unelte import laborator_trepte as lt

    dosar = _model_mic(tmp_path, monkeypatch)
    sha = eq.sha256(dosar / "model.pt")
    vazute = []

    def examene_mici(model, date, cu_r1):  # aceeași semnătură ca lt.examene; examenele mari cer datele adevărate
        vazute.append(model)
        text = date.text_validare()[:2000]
        return {"romana": {"romana_bpb": model.biti_pentru(text) / len(text.encode("utf-8")), "cu_r1": cu_r1},
                "examen_bpb": {"val_bpb": 1.0}, "secunde": 0.0}

    monkeypatch.setattr(lt, "examene", examene_mici)
    assert eq.main(["--treapta", "3", "--dosar", str(dosar), "--dispozitiv", "cpu"]) == 0
    r = json.loads((dosar / "examene.json").read_text(encoding="utf-8"))
    assert r["treapta_q8"] == 3 and r["metoda_produs"] == "auto" == r["metoda_produs_la_antrenare"]
    assert r["dispozitiv"] == "cpu" and r["cu_r1"] is True
    assert r["model_sha256"] == sha == eq.sha256(dosar / "model.pt") and r["model_neschimbat"]
    assert 0 < r["examene"]["romana"]["romana_bpb"] < 50
    (m,) = vazute
    assert isinstance(m, ModelQ8) and m.treapta == 3
    assert all(b.treapta == 3 and b.metoda == "auto" for b in m.retea.straturi)
    # aceleași greutăți ca în fișier
    salvat = torch.load(dosar / "model.pt", map_location="cpu", weights_only=True)["stare"]
    assert all(torch.equal(v, salvat[k]) for k, v in m.retea.state_dict().items())

    with pytest.raises(SystemExit):  # nu scrie peste examene.json
        eq.main(["--treapta", "3", "--dosar", str(dosar), "--dispozitiv", "cpu"])
    assert json.loads((dosar / "examene.json").read_text(encoding="utf-8")) == r


def test_alta_metoda_aceleasi_greutati_si_treapta_gresita_refuzata(tmp_path, monkeypatch):
    from unelte import examene_q8 as eq
    from unelte import laborator_trepte as lt

    dosar = _model_mic(tmp_path, monkeypatch)
    vazute = []
    monkeypatch.setattr(lt, "examene", lambda model, date, cu_r1: vazute.append(model) or {"romana": {}})
    with pytest.raises(SystemExit):  # modelul e Q3, nu Q1
        eq.main(["--treapta", "1", "--dosar", str(dosar), "--dispozitiv", "cpu"])
    assert not (dosar / "examene.json").exists() and not vazute
    assert eq.main(["--treapta", "3", "--dosar", str(dosar), "--dispozitiv", "cpu", "--metoda-produs", "f32"]) == 0
    r = json.loads((dosar / "examene.json").read_text(encoding="utf-8"))
    assert r["metoda_produs"] == "f32" and r["metoda_produs_la_antrenare"] == "auto"
    (m,) = vazute
    assert all(b.metoda == "f32" for b in m.retea.straturi)
    salvat = torch.load(dosar / "model.pt", map_location="cpu", weights_only=True)["stare"]
    assert all(torch.equal(v, salvat[k]) for k, v in m.retea.state_dict().items())


def test_lipsa_modelului(tmp_path):
    from unelte import examene_q8 as eq

    with pytest.raises(SystemExit):
        eq.main(["--treapta", "3", "--dosar", str(tmp_path / "nu_exista"), "--dispozitiv", "cpu"])
