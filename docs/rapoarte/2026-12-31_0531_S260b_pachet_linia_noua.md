# S260 partea (b): pachetul liniei noi 16 × 768 (31 dec 2026, 05:31)

Executantul, rularea automată de la 05:28. Doar procesor, placa neatinsă (30 °C, 324 MB, înainte de pornire).

## Pe scurt

Pachetul liniei noi e făcut și verificat. **4.718.568 ferestre = 196.607 pași × 4 × 6**, umplerea **+11** pe
`wikipedia-ro-w2`, iar suma `ferestre.bin` e **exact cea așteptată** de supraveghetor
(`3aa4ba212fb5aa6ac9a6f225a80e99053a9e04bd3b543ab6f1c5d1fb91dd0193`, 42.467.801 octeți). `verifica` dă `ok: true`,
`peste_o_granita: 0` și `identic_cu_planul: true`. Unealta setului deoparte pornește și dă cifrele de la S252.
Nicio antrenare pornită. Pachetul stă în `lucru/pachet_os/linia_noua_16x768/` și nu l-am copiat nicăieri.

## Pornirea

- 05:28, în Windows. Laboratorul era LIBER (de la 03:12). `porneste-test.txt` nu există; ultimul folosit e din
  30 dec 17:36. `urmatorul-test.txt` e cel vechi, din 25 dec. Deci regula serii e îndeplinită.
- `laborator-ocupat.txt` = OCUPAT („S260 (b) pachetul linia noua”) de la 05:35 până la final.
- `in_lucru` în coadă: commitul `55a002d`, urcat înainte de pornire.
- `git pull` a cerut `--autostash` din cauza schimbării din `.gitignore`, care nu e a mea. Schimbarea a rămas
  neatinsă, la fel `--help` și `punct.ck`.

## Pasul 1: rețeta și cele 32 de surse

- Rețeta copiată: `plan/linia_noua/reteta_linia_noua.json` → `lucru/linia_noua/reteta_linia_noua.json`, cu aceeași
  sumă `c988b5e7f862ac9b65746c8f79aefeb8741f3a79cc0b028f4d4f8c3ff9382c7c` la amândouă.
- Pentru fiecare sursă, `<sir>/index.json` există, `simboluri_total` = `simboluri_S260`, iar `sha256_tot` începe cu
  `sha256_tot_S260_inceput`: **32 / 32**.
- **Niciun `sir` schimbat**: toate dosarele au numele din rețetă.

## Pasul 2: `planifica`

`amestec_linia_noua.py planifica --reteta lucru/linia_noua/reteta_linia_noua.json --iesire lucru/pachet_os/linia_noua_16x768/ --umple wikipedia-ro-w2`
a ieșit cu **cod 0**, în câteva secunde.

| ce | așteptat | ieșit |
|---|---|---|
| ferestre | 4.718.568 | **4.718.568** ✓ |
| umplerea pe `wikipedia-ro-w2` | +11 | **+11** ✓ |
| sha256 `ferestre.bin` | `3aa4ba21…0193` | **`3aa4ba212fb5aa6ac9a6f225a80e99053a9e04bd3b543ab6f1c5d1fb91dd0193`** ✓ |
| octeți `ferestre.bin` | 42.467.801 | **42.467.801** ✓ |

Suma e aceeași, deci am trecut la pasul 4.

## Pasul 3: `verifica`

Cod 0. `sume` FORMAT.md / ferestre.bin / reteta.json: true; antetul (pași, adunare, lot, context, k, grupe): true;
**`ok: true`, `peste_o_granita: 0`, `identic_cu_planul: true`**, `probleme: []`, `pasi_faza` 19.660.

Ferestrele pe sursă (fiecare = ținta):

| sursă | treceri | ferestre |
|---|---|---|
| adrian-carti | 16 | 476 |
| adrian-chatgpt | 16 | 1.614 |
| adrian-claude | 16 | 1.892 |
| adrian-claude-canale | 16 | 219 |
| wikisource-ro | 6 | 343.690 |
| dgt-acquis | 6 | 444.100 |
| legi-istorice | 6 | 1.338 |
| wikivoyage-ro | 4 | 1.760 |
| proverbe-ro | 6 | 205 |
| alecsandri-1866 | 6 | 1.054 |
| europarl-ro | 6 | 65.385 |
| curia-ro | 6 | 231.100 |
| dgt-tm-2012 | 6 | 87.653 |
| taskmaster-1 | 6 | 14.761 |
| multiwoz-2.0 | 6 | 25.133 |
| programare-en/python-p3 | 2 | 9.804 |
| programare-en/sicp | 2 | 1.241 |
| programare-en/go | 2 | 2.953 |
| programare-en/rust-book | 2 | 1.221 |
| programare-en/rust-reference | 2 | 637 |
| programare-en/rust-nomicon | 2 | 328 |
| programare-en/rust-by-example | 2 | 417 |
| programare-en/postgresql | 2 | 5.933 |
| ratiune-en/g13n | 6 | 47.084 |
| ratiune-en/boole-legi | 6 | 3.190 |
| ratiune-en/boole-mal | 6 | 598 |
| ratiune-en/rouse-ball | 6 | 2.545 |
| ratiune-en/forallx | 6 | 942 |
| gutenberg-t6t7 | 6 | 1.703.137 |
| manuale-en/M1 | 6 | 4.888 |
| manuale-en/M2 | 6 | 13.207 |
| wikipedia-ro-w2 | 4 | 1.700.063 (cu +11 umplere) |
| **total** | | **4.718.568** |

Textul lui Adrian: 476 + 1.614 + 1.892 + 219 = **4.201 ferestre** (0,09 %), cum scrie în rețetă.

Cele 4 rafturi `adrian-*` (profilul `apasat`), procentele ferestrelor pe faze (din `verifica`):

| raft | primii 10 % | mijloc | ultimii 10 % | ferestre pe faze | fixate de regulă (primii / pe drum / ultimii) |
|---|---|---|---|---|---|
| adrian-carti | 28,571 % | 19,538 % | 51,891 % | 136 / 93 / 247 | 119 / 119 / 238 |
| adrian-chatgpt | 27,323 % | 20,198 % | 52,478 % | 441 / 326 / 847 | 404 / 403 / 807 |
| adrian-claude | 27,590 % | 19,556 % | 52,854 % | 522 / 370 / 1.000 | 473 / 473 / 946 |
| adrian-claude-canale | 29,224 % | 19,178 % | 51,598 % | 64 / 42 / 113 | 55 / 54 / 110 |

## Pasul 4: setul deoparte (doar proba, fără model)

- `teste/test_masura_deoparte.py`: **5 trec** (18,6 s, `CUDA_VISIBLE_DEVICES=-1`).
- Proba cu „papagalul” pe date inventate (`lucru/cascada/S252_proba/papagal.py`, neschimbat): bpc văzut **1,2512**,
  deoparte **7,7545** (diferența +6,5033), recită **100 % / 0 %**. Sunt exact cifrele de la S252: unealta pornește
  neschimbată. N-am folosit niciun model adevărat (nu există încă) și niciun text adevărat.
- `python -m pytest` pe toată suita: **nerulat**, cum cere sarcina (n-am atins cod). Ultima rulare: 1856 trec / 1 sărit
  (S260 a, 03:13).

## Pasul 5: sumele și locul

| fișier | octeți | sha256 |
|---|---|---|
| `ferestre.bin` | 42.467.801 | `3aa4ba212fb5aa6ac9a6f225a80e99053a9e04bd3b543ab6f1c5d1fb91dd0193` |
| `reteta.json` | 18.112 | `bbfe11c03803dc767e251d7e8f9525ea4027407c05234266e381bdbe0c8015f2` |
| `FORMAT.md` | 1.567 | `0f75d8a544a924309d29a6b89a53674488628b965166c136c016fc65c04a41fa` |
| `SHA256SUMS` | 236 | `eda49beeee60484ffa4e11e124bd7b931120a80117b77b31d1944575789e1639` |

- Cele trei sume din `SHA256SUMS` sunt egale cu cele calculate de mine.
- Dosarul `lucru/pachet_os/linia_noua_16x768/` are **42.487.716 octeți** (~40,5 MiB), în 4 fișiere.
- Pe C: sunt liberi **102.114.271.232 octeți (95,10 GiB)**.

## Verdictul

Toate cele 5 puncte cerute la „SEMNAL (b)” trec: 32 / 32 surse egale, `planifica` cod 0 cu suma așteptată, `verifica`
`ok` / 0 peste granițe / identic cu planul, unealta setului deoparte pornește, iar sumele sunt scrise. Pre-înregistrarea
nu am copiat-o, cum cere sarcina: vine după „da”-ul pornirii.

## Ce NU am făcut

Placa; nicio antrenare; nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio unealtă schimbată; nimic
pe stick (D:) sau pe `CYBERDATE`; pachetul nu l-am copiat nicăieri; nimic șters; `punct.ck`, `--help`, `.gitignore`
neatinse; nimic în hub.

## Ce urmează

Centrul hotărăște cum ajunge pachetul pe discul OS-ului (`antrenare copiaza-pachet`). Pornirea antrenării (~19,1 h la
349 ms / pas, adică ~2 nopți) cere „da”-ul lui Adrian. De la Adrian nu aștept nimic acum.
