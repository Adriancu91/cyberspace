"""Măsura setului deoparte (unelte/masura_deoparte.py, S252): doar date mici făcute aici și modele făcute aici."""

from __future__ import annotations

import contextlib
import json
import math
import random

import pytest

from unelte import masura_deoparte as unealta
from unelte.examen_validari_ws import masoara

torch = pytest.importorskip("torch")

LITERE = "abcdefghijklmnopqrstuvwxyz "


def texte_inventate(samanta: int, cate: int, lungime: int) -> list[str]:
    """Texte din litere la întâmplare (nimic din ele nu apare în regulile scrise de unealtă)."""
    rng = random.Random(samanta)
    return ["".join(rng.choice(LITERE) for _ in range(lungime)) for _ in range(cate)]


class Papagal:
    """Un „model” de probă care știe pe de rost textul văzut: după ultimele K litere, prezice litera care le urma în
    textul văzut (altfel spațiul). Pe litere, cu vocabularul LITERE. Biții: 1 pe literă ghicită, 8 pe literă greșită."""

    K = 6

    def __init__(self, vazut: list[str]):
        self.setari = {"context": 128}
        self.dispozitiv = "cpu"
        self.tok = None  # masoara dă atunci doar bpb (biti_pentru)
        self.urmator: dict[str, str] = {}
        for t in vazut:
            for i in range(self.K, len(t)):
                self.urmator.setdefault(t[i - self.K: i], t[i])
        self.retea = self._Retea(self)

    class _Retea:
        def __init__(self, model: "Papagal"):
            self.model = model

        def eval(self):
            return self

        def __call__(self, x, m):
            assert m is None
            b, t = x.shape
            logits = torch.zeros((b, t, len(LITERE)))
            for i in range(b):
                sir = "".join(LITERE[int(c)] for c in x[i])
                for j in range(t):
                    logits[i, j, LITERE.index(self.model.prezice(sir[: j + 1]))] = 1.0
            return logits

    def prezice(self, inainte: str) -> str:
        return self.urmator.get(inainte[-self.K:], " ")

    def _codifica(self, text: str):
        return torch.tensor([LITERE.index(c) if c in LITERE else 0 for c in text], dtype=torch.long)

    def _autocast(self):
        return contextlib.nullcontext()

    def _are_pozitii(self) -> bool:
        return False

    def biti_pentru(self, text: str) -> float:
        return 8.0 + sum(1.0 if self.prezice(text[:i]) == text[i] else 8.0 for i in range(1, len(text)))


def scrie_dosar(dosar, texte):
    dosar.mkdir(parents=True, exist_ok=True)
    for k, t in enumerate(texte):
        (dosar / f"f{k:03d}.txt").write_text(t, encoding="utf-8")
    return dosar


def test_papagalul_recita_vazut_si_nu_deoparte():
    vazut = texte_inventate(1, 12, 400)
    deoparte = texte_inventate(2, 3, 400)
    model = Papagal(vazut)
    n = unealta.masura(model, vazut, deoparte, samanta=5, r=30, prag=16)
    assert n["recita_vazut"] > n["recita_deoparte"] and n["recita_diferenta"] > 0
    assert n["recita_vazut"] > 0.5
    assert n["diferenta"] > 0 and n["bpc_deoparte"] > n["bpc_vazut"]
    assert n["parti"]["vazut"]["caractere_bucata"] == n["parti"]["deoparte"]["caractere"]
    # (a) bpc_deoparte = ce dă masoara direct pe același text (lipit cu separatorul)
    text = unealta.lipeste(deoparte)
    r = masoara(model, text)
    assert n["bpc_deoparte"] == r["bpb"] * r["octeti"] / len(text)
    assert math.isclose(n["bpc_deoparte"], model.biti_pentru(text) / len(text))


def test_bucata_vazuta_are_exact_caracterele_si_depinde_de_samanta():
    vazut = texte_inventate(3, 20, 300)
    for caractere in (1, 299, 300, 305, 1234, 3000):
        a = unealta.bucata_vazuta(vazut, caractere, 7)
        assert len(unealta.lipeste(a)) == caractere
        assert all(t in vazut for t in a[:-1])  # toate întregi, doar ultimul tăiat
    assert unealta.bucata_vazuta(vazut, 2000, 7) == unealta.bucata_vazuta(vazut, 2000, 7)
    assert unealta.bucata_vazuta(vazut, 2000, 7) != unealta.bucata_vazuta(vazut, 2000, 8)
    with pytest.raises(unealta.Refuz, match="mai scurt"):
        unealta.bucata_vazuta(vazut, 10**6, 7)


def test_refuzurile():
    vazut = texte_inventate(1, 10, 400)
    deoparte = texte_inventate(2, 3, 400)
    model = Papagal(vazut)
    with pytest.raises(unealta.Refuz, match="și în văzut și în deoparte"):
        unealta.masura(model, vazut, deoparte + [vazut[4]], samanta=1, r=5)
    with pytest.raises(unealta.Refuz, match="gol"):
        unealta.masura(model, vazut, [], samanta=1, r=5)
    with pytest.raises(unealta.Refuz, match="prea puțin text"):
        unealta.masura(model, vazut, ["zorqua" * 10], samanta=1, r=5)  # 60 de simboluri < 96
    with pytest.raises(unealta.Refuz, match="prea puțin text"):
        unealta.masura(model, vazut, deoparte, samanta=1, r=10**5)


@pytest.fixture(scope="module")
def model_mic(tmp_path_factory):
    """Un model mic adevărat, antrenat pe loc pe procesor și salvat de Kronos (ca la test_examen_validari_ws)."""
    from kronos.cai import gaseste_model
    from teste.test_bucla_cinstita import config_mic, fise
    from unelte import antrenare_lunga

    tmp_path = tmp_path_factory.mktemp("masura_deoparte")
    with pytest.MonkeyPatch.context() as mp:
        mp.chdir(tmp_path)
        cale = config_mic(tmp_path, "antrenare_lunga_md", model=', cale_stare = "lucru/antrenare_lunga_md/gpt.pt"',
                          spatiu="lot = [4]")
        assert antrenare_lunga.main(["--config", str(cale), "--ore", "1", "--pauza", "0", "--racire", "0",
                                     "--lungime", "20"]) == 0
        fisa = [f for f in fise(tmp_path) if f.get("model_salvat")][-1]
        fisier = gaseste_model(fisa["model_salvat"])
    from pathlib import Path

    fisier = Path(fisier)
    if not fisier.is_absolute():
        fisier = tmp_path / fisier
    if not fisier.exists():
        fisier = fisier.with_suffix(".pt")
    return {"fisier": fisier, "clasa": fisa["module"]["model"]["cale"], "dosar": tmp_path}


def test_cap_coada_pe_un_model_salvat(model_mic, tmp_path, capsys):
    vazut = texte_inventate(11, 8, 1500)
    deoparte = texte_inventate(12, 2, 1500)
    dv = scrie_dosar(tmp_path / "vazut", vazut)
    jsonl = tmp_path / "deoparte.jsonl"
    jsonl.write_text("".join(json.dumps({"text": t}) + "\n" for t in deoparte), encoding="utf-8")
    def baza_cu(samanta: str) -> list[str]:
        return ["--model", str(model_mic["fisier"]), "--clasa", model_mic["clasa"], "--vazut", str(dv),
                "--deoparte", str(jsonl), "--samanta", samanta, "--r", "4", "--dispozitiv", "cpu", "--fire", "2"]

    baza = baza_cu("3")
    assert unealta.main(baza + ["--iesire", str(tmp_path / "a.json")]) == 0
    assert unealta.main(baza + ["--iesire", str(tmp_path / "b.json")]) == 0
    a = (tmp_path / "a.json").read_bytes()
    assert a == (tmp_path / "b.json").read_bytes()  # aceeași sămânță → același JSON, la octet
    assert unealta.main(baza_cu("4") + ["--iesire", str(tmp_path / "c.json")]) == 0
    assert (tmp_path / "c.json").read_bytes() != a
    r = json.loads(a)
    assert r["model"]["sha256"] == unealta.sha_fisier(model_mic["fisier"])
    assert r["intrari"]["deoparte"]["sha256_intrare"] == unealta.sha_fisier(jsonl)
    assert len(r["intrari"]["vazut"]["sha256_fisiere"]) == 8
    assert r["parti"]["deoparte"]["fisiere"] == 2 and r["parti"]["vazut"]["fisiere_total"] == 8
    assert all(0 <= r[k] <= 1 for k in ("recita_vazut", "recita_deoparte"))
    assert all(math.isfinite(r[k]) and r[k] > 0 for k in ("bpc_vazut", "bpc_deoparte"))
    assert math.isclose(r["diferenta"], r["bpc_deoparte"] - r["bpc_vazut"])
    # bpc_deoparte = masoara direct, pe același model și același text
    model = unealta.incarca(model_mic["fisier"], model_mic["clasa"], "cpu")
    text = unealta.lipeste(deoparte)
    m = masoara(model, text)
    assert math.isclose(r["bpc_deoparte"], m["bpb"] * m["octeti"] / len(text), rel_tol=1e-9)
    # nimic din text în ieșire: niciun fragment de 12 litere din vreun text de intrare
    iesire = a.decode("utf-8")
    for t in vazut + deoparte:
        assert not any(t[i: i + 12] in iesire for i in range(0, len(t) - 12, 7))
    # refuzul la fișier comun: cod 1, fără ieșire
    (dv / "zz_comun.txt").write_text(deoparte[0], encoding="utf-8")
    capsys.readouterr()
    assert unealta.main(baza + ["--iesire", str(tmp_path / "d.json")]) == 1
    assert not (tmp_path / "d.json").exists() and "REFUZ" in capsys.readouterr().err
    # nu scrie peste o măsură
    assert unealta.main(baza + ["--iesire", str(tmp_path / "a.json")]) == 1


def test_deoparte_gol_refuzat_inainte_de_model(tmp_path, capsys):
    dv = scrie_dosar(tmp_path / "v", texte_inventate(1, 3, 300))
    gol = tmp_path / "gol"
    gol.mkdir()
    assert unealta.main(["--model", str(tmp_path / "nu_exista.pt"), "--vazut", str(dv), "--deoparte", str(gol),
                         "--iesire", str(tmp_path / "o.json")]) == 1
    assert "gol" in capsys.readouterr().err and not (tmp_path / "o.json").exists()
