"""S226 (Î10): unealta S217 (veriga C4 a șirului conv_ec1_be12) e în Git, neschimbată, și se importă."""
import hashlib
import importlib
import re
from pathlib import Path

CALE = Path(__file__).resolve().parent.parent / "unelte" / "s217_conversatie_pas.py"


def test_se_importa():
    m = importlib.import_module("unelte.s217_conversatie_pas")
    assert callable(m.curata) and callable(m.amprente) and m.N == 6
    assert str(m.CACHE).replace("\\", "/") == "lucru/cache/simboluri_conv_ec1_s217.pt"


def test_copia_e_neschimbata():
    octeti = CALE.read_bytes().replace(b"\r\n", b"\n")  # originalul are LF; un checkout cu CRLF nu contează
    primul, rest = octeti.split(b"\n", 1)
    suma = re.search(rb"[0-9a-f]{64}", primul).group().decode()
    assert hashlib.sha256(rest).hexdigest() == suma
