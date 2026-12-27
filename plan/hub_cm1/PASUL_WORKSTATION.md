# CM-1 pe workstation — pașii pentru executantul Kronos (în Windows, doar procesor, nimic adus de pe internet)

Scris de agentul `examene`, 27 dec 2026. Regula: `PROPUNERE.md` (scrisă înaintea oricărei cifre). Programele se copiază
din hub în repo-ul Kronos de supraveghetor (ca la R4: `plan/hub_r4/`), de ex. `plan/hub_cm1/program/`.
`EXTRASE` = dosarul cu ieșirile lui `extrage.py` de la S227 (calea o știe supraveghetorul; sumele sunt mai jos).
`DEST` = dosar nou de lucru, în afara datelor de antrenare (de ex. `D:\kronos\examene_cm1`).

| pas | comanda (din `program/`) | trebuie să iasă | altfel |
|---|---|---|---|
| 0 | sumele celor 5 programe (aceeași comandă ca la R4, pasul 0) | = `..\SHA256SUMS` (5 / 5) | stop |
| 0b | `python -m unittest test_cm` | `Ran 12 tests` … `OK` | stop; în hub doar numele testelor picate |
| 1 | sumele din `EXTRASE`: `wiki_oracol.jsonl` `6792f2ef…c38f`, `wiki_cafenea.jsonl` `2ef9caf3…6c02`, `xquad_ro.jsonl` `0eb7c959…1ffba` (întregi în `examene/conversatie-2/SUPRAPUNERE_EC1.json`, `iesiri_extrage_sha256`) | 3 / 3 la fel | stop: `construieste_cm.py` oricum refuză (cod 2) |
| 2 | `python construieste_cm.py --extrase EXTRASE --suprapunere ..\..\conversatie-2\SUPRAPUNERE_EC1.json --iesire DEST` | cod 0; în `DEST`: `itemi_cm.jsonl`, `id_scoase_din_antrenare.txt`, `MANIFEST.json`, `numaratori.json`, `SHA256SUMS`. **Predicția mea (scrisă acum):** CM-O 20–35 de itemi, CM-C 300, CM-X 300–330 | dacă CM-C < 300 sau CM-X < 300: nu se schimbă nimic, se scriu doar numerele |
| 2b | același pas încă o dată în `DEST2` | aceleași sume în `SHA256SUMS` (programul e determinist) | stop |
| 3 | (când există amestecul liniei noi și `surse_zero.json`) `python scurgeri_cm.py --itemi DEST\itemi_cm.jsonl --surse surse_zero.json --iesire DEST\scurgeri_cm_linia_noua.json`; la fel pentru martor, cu sursele modelului 513 → `scurgeri_cm_martor.json` | „bucăți proprii rămase: 0” | stop |
| 4 | biții pe item, cu unealta lui Kronos (formatul: `../PANA-PE-5-IANUARIE.md` §2.1) → `biti_cm_<model>.jsonl` | un rând pe fiecare item | — |
| 5 | `python noteaza_cm.py --dosar DEST --biti biti_cm_<model>.jsonl --excluse DEST\scurgeri_cm_martor.json DEST\scurgeri_cm_linia_noua.json --iesire nota_cm_<model>.json` | cod 0; `valabil: true` dacă CM-D ≥ 150 și CM-X ≥ 150 | „doar scris”, cu numerele |

Pașii 0–2 se pot face **oricând**, înaintea pachetului liniei noi (B2); pașii 3–5 abia după ce amestecul e fixat și
pragurile sunt în pre-înregistrarea Kronos. `scoate_din_set.py` (pe TUF, pentru setul bibliotecii `conversatie-ro`
și orice set cu paginile „Wikipedia:”): `python scoate_din_set.py --itemi itemi_cm.jsonl --set <set.jsonl>
--ids-scoase cm_ids.txt --numaratori cm_num.json` — `itemi_cm.jsonl` merge pe TUF doar ca fișier de lucru, nu în hub.

## Ce vine în hub — doar numere
`numaratori.json` (câți itemi pe parte, câți scoși la fiecare filtru), suma lui `itemi_cm.jsonl`, rândul „bucăți proprii
rămase”, nota (`bpb` pe parte, numărul de itemi). **Niciodată** `itemi_cm.jsonl`, replici, întrebări sau răspunsuri.
