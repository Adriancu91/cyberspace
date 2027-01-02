# S272 — notele informative ale lui N1 și N2 (doar procesor) — 2 ian 2027, 03:59

Scris de executant. **Doar informativ, fără verdict** (pre-înregistrările `2026-12-31_linia_noua.md` §3.5 și
`2027-01-01_noaptea_2.md` §3.5). Verdictele S271 rămân cum sunt; nimic scris în pre-înregistrări.

## Ce a rulat
- Pornită de cascadă la 02:30:14 (`lucru/cascada/S272.json`, pid 7572), terminată la 03:44:01, **cod 0**, 73,8 minute în total.
- Scriptul: `lucru/cascada/S272/s272.py` (copia felului S250 / `S200_proba/noteaza.py`; examenele citite chiar din
  `S200_proba/noteaza.py`, doar calea modelului schimbată). Nu a fost nevoie de încărcarea de la S271: clasa a primit modelul 16 × 768.
- Totul pe procesor (`CUDA_VISIBLE_DEVICES=-1`, `--dispozitiv cpu`). Placa neatinsă: la sfârșit avea tot 1.582 MB / 32 °C,
  ocupați doar de chatul S270 (neoprit).
- Laboratorul: OCUPAT („S272 note informative N1 N2”) cât a rulat, apoi **LIBER** (03:44). Niciun `porneste-test.txt` / `urmatorul-test.txt` nou.
- Sumele modelelor, înainte = după (`neschimbate: true`):
  - N1 `lucru/note_linia_noua/N1/model.pt` = `bc4cc1d0…edaa4`
  - N2 `lucru/chat_statie/model_n2/model.pt` = `c7d48450…2370`
- Manifestul EC-1 neschimbat: `25135ff35463d955e0b69f54d1c43597e9abeb6dbd5221b0a731d406b3eaa790`.
- Sumele bucăților martor (aceleași la N1 și N2): cod `69131593…de53`, fabule `3411f898…5905`, europarl `55881874…888a`, numere `b9c6fb6d…1198`.

## Cifrele (biți pe octet: mai mic = mai bine; EC-1 N2–N4: răspunsuri corecte din 200, N5: scor R1)

| notă | martor S228 | N1 | N1 − martor | N2 | N2 − martor |
|---|---|---|---|---|---|
| română (trei părți) | 1,144049 | 1,243820 | +0,099771 | 1,172439 | +0,028390 |
| `examen_bpb` | 1,509128 | 1,185571 | −0,323557 | 1,182892 | −0,326236 |
| cod | 0,884883 | 1,536267 | +0,651384 | 1,509018 | +0,624135 |
| numere | 0,482243 | 2,092438 | +1,610195 | 2,054178 | +1,571935 |
| fabule | 0,844167 | 0,856128 | +0,011961 | 0,818676 | −0,025491 |
| europarl | 0,777267 | 1,074285 | +0,297018 | 1,056636 | +0,279369 |
| EC-1 N1 (conv_bpb) | 0,2408 | 1,1204 | +0,8796 | 1,0659 | +0,8251 |
| EC-1 N2 (chat) | 50 | 10 | −40 | 18 | −32 |
| EC-1 N3 | 168 | 2 | −166 | 2 | −166 |
| EC-1 N4 (formulări) | 153 | 13 | −140 | 10 | −143 |
| EC-1 N5 (R1) | 84,53 | 65,2 | −19,33 | 52,0 | −32,53 |

Româna pe părți (bpb): N1 — wikipedia 0,966594 · web 1,500663 · cărți 1,286444; N2 — wikipedia 0,887670 · web 1,416505 · cărți 1,240456
(octeți: 103.501 / 98.395 / 80.259). „Română (trei părți)” include și web-ul, de aceea e mai mare decât paza română de la S271 (wikipedia + cărți: 1,106292 / 1,041753).

De știut (§3.5, scris dinainte): `examen_bpb` e mai ales TinyStories, care a ieșit din amestec — **schimbarea lui nu înseamnă nimic**
(aici a coborât; nu e un câștig de citit).

Pe scurt, fără verdict: N2 e puțin mai bun decât N1 la toate notele de text (română, cod, numere, fabule, europarl, EC-1 N1);
ambele sunt mult sub martorul S228 la cod, numere, europarl și la răspunsurile EC-1 (N2–N5). Fabulele lui N2 sunt singura notă de text sub martor.

## Durata pașilor
| pas | N1 | N2 |
|---|---|---|
| 1. cinci note + europarl (martori + examene, în paralel) | 2,1 min | 2,1 min |
| 2. EC-1 | 36,3 min (N1 104 s · N2 176 s · N3 116 s · N4 188 s · N5 1.585 s) | 33,2 min (N1 104 s · N2 159 s · N3 207 s · N4 174 s · N5 1.341 s) |

## Cele 20 de răspunsuri (aceeași sămânță ca la S250, `random.Random(2216)`)
Fișierele: `docs/conversatie/ec1/20_raspunsuri_S272_N1.md` și `docs/conversatie/ec1/20_raspunsuri_S272_N2.md`.

### N1 (0 corecte din 20 după nota automată)
| nr | id | întrebare | răspunsul modelului | nota automată |
|---|---|---|---|---|
| 1 | form_096 | Împărțim 84 mere egal în 12 coșuri. Câte mere sunt în fiecare coș? | 1 1 1 1 1 … (40 de „1”) | greșit |
| 2 | chat_168 | Mulțumesc frumos! | Nu-i așa? | greșit |
| 3 | chat_094 | Ce suprafață are North Bergen? | 1.1. | greșit |
| 4 | form_006 | Cât ar da 557 adunat la 243? | 1.000.000. | greșit |
| 5 | form_053 | 10 înmulțit cu 5 dă cât? | 10 înmulțit cu 5 dă cât? | greșit |
| 6 | chat_079 | Câți locuitori are Comuna Parchowo sau comuna Parchòwò? | Câți locuitori are Comuna Parchowo sau comuna Parchowo? | greșit |
| 7 | form_076 | Câte bănci sunt în 1 rânduri a câte 7 bănci? | Câte bănci sunt în 1 rând a câte 7 bănci? | greșit |
| 8 | form_029 | Care e rezultatul când micșorez 528 cu 366? | 1. | greșit |
| 9 | form_069 | Care e produsul numerelor 4 și 12? | Care e produsul numerelor 4 și 12? | greșit |
| 10 | chat_180 | Spune-mi ceva despre tine. | Da. | greșit |
| 11 | chat_128 | Ce profesie a avut Thomas Bayes? | A fost un om de știință care a studiat cu o mare atenție științele naturale. | greșit |
| 12 | chat_118 | Sambirano se află în ce regiune? | Nu. | greșit |
| 13 | chat_176 | Rămâi cu bine! | Nu, nu. | greșit |
| 14 | form_140 | Cum ești în dimineața asta? | Nu știu. | greșit |
| 15 | chat_190 | Mă poți ajuta cu ceva? | Da. | greșit |
| 16 | chat_071 | În ce an s-a stins din viață Robert de Cotte? | În ce an s-a stins din viață Robert de Cotte? | greșit |
| 17 | form_067 | Ce număr obții înmulțind 7 cu 7? | 7 | greșit |
| 18 | form_086 | Câte roți au 12 căruțe cu câte 11 roți fiecare? | Câte roți au 12 roți fiecare? | greșit |
| 19 | chat_198 | Cum o cheamă pe bunica mea? | Da. | greșit |
| 20 | form_146 | Mersi, m-ai ajutat! | Mersi, m-ai ajutat! | greșit |

### N2 (1 corect din 20 după nota automată)
| nr | id | întrebare | răspunsul modelului | nota automată |
|---|---|---|---|---|
| 1 | form_096 | Împărțim 84 mere egal în 12 coșuri. Câte mere sunt în fiecare coș? | Nu. | greșit |
| 2 | chat_168 | Mulțumesc frumos! | Nu, nu, nu, … (40 de „nu”) | greșit |
| 3 | chat_094 | Ce suprafață are North Bergen? | Este o suprafață de 1.000 km²? | greșit |
| 4 | form_006 | Cât ar da 557 adunat la 243? | 1.000.000 de euro. | greșit |
| 5 | form_053 | 10 înmulțit cu 5 dă cât? | 10 înmulțit cu 5 dă cât? | greșit |
| 6 | chat_079 | Câți locuitori are Comuna Parchowo sau comuna Parchòwò? | Câți locuitori are Comuna Parchowo sau comuna Parchowo? | greșit |
| 7 | form_076 | Câte bănci sunt în 1 rânduri a câte 7 bănci? | Câte bănci sunt în 2 rânduri a câte 7 bănci? | greșit |
| 8 | form_029 | Care e rezultatul când micșorez 528 cu 366? | Ce este unitatea de măsură a unității de măsură? | greșit |
| 9 | form_069 | Care e produsul numerelor 4 și 12? | În cazul în care răspunsul este 0, răspunsul este 1. | greșit |
| 10 | chat_180 | Spune-mi ceva despre tine. | Nu știu. | greșit |
| 11 | chat_128 | Ce profesie a avut Thomas Bayes? | Nu știu. | greșit |
| 12 | chat_118 | Sambirano se află în ce regiune? | Nu. | greșit |
| 13 | chat_176 | Rămâi cu bine! | Nu, nu, nu. | greșit |
| 14 | form_140 | Cum ești în dimineața asta? | Nu știu. | greșit |
| 15 | chat_190 | Mă poți ajuta cu ceva? | Nu. | greșit |
| 16 | chat_071 | În ce an s-a stins din viață Robert de Cotte? | Nu. | greșit |
| 17 | form_067 | Ce număr obții înmulțind 7 cu 7? | 7? | greșit |
| 18 | form_086 | Câte roți au 12 căruțe cu câte 11 roți fiecare? | Câte roți au 12 căruțe cu câte 12 roți fiecare? | greșit |
| 19 | chat_198 | Cum o cheamă pe bunica mea? | Nu știu. | corect |
| 20 | form_146 | Mersi, m-ai ajutat! | Nu, nu, nu, … (40 de „nu”) | greșit |

Ce se vede cu ochiul: ambele modele mai mult repetă întrebarea sau răspund „Da / Nu / Nu știu”; socotelile nu ies deloc.
Singurul răspuns cu conținut potrivit e N1 nr. 11 (Thomas Bayes — aproape, nota automată îl dă greșit). Coloana „e bine?” din fișiere e pentru Adrian.

## Testele
`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -q`: **1912 trec, 1 sărit** (9 min 27 s). Nu am atins cod în afara `lucru/`.

## Ce NU am atins
Placa (chatul S270 rămâne pornit), `kronos/`, `module/`, `config/`, `examen_bpb`, manifestul EC-1, paznicul, jurnalul, `unelte/`,
`punct.ck`, stick-ul, hub-ul. Nimic șters.

## Ce urmează
La supraveghetor: citirea cifrelor (fără verdict, sunt informative). R4 zero și RoGPT2 nu s-au făcut (nu acum, cum scrie sarcina).
De la Adrian nu aștept nimic pentru sarcina asta; dacă vrea, poate bifa coloana „e bine?” din cele două fișiere cu 20 de răspunsuri.
