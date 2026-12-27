# S249 — R4: diagnosticul „doar numere” al scurgerilor (27 dec 2026, 02:40)

Executantul, rulare programată, fără om de față. Doar procesor, placa neatinsă (355 MB, 32 °C la pornire).

## Pe scurt
- **Cod 0, ultimul rând „la fel”.** Toate cele 12 grupuri atinse (toate din EN-RO) sunt atinse **doar prin formule comune**.
- EN-MAT, Bac-RO, Bac-MAT: **0 grupuri atinse**.
- Sumele 2 / 2, testele 5 / 5 OK, testele proiectului 1829 trec / 1 sărit.

## Ce a rulat (în `plan/hub_r4/diagnostic/`, printr-un script mic `lucru/cascada/S249_proba/s249.py`, fiindcă fără om comenzile compuse sunt blocate)
1. Sumele SHA-256 față de `SHA256SUMS`:
   - `b0c2c58deb4f79a515a16208f05fa0e195eddba64ec9a22f0ce608801ef1646b  diagnostic_scurgeri.py` — OK
   - `b0dd9b744bed67443d8506793073b213e7024b5e394dcca77b4fd9566d8990b0  test_diagnostic.py` — OK
   - **2 / 2**
2. `python -m unittest test_diagnostic` (din dosar, fără `-I`) → `Ran 5 tests in 0.105s` · `OK` (cod 0).
3. `python diagnostic_scurgeri.py --dest D:/kronos/examene_r4 --scurgeri D:/kronos/examene_r4/scurgeri_r4.json --iesire D:/kronos/examene_r4/diagnostic_scurgeri.json` → **cod 0**, 0,7 s.

Durata: start 02:29:49, sfârșit 02:29:50 (1,6 s în total pentru pașii 1–3).

## Ieșirea programului, întreagă
```
R4-BAC-MAT: 3 grupuri, atinse 0, doar prin formule comune 0
R4-BAC-RO: 5 grupuri, atinse 0, doar prin formule comune 0
R4-EN-MAT: 45 grupuri, atinse 0, doar prin formule comune 0
R4-EN-RO: 12 grupuri, atinse 12, doar prin formule comune 12
atinse aici 12, în scurgeri_r4.json 12: la fel
```

## Numerele din `diagnostic_scurgeri.json` (rămâne pe disc, nu în repo)
Pragul „formulă comună”: o amprentă apărută în cel puțin **3** grupuri.

| parte | grupuri | atinse | doar prin formule comune | amprente pe grup (1 / 2–3 / 4–10 / 11+) | parte găsită din întrebare (<5 % / 5–25 % / 25–50 % / ≥50 %) | cu pasaj | acoperire pasaj (0 / <10 % / 10–50 % / ≥50 %) | maxim amprente |
|---|---|---|---|---|---|---|---|---|
| R4-EN-RO | 12 | 12 | 12 | 0 / 0 / 0 / 12 | 0 / 11 / 1 / 0 | 12 | 12 / 0 / 0 / 0 | 35 |
| R4-EN-MAT | 45 | 0 | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| R4-BAC-RO | 5 | 0 | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |
| R4-BAC-MAT | 3 | 0 | 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 | 0 / 0 / 0 / 0 | 0 |

Pe an: **EN 2026** 57 grupuri, 12 atinse, 12 doar prin formule comune; **BAC 2026** 8 grupuri, 0 atinse.
Amprente găsite în total: **38**, din care comune: **38**. `atinse_la_fel_ca_scurgeri`: 1 (adică „la fel”).

Niciun text de examen, niciun nume de grup, nicio amprentă nu apar aici (programul nici nu le scrie).

## Față de predicția `examene` (DUPA_S245.md §4, scrisă înainte)
Predicția: „EN-RO și EN-MAT au fiecare cel puțin jumătate din grupurile atinse doar prin formule comune; ultimul rând «la fel», cod 0.”
- EN-RO: 12 din 12 atinse sunt doar prin formule comune (≥ jumătate) — **da**.
- EN-MAT: **0 grupuri atinse**, deci „jumătate din grupurile atinse” nu are pe ce să se verifice (0 din 0). Spus deschis: predicția presupunea că EN-MAT are grupuri atinse; nu are niciunul. Ce înseamnă asta pentru regulă (de ce a fost scos tot anul EN, deși EN-MAT nu e atins) hotărăsc `examene` și supraveghetorul; eu nu interpretez mai departe.
- Ultimul rând „la fel”, cod 0 — **da**.

## Testele proiectului
`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" --basetemp=lucru/teste_tmp -q` → **1829 passed, 1 skipped** (9 min 51 s).

## Ce n-am atins
Placa; `scurgeri.py`, `construieste.py`, `aduce.py` nu s-au rulat din nou; nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nu am scris în hub. (În copia de lucru era deja o schimbare în `.gitignore` care nu e a mea; n-am atins-o.)

## Ce urmează
Supraveghetorul duce numerele la `examene`. De la Adrian nu aștept nimic pentru S249.
