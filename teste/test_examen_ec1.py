"""S216: EC-1 (unelte/examen_ec1.py) — manifestul refuză un set schimbat cu un octet, `conv_bpb` dă același rezultat
de două ori, o înregistrare de dialog se notează doar pe răspuns."""

import json
from pathlib import Path

import pytest

torch = pytest.importorskip("torch")

from module.date_mostra import DateMostra  # noqa: E402
from module.model_gpt import ModelGPT  # noqa: E402
from module.tokenizer_bpe import TokenizerBPE, antreneaza_bpe  # noqa: E402
from unelte import examen_ec1 as ec1  # noqa: E402

DIALOG = {"fel": "chat_dialog", "id": "d1",
          "prompt": "Întrebare: Salut!\nRăspuns: Salut! Cu ce te pot ajuta?\nÎntrebare: Mulțumesc!\nRăspuns:",
          "intrebare": "Salut!\nRăspuns: Salut! Cu ce te pot ajuta?\nÎntrebare: Mulțumesc!",
          "raspuns": "Cu plăcere!"}
FAPT = {"fel": "chat_fapt", "id": "f1", "prompt": "Întrebare: Care e capitala României?\nRăspuns:",
        "intrebare": "Care e capitala României?", "raspuns": "Capitala României este București."}


@pytest.fixture(scope="module")
def model_mic(tmp_path_factory):
    cale = tmp_path_factory.mktemp("tok") / "tok.json"
    antreneaza_bpe(DateMostra(propozitii=600).text_antrenare() + " Salut! Cu plăcere! Mulțumesc! București.",
                   320).salveaza(cale)
    m = ModelGPT(n_straturi=2, n_capete=4, n_emb=64, context=64, tokenizer="bpe", cale_tokenizer=str(cale),
                 dispozitiv="cpu", samanta=7)
    m.tok = TokenizerBPE.incarca(cale)
    m._construieste()
    g = torch.Generator().manual_seed(3)
    with torch.no_grad():
        for p in m.retea.parameters():
            p.add_(0.05 * torch.randn(p.shape, generator=g))
    return m


def test_manifestul_refuza_un_set_schimbat_cu_un_octet(tmp_path):
    f = tmp_path / "set.jsonl"
    f.write_bytes(b'{"a": 1}\n')
    manifest = {"fisiere": {"set.jsonl": {"sha256": ec1.sha256(f)}}}
    ec1.verifica_manifest(manifest, tmp_path)  # neschimbat: trece
    f.write_bytes(b'{"a": 2}\n')
    with pytest.raises(SystemExit, match="EC-1 refuză"):
        ec1.verifica_manifest(manifest, tmp_path)
    f.unlink()
    with pytest.raises(SystemExit, match="lipsește"):
        ec1.verifica_manifest(manifest, tmp_path)


def test_manifestul_adevarat_se_potriveste():
    rad = Path(__file__).resolve().parents[1]
    m = rad / ec1.MANIFEST
    if not m.exists():
        pytest.skip("manifestul EC-1 nu e pe acest calculator")
    ec1.verifica_manifest(json.loads(m.read_text(encoding="utf-8")), rad)


def test_conv_bpb_la_fel_de_doua_ori(model_mic):
    a = ec1.conv_bpb(model_mic, [DIALOG, FAPT])
    b = ec1.conv_bpb(model_mic, [DIALOG, FAPT])
    assert a == b
    assert a["conv_bpb"] > 0 and set(a["pe_fel"]) == {"chat_dialog", "chat_fapt"}
    assert a["octeti"] == len(" Cu plăcere!".encode()) + len(" Capitala României este București.".encode())


def test_dialogul_se_noteaza_doar_pe_raspuns(model_mic):
    tok = model_mic.tok
    ids, n = ec1.simboluri_notate(tok, DIALOG, model_mic.setari["context"])
    assert tok.decodeaza(ids[-n:]) == " Cu plăcere!"
    assert tok.decodeaza(ids[:-n]).endswith("Mulțumesc!\nRăspuns:")
    assert "Salut! Cu ce te pot ajuta?" in tok.decodeaza(ids[:-n])  # replica de dinainte e context, nu notă
    # altă replică de dinainte schimbă contextul, nu și ce se notează
    alt = {**DIALOG, "prompt": DIALOG["prompt"].replace("Cu ce te pot ajuta?", "Bună ziua.")}
    ids2, n2 = ec1.simboluri_notate(tok, alt, model_mic.setari["context"])
    assert n2 == n and ids2[-n2:] == ids[-n:]
    _, o = ec1.biti_raspuns(model_mic, DIALOG)
    assert o == len(" Cu plăcere!".encode())


def test_fereastra_lunga_se_taie_din_stanga(model_mic):
    lung = {**FAPT, "prompt": "Text: " + "Ana are mere. " * 40 + "\n" + FAPT["prompt"]}
    ids, n = ec1.simboluri_notate(model_mic.tok, lung, model_mic.setari["context"])
    assert len(ids) == model_mic.setari["context"] + 1
    assert model_mic.tok.decodeaza(ids[-n:]) == " Capitala României este București."


def test_alegerea_ia_doar_unice_si_respecta_cotele():
    randuri = [json.dumps({"fel": "chat_fapt", "id": f"x{i % 5}"}) for i in range(20)] + \
              [json.dumps({"fel": "text", "id": f"t{i}"}) for i in range(3)]
    alese, info = ec1.alege(randuri, {"chat_fapt": 4, "text": 10})
    assert info["chat_fapt"] == {"unice": 5, "cerute": 4, "luate": 4}
    assert info["text"] == {"unice": 3, "cerute": 10, "luate": 3}
    assert len({json.dumps(p) for p in alese}) == len(alese) == 7
    assert ec1.alege(randuri, {"chat_fapt": 4, "text": 10}) == (alese, info)


def test_oprirea_la_rand_da_acelasi_raspuns_taiat(model_mic):
    from unelte.examen_chat import taie
    from unelte.romana_raspunsuri import taie as taie_r1

    for inceput in ("Întrebare: Salut!\nRăspuns:", "Întrebare: Care e capitala României?\nRăspuns:", "Ana are",
                    "Once upon a time", "Răspuns:"):
        for n in (1, 7, 40):
            plin = str(model_mic.completeaza(inceput, n))
            scurt = ec1.completeaza_rand(model_mic, inceput, n)
            assert taie(scurt) == taie(plin) and taie_r1(scurt) == taie_r1(plin)
            assert plin.startswith(scurt)


def test_gata_randul():
    assert not ec1.gata_randul("\n\n Salut")
    assert ec1.gata_randul(" Salut!\n")
    assert ec1.gata_randul("<|endoftext|>")
