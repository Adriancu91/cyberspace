"""Biții pe item (unelte/biti_pe_item.py, S254): doar itemi mici făcuți aici și un model mic făcut aici."""

from __future__ import annotations

import importlib.util
import json
import math
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from module.date_mostra import DateMostra  # noqa: E402
from module.model_gpt import ModelGPT  # noqa: E402
from module.tokenizer_bpe import TokenizerBPE, antreneaza_bpe  # noqa: E402
from unelte import biti_pe_item as unealta  # noqa: E402
from unelte import examen_ec1 as ec1  # noqa: E402

RADACINA = Path(__file__).resolve().parents[1]
CONTEXT = 64

FAPT = {"id": "f1", "fel": "cm_oracol", "prompt": "Întrebare: Care e capitala României?\nRăspuns:",
        "raspuns": " Capitala României este București."}
SALUT = {"id": "s1", "fel": "cm_cafenea", "prompt": "Întrebare: Mulțumesc!\nRăspuns:", "raspuns": " Cu plăcere!"}
LUNG = {"id": "l1", "fel": "cm_xquad", "prompt": "Text: Ana are mere.\nÎntrebare: Ce are Ana?\nRăspuns:",
        "raspuns": " Ana are mere și pere, iar Ion are prune." * 12}


@pytest.fixture(scope="module")
def model_mic(tmp_path_factory):
    dosar = tmp_path_factory.mktemp("biti_pe_item")
    cale = dosar / "tok.json"
    antreneaza_bpe(DateMostra(propozitii=600).text_antrenare() + " Salut! Cu plăcere! Mulțumesc! București.",
                   320).salveaza(cale)
    m = ModelGPT(n_straturi=2, n_capete=4, n_emb=64, context=CONTEXT, tokenizer="bpe", cale_tokenizer=str(cale),
                 dispozitiv="cpu", samanta=7)
    m.tok = TokenizerBPE.incarca(cale)
    m._construieste()
    g = torch.Generator().manual_seed(3)
    with torch.no_grad():
        for p in m.retea.parameters():
            p.add_(0.05 * torch.randn(p.shape, generator=g))
    m.retea.eval()
    return m


def scrie_itemi(cale: Path, itemi: list[dict]) -> Path:
    cale.write_bytes("".join(json.dumps(it, ensure_ascii=False) + "\n" for it in itemi).encode("utf-8"))
    return cale


def test_a_incape_la_fel_ca_ec1(model_mic):
    for it in (FAPT, SALUT):
        assert it["raspuns"] == " " + it["raspuns"].strip()
        b, o, glisanta = unealta.biti_item(model_mic, it)
        b_ec1, o_ec1 = ec1.biti_raspuns(model_mic, it)
        assert not glisanta
        assert math.isclose(b, b_ec1, abs_tol=1e-6)
        assert o == o_ec1 == len(it["raspuns"].encode())


def test_b_raspunsul_fara_spatiu_se_noteaza_fara_spatiu(model_mic):
    cu = unealta.biti_item(model_mic, SALUT)
    fara_it = {**SALUT, "raspuns": SALUT["raspuns"].lstrip()}
    fara = unealta.biti_item(model_mic, fara_it)
    assert fara[1] == cu[1] - 1  # un octet mai puțin: spațiul nu e adăugat
    assert abs(fara[0] - cu[0]) > 1e-3
    _, a = unealta.simboluri(model_mic.tok, fara_it)
    assert model_mic.tok.decodeaza(a) == "Cu plăcere!"
    # ec1 ar fi adăugat spațiul: unealta nu
    assert not math.isclose(fara[0], ec1.biti_raspuns(model_mic, fara_it)[0], abs_tol=1e-6)


def test_c_raspuns_lung_fiecare_simbol_o_data(model_mic):
    q, a = unealta.simboluri(model_mic.tok, LUNG)
    assert len(a) > 2 * CONTEXT  # mai lung decât contextul: fereastră glisantă
    sir = q[-CONTEXT:] + a
    baza = len(sir) - len(a)
    ferestre = unealta.ferestre(len(sir), baza, CONTEXT)
    tinte = [j for _, t in ferestre for j in t]
    assert tinte == list(range(baza, len(sir)))  # fiecare simbol al răspunsului, o dată, în ordine
    for s, t in ferestre:
        assert s % (CONTEXT // 2) == 0
        assert all(1 <= j - s <= CONTEXT for j in t)  # cel mult `context` simboluri din stânga
        assert all(j - s > CONTEXT - CONTEXT // 2 or s == 0 for j in t)  # cât mai mult context
    b, o, glisanta = unealta.biti_item(model_mic, LUNG)
    assert glisanta and o == len(LUNG["raspuns"].encode())
    # simbol cu simbol: fiecare cu contextul lui, un pas al rețelei pe simbol
    pe_simbol = 0.0
    with torch.no_grad():
        for s, t in ferestre:
            for j in t:
                x = torch.tensor([sir[s:j]], dtype=torch.long)
                logp = torch.log_softmax(model_mic.retea(x, None)[0, -1].float(), dim=-1)
                pe_simbol -= logp[sir[j]].item()
    assert math.isclose(b, pe_simbol / math.log(2), rel_tol=1e-5)
    # cu prompt mai lung decât contextul: doar ultimele `context` simboluri ale lui contează
    lung_lung = {**LUNG, "prompt": "Text: " + "Ion are prune. " * 40 + LUNG["prompt"]}
    q2, _ = unealta.simboluri(model_mic.tok, lung_lung)
    assert len(q2) > CONTEXT and q2[-CONTEXT:] != q[-CONTEXT:]
    assert unealta.biti_item(model_mic, lung_lung)[1] == o


def test_c_model_cu_pozitii_refuza_raspunsul_lung(model_mic, monkeypatch):
    monkeypatch.setattr(model_mic, "_are_pozitii", lambda: True)
    with pytest.raises(unealta.Refuz, match="poziții"):
        unealta.biti_item(model_mic, LUNG)


@pytest.fixture(scope="module")
def model_salvat(model_mic, tmp_path_factory):
    return Path(model_mic.salveaza(str(tmp_path_factory.mktemp("salvat") / "mic.pt")))


def test_d_acelasi_fisier_aceeasi_iesire(model_salvat, model_mic, tmp_path, capsys):
    itemi = scrie_itemi(tmp_path / "itemi.jsonl", [FAPT, LUNG, SALUT])
    baza = ["--model", str(model_salvat), "--clasa", "module.model_gpt:ModelGPT", "--itemi", str(itemi),
            "--dispozitiv", "cpu", "--fire", "2"]
    assert unealta.main(baza + ["--iesire", str(tmp_path / "a.jsonl")]) == 0
    assert unealta.main(baza + ["--iesire", str(tmp_path / "b.jsonl")]) == 0
    a = (tmp_path / "a.jsonl").read_bytes()
    assert a == (tmp_path / "b.jsonl").read_bytes()
    randuri = [json.loads(r) for r in a.decode("utf-8").splitlines()]
    assert [r["id"] for r in randuri] == ["f1", "l1", "s1"]
    assert all(set(r) == {"id", "biti", "octeti"} for r in randuri)
    assert [r["octeti"] for r in randuri] == [len(it["raspuns"].encode()) for it in (FAPT, LUNG, SALUT)]
    # aceleași cifre ca în memorie (modelul încărcat de pe disc = modelul mic)
    assert math.isclose(randuri[0]["biti"], ec1.biti_raspuns(model_mic, FAPT)[0], abs_tol=2e-6)
    meta = json.loads((tmp_path / "a.jsonl.meta.json").read_text(encoding="utf-8"))
    assert meta["model"]["sha256"] == unealta.sha_fisier(model_salvat)
    assert meta["itemi"]["sha256"] == unealta.sha_fisier(itemi)
    assert meta["iesire"]["sha256"] == unealta.sha_fisier(tmp_path / "a.jsonl")
    assert meta["itemi"] == {**meta["itemi"], "cate": 3, "pe_fereastra_glisanta": 1}
    # nimic din text în ieșire
    text = a.decode("utf-8")
    assert "Bucure" not in text and "plăcere" not in text and "mere" not in text
    # nu scrie peste
    capsys.readouterr()
    assert unealta.main(baza + ["--iesire", str(tmp_path / "a.jsonl")]) == 1
    assert "există deja" in capsys.readouterr().err


@pytest.mark.parametrize("itemi, mesaj", [
    ([FAPT, {**SALUT, "id": "f1"}], "id dublat"),
    ([{k: v for k, v in FAPT.items() if k != "prompt"}], "prompt"),
    ([{k: v for k, v in FAPT.items() if k != "raspuns"}], "raspuns"),
    ([{**FAPT, "raspuns": ""}], "gol"),
])
def test_e_refuzurile_fara_iesire(tmp_path, capsys, itemi, mesaj):
    f = scrie_itemi(tmp_path / "itemi.jsonl", itemi)
    iesire = tmp_path / "o.jsonl"
    # modelul nu există: refuzul vine înainte de încărcarea lui
    assert unealta.main(["--model", str(tmp_path / "nu_exista.pt"), "--itemi", str(f), "--iesire", str(iesire)]) == 1
    assert mesaj in capsys.readouterr().err
    assert not iesire.exists() and not (tmp_path / "o.jsonl.meta.json").exists()


def test_e_prompt_fara_simboluri(model_mic):
    with pytest.raises(unealta.Refuz, match="niciun simbol"):
        unealta.biti_item(model_mic, {**FAPT, "prompt": ""})


def test_f_iesirea_e_primita_de_noteaza_cm(model_mic):
    spec = importlib.util.spec_from_file_location("noteaza_cm_s254",
                                                  RADACINA / "plan" / "hub_cm1" / "program" / "noteaza_cm.py")
    noteaza_cm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(noteaza_cm)
    itemi = [FAPT, SALUT, LUNG, {**SALUT, "id": "s2", "raspuns": "Cu plăcere, oricând!"}]
    randuri, lungi = unealta.noteaza(model_mic, itemi)
    assert lungi == 1
    biti = {r["id"]: json.loads(json.dumps(r)) for r in json.loads(
        "[" + ",".join(unealta.text_iesire(randuri).decode("utf-8").splitlines()) + "]")}
    rez = noteaza_cm.noteaza(itemi, biti, set())  # refuză dacă lipsește un id sau octeții nu sunt ai răspunsului
    assert set(biti) == {it["id"] for it in itemi}
    assert rez["parti"]["CM-D"]["itemi"] == 3 and rez["parti"]["CM-X"]["itemi"] == 1
    assert rez["parti"]["CM-X"]["octeti"] == len(LUNG["raspuns"].encode())
    assert not rez["valabil"]  # doar 4 itemi de probă
