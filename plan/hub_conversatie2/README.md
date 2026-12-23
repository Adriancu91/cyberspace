# `examene/conversatie-2/` — conversația română, valul doi (pasul 8)

Scris 23 dec 2026, agentul `examene` (sesiunea 8). Nu e un examen nou: e **lista surselor de date de conversație** scrise de
oameni, pentru după K-C1, cu programele care le aduc și le curăță și cu suprapunerea măsurată față de EC-1.
Examenul rămâne EC-1 (al lui Kronos, neschimbat).

| fișier | ce e |
|---|---|
| `SURSE.md` | sursele acceptate (5) și respinse (9), licențele citite la sursă, mărimile |
| `PROPUNERE_AMESTEC.md` | cât din fiecare, de ce, cum s-ar vedea dacă ajută (doar propunere) |
| `RISCURI.md` | scurgeri, licențe, text de mașină, date personale, părtiniri, ce nu rezolvă |
| `SUPRAPUNERE_EC1.json` | cifrele suprapunerii cu EC-1 pe fiecare sursă + id-urile de scos |
| `manifest_cloud_2026-12-23.json` | fișierele aduse azi în cloud: adresa, octeții, SHA-256, licența, data |
| `program/` | `surse_lista.json`, `aduna.py`, `extrage.py`, `suprapunere.py`, `comun.py`, `test_conversatie2.py` |
| `SHA256SUMS` | sumele fișierelor de mai sus |

## Pe workstation (la Kronos), după „da”-ul lui Adrian pentru descărcare
```
cd examene/conversatie-2/program
python -m unittest test_conversatie2                 # 15 OK
python aduna.py --dest D:/date/conv2                  # ~0,84 GB; refuză orice sumă alta decât în listă
python extrage.py --dest D:/date/conv2 --iesire D:/date/conv2/jsonl
python suprapunere.py --ec1 <cyberspace>/docs/conversatie --surse D:/date/conv2/jsonl/*.jsonl --iesire D:/date/conv2/suprapunere.json
```
Tatoeba se schimbă săptămânal: dacă suma nu mai e aceeași, `aduna.py` o lasă `.respins`; cu `--accepta-schimbate` o
păstrează și scrie suma nouă în manifest (atunci cifrele se refac cu `suprapunere.py`).
Ieșirea lui `suprapunere.py` pe workstation trebuie să dea aceleași cifre ca `SUPRAPUNERE_EC1.json` (aceleași fișiere,
aceleași sume); în plus se rulează scurgerile față de R1 ascuns și față de W2 (`PROPUNERE_AMESTEC.md`, ultimul capitol).
