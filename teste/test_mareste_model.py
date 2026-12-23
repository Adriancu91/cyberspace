"""S221: unelte/mareste_model.py — mărirea unui model.pt fără niciun pas de antrenare dă aceleași logit-uri."""

import json

import pytest
import torch

from unelte import mareste_model as mm


def _salvat(straturi=3, n_emb=32, capete=4, context=16, vocab=50, samanta=0):
    torch.manual_seed(samanta)
    setari = {"n_straturi": straturi, "n_capete": capete, "n_emb": n_emb, "context": context, "dropout": 0.0}
    retea = mm.retea_goala(setari, vocab)
    # greutăți ne-banale peste tot (LayerNorm inclus), ca să nu treacă testul din întâmplare
    with torch.no_grad():
        for p in retea.parameters():
            p.add_(0.05 * torch.randn_like(p))
    return {"setari": setari, "vocabular": [str(i) for i in range(vocab)], "stare": retea.state_dict(),
            "tokenizer": {"tip": "bpe", "bpe": {"x": 1}}}


def test_harta_12_16_un_strat_nou_dupa_2_5_8_11():
    h = mm.harta(12, 16)
    assert len(h) == 16
    assert [x["strat"] for x in h] == list(range(16))
    assert [x["din"] for x in h if x["nou"]] == [2, 5, 8, 11]
    assert [x["din"] for x in h if not x["nou"]] == list(range(12))
    for i, x in enumerate(h):  # fiecare strat nou vine imediat după stratul vechi pe care îl copiază
        if x["nou"]:
            assert h[i - 1] == {"strat": i - 1, "din": x["din"], "nou": False}


def test_marit_da_aceleasi_logituri_pe_3_secvente():
    vechi = _salvat()
    nou = mm.mareste_salvat(vechi, 4)
    r = mm.identic(vechi, nou, secvente=3, lungime=16)
    assert r["secvente"] == 3 and len(r["max_dif_pe_secventa"]) == 3
    assert r["max_dif"] <= 1e-5 and r["identic"]
    assert r["acelasi_simbol_ales"]


def test_12_la_16_la_forma_reala_mica():
    vechi = _salvat(straturi=12, n_emb=24, capete=3)
    nou = mm.mareste_salvat(vechi, 16)
    assert nou["setari"]["n_straturi"] == 16
    assert mm.identic(vechi, nou, secvente=3, lungime=16)["identic"]


def test_stratul_nou_e_copia_celui_de_dedesubt_cu_iesirile_pe_zero():
    vechi = _salvat()
    nou = mm.mareste_salvat(vechi, 4)
    h = mm.harta(3, 4)
    for x in h:
        for cheie, t in vechi["stare"].items():
            prefix = f"straturi.{x['din']}."
            if not cheie.startswith(prefix):
                continue
            rest = cheie[len(prefix):]
            t_nou = nou["stare"][f"straturi.{x['strat']}.{rest}"]
            if x["nou"] and rest in mm.NULE:
                assert not t_nou.any()
            else:
                assert torch.equal(t_nou, t)


def test_restul_ramane_si_sursa_neatinsa():
    vechi = _salvat()
    copie = {k: v.clone() for k, v in vechi["stare"].items()}
    nou = mm.mareste_salvat(vechi, 5)
    assert nou["vocabular"] == vechi["vocabular"] and nou["tokenizer"] == vechi["tokenizer"]
    assert {k: v for k, v in nou["setari"].items() if k != "n_straturi"} == \
        {k: v for k, v in vechi["setari"].items() if k != "n_straturi"}
    for k in ("emb_token.weight", "emb_pozitie.weight", "ln.weight", "ln.bias"):
        assert torch.equal(nou["stare"][k], vechi["stare"][k])
    assert all(torch.equal(copie[k], vechi["stare"][k]) for k in copie)
    assert vechi["setari"]["n_straturi"] == 3


def test_refuza_micsorarea():
    with pytest.raises(ValueError):
        mm.mareste_salvat(_salvat(), 3)


def test_cap_coada_mareste_identic_si_kgr(tmp_path):
    din = tmp_path / "model.pt"
    torch.save(_salvat(), din)
    iesire, kgr = tmp_path / "marit" / "m.pt", tmp_path / "marit" / "m.kgr"
    assert mm.main(["mareste", "--din", str(din), "--straturi", "4", "--iesire", str(iesire), "--kgr", str(kgr)]) == 0
    info = json.loads(iesire.with_suffix(".json").read_text(encoding="utf-8"))
    assert info["sha256_din"] == info["sha256_din_dupa"] and info["sha256"] == mm.sha256(iesire)
    assert info["straturi_vechi"] == 3 and info["straturi"] == 4 and len(info["harta"]) == 4
    assert info["sha256_kgr"] == mm.sha256(kgr)
    salvat = torch.load(iesire, map_location="cpu", weights_only=True)
    assert set(salvat) == {"setari", "vocabular", "stare", "tokenizer"}
    # dus-întors prin KGR1: aceleași greutăți
    from unelte.kgr1_in_model_pt import kgr1_in_salvat
    inapoi = kgr1_in_salvat(kgr)
    assert inapoi["setari"] == salvat["setari"]
    assert all(torch.equal(inapoi["stare"][k], salvat["stare"][k]) for k in salvat["stare"])
    rez = tmp_path / "identic.json"
    assert mm.main(["identic", "--vechi", str(din), "--nou", str(iesire), "--json", str(rez)]) == 0
    assert json.loads(rez.read_text(encoding="utf-8"))["identic"] is True
    with pytest.raises(FileExistsError):
        mm.main(["mareste", "--din", str(din), "--straturi", "4", "--iesire", str(iesire)])
    with pytest.raises(FileExistsError):
        mm.main(["identic", "--vechi", str(din), "--nou", str(iesire), "--json", str(rez)])
