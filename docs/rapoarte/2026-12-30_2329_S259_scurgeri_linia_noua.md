# S259 — Linia nouă, pasul 4: sumele textului sosit, `surse_zero.json` și scurgerile pe amestecul final

Scris de executant, 30 dec 2026, 23:29. Doar procesor (`CUDA_VISIBLE_DEVICES=-1`), placa neatinsă, fără rețea.
În raport sunt doar numere și sume, niciun rând din examene sau din rafturi.

## Pe scurt

**Verdictul: „amestec curat”.** Toate cele 50 de fișiere sosite au suma bună; în text erau bucăți din examene și din
validări; documentele care le conțin sunt trecute pe o listă de scos (**9.676 documente, 12.706.093 cuvinte**). Pe
amestecul fără ele, CM-1 și R4 dau **0 bucăți proprii rămase**. Nimic șters din rafturi, nimic schimbat în unelte.

## Ce a rulat

- Lanțul `lucru/cascada/S259/s259.py`, pornit prin `cascada.py porneste S259` la 21:05:02 (procesul 6084), terminat
  23:10:35, **cod 0** (2 h 05 min, sub limita de 4 h). Jurnalul complet: `lucru/linia_noua/s259.json`.
- Laboratorul: OCUPAT la pornire, LIBER scris de script la 23:10. Niciun semn nou de test în `C:\Kronos\cyber-test`
  (ultimul `porneste-test-folosit` 17:36; `urmatorul-test.txt` e cel vechi).
- Locul liber pe C: 100,32 GiB înainte, 99,20 GiB după.

## Pasul 1 — sumele

| ce | rezultat |
|---|---|
| rânduri în `SOSIRE.tsv` | 50 |
| egale (sha256 + octeți) | **50 / 50**, 0 diferite |
| `DOAR-PENTRU-MASURARE` separat în `masurare/` | da |
| `LISTA.tsv` din hub | necitită (citirea hub-ului cere aprobare) → comparat cu copia `plan/hub_mutare_statie/PLECARE.tsv`, sha256 `7168be2e…3fce` (= cea scrisă de supraveghetor) |

## Pasul 2 — `surse_zero.json` și `amestec_lista.tsv`

- 32 de surse: 31 de fișiere de învățare (A 9 cu proverbele, B 4, C 18) + Wikipedia RO W2 (partea de antrenare).
- Proverbele: doar pagina „Proverbe românești”, **1.145** (cât trebuia), în `lucru/linia_noua/proverbe_romanesti.jsonl`,
  sha256 `ee2eee2c…4733`.
- Taskmaster-1 și MultiWOZ: textul lor stă în lista `rostiri`, pe care uneltele CM-1/R4 nu o citesc; în `surse_zero.json`
  am pus pentru ele copia text din `lucru/linia_noua/text/`, cu calea originalului alături (uneltele neschimbate).

| fișier | sha256 |
|---|---|
| `lucru/linia_noua/surse_zero.json` | `1081dac67753fc2abccd42783e41a01609a075a835b9d4e3bb345b613a94a91c` |
| `lucru/linia_noua/amestec_lista.tsv` | `d22bae652773a92b8607c079d9be085ead82b61f8221fc4d0ef2f7aea4f2c47f` |

## Pasul 3 — cuvintele (față de MS4)

| parte | documente | octeți | cuvinte | MS4 | diferența |
|---|---:|---:|---:|---:|---:|
| A (cu proverbele, 7.935 cuv.) | 30.459 | 448.220.379 | 63.941.996 | 63.904.484 + proverbele | +29.577 (fără proverbe) |
| B | 2.480 | 622.070 | 83.326 | 83.326 | 0 |
| C | 14.928 | 555.114.379 | 92.274.087 | 92.232.643 | +41.444 |
| W2 (Wikipedia RO) | 277.358 | 755.408.411 | 108.475.273 | — | — |
| **total** | 325.225 | 1.759.365.239 | **264.774.682** | | |

Diferențele de numărare (sub 0,05 %) nu opresc, după regulă; sumele sunt toate bune (pasul 1).

## Pasul 4 — CM-1

Suma `itemi_cm.jsonl` = `014b2278…da1a` ✓. Ieșirea `scurgeri_cm_linia_noua.json`, sha256 `145f160d…ab99`.

| parte | itemi | atinși de amestec | rămân |
|---|---:|---:|---:|
| cm_cafenea | 300 | 5 | 295 |
| cm_oracol | 23 | 1 | 22 |
| cm_xquad | 300 | 1 | 299 |

7 itemi atinși (motiv: bucată proprie a întrebării / răspunsului găsită); căutarea mea pe documente găsește aceiași 7
(`aceleasi_excluse`: da). Cei 644 din `id_scoase_din_antrenare.txt`: 0 în rafturile noi.

## Pasul 5 — R4 zero

Suma `itemi_r4.jsonl` = `9fb6a110…66f5` ✓. Testele `test_scurgeri_zero`: **13 OK**. Ieșirea `scurgeri_zero.json`,
sha256 `98056c56…e4fd`.

| grup | itemi | atinși | rămân |
|---|---:|---:|---:|
| R4-BAC-RO | 5 | 0 | 5 |
| R4-BAC-MAT | 3 | 0 | 3 |
| R4-EN-RO | 12 | 0 | 12 |
| R4-EN-MAT | 45 | 0 | 45 |

Niciun grup R4 atins, niciun an scos; amprente găsite: 0 la unealtă, 0 la căutarea mea.

## Pasul 6 — validările

`unelte/scurgeri_examen.py`, primele 100.000 de litere din fiecare validare. Ieșirea
`scurgeri_examen/scurgeri_20261230_211925.json`, sha256 `3d4f9d2d…a0a1`.

| validare | texte | bucăți găsite | litere acoperite | texte aproape copiate | documente atinse, pe raft |
|---|---:|---:|---:|---:|---|
| romana_wikipedia | 21 | 21,2 % | 35,1 % | 28,6 % | wikipedia-ro-w2 8.329, dgt-acquis 1 |
| romana_wikipedia_curat | 13 | 16,3 % | 25,9 % | 0,0 % | wikipedia-ro-w2 2.198 |
| romana_web | 31 | 0,01 % | 0,06 % | 0,0 % | wikipedia-ro-w2 1 |
| romana_web_curat | 38 | 0,01 % | 0,11 % | 0,0 % | wikipedia-ro-w2 2 |
| romana_carti | 8 | 40,6 % | 40,8 % | 62,5 % | wikisource-ro 9, wikipedia-ro-w2 1 |
| romana_carti_curat | 7 | 53,2 % | 53,4 % | 71,4 % | wikisource-ro 9, wikipedia-ro-w2 1 |
| traducere (europarl) | 314 | 40,7 % | 48,8 % | 43,6 % | dgt-acquis 626, europarl-ro 450, dgt-tm-2012 100, curia-ro 51, wikipedia-ro-w2 20, legi-istorice 1 |
| traducere_curat | 311 | 40,9 % | 48,9 % | 45,0 % | dgt-acquis 327, europarl-ro 362, curia-ro 29, dgt-tm-2012 30, wikipedia-ro-w2 17, legi-istorice 1 |

De observat (doar observație): validările de cărți și de traducere se suprapun mult cu rafturile noi (Wikisource,
Europarl, DGT, Curia) — e de așteptat, vin din aceleași surse. De aceea lista de scos e mare la Europarl.

## Pasul 7 — lista de scos din TEXT

`lucru/linia_noua/de_scos.tsv`: **9.676 documente, 12.706.093 cuvinte** (4,80 % din cuvintele amestecului),
sha256 `ca9e7f36664fae7f766bb1cc314c7cb7700c68ce3b99b8c91002e1ea395fff31`. Nu am șters nimic; lista se aplică la pachet (S260).

| raft | documente | ies documente | ies cuvinte |
|---|---:|---:|---:|
| wikipedia-ro-w2 | 277.358 | 8.437 | 4.066.003 |
| europarl-ro | 1.238 | 451 | 6.061.186 |
| dgt-acquis | 15.436 | 627 | 1.705.024 |
| curia-ro | 1.520 | 51 | 426.879 |
| dgt-tm-2012 | 1.761 | 100 | 425.983 |
| wikisource-ro | 8.902 | 9 | 16.585 |
| legi-istorice | 27 | 1 | 4.433 |
| celelalte 25 de rafturi (B întreg, C întreg, proverbe, Alecsandri, Wikivoyage) | — | 0 | 0 |

Pe motiv (un document poate avea mai multe): val:romana_wikipedia 8.330, val:romana_wikipedia_curat 2.198,
val:traducere 1.248, val:traducere_curat 766, cm 77, val:romana_carti 10, val:romana_carti_curat 10,
val:romana_web_curat 2, val:romana_web 1. R4: 0. Cei 644 (id644): 0.

Partea B (textele lui Adrian) și partea C (engleză, cod, rațiune) nu pierd nimic.

## Pasul 8 — verificarea pe amestecul fără documentele de scos

`surse_zero_dupa_scoatere.json` (sha256 `29e195f9…b8`, 1,60 miliarde de caractere în loc de 1,69):

| unealtă | bucăți proprii rămase | ieșire (sha256) |
|---|---:|---|
| CM-1 | **0** (300 / 23 / 300 itemi, 0 atinși) | `e86b3928…07a4` |
| R4 zero | **0** (toate cele 4 grupuri neatinse) | `32d4b0dc…84a6` |

Pasul 8 cere, după scris, doar CM-1 și R4; validările nu le-am mai trecut o dată prin unealtă după scoatere
(documentele găsite la pasul 6 sunt toate pe lista de scos).

## Verdictul

Toți pașii 1–8 trec → **„amestec curat”**, cu `surse_zero.json` (`1081dac6…a91c`), `amestec_lista.tsv` (`d22bae65…c47f`),
`de_scos.tsv` (`ca9e7f36…ff31`). S259 nu e o antrenare, deci nu are pre-înregistrare proprie; regula verdictului e cea
scrisă în coadă înainte de pornire.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" -q`: **1856 passed, 1 skipped** (9 min 59 s).
Nu am atins niciun cod din repo.

## Ce urmează

- S262 (inventarul locului, doar citire), aprobată pentru aceeași rulare.
- S260 (pasul 5: simbolurile pe sursă și setul deoparte) pornește doar cu semnalul supraveghetorului.
- De la Adrian: nimic de hotărât aici.
