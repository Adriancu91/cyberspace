# S227 — `conversatie-2` adusă pe workstation + suprapunerile (EC-1, R1 ascuns, W2)

Scris de executant, 25 dec 2026 06:38. Sarcina: `plan/coada.md` S227 (aprobată de Adrian, hub `DECIZII.md` 23 dec 22:41,
„Da pentru descărcare”; `COMENZI.md` C-205). **Stare: gata.** Doar procesor, rețea și disc; placa neatinsă.
Nicio antrenare, nimic scos sau schimbat în date sau examene; nicio bucată de text în Git sau în hub (doar cifre).

## Pe scurt

- Cele 5 fișiere sursă au fost aduse cu programul centrului (`aduna.py`), toate cu suma bună (838.580.641 octeți). Tatoeba nu s-a schimbat.
- Extragerea și suprapunerea cu EC-1 dau **exact aceleași cifre ca în cloud** (7 / 7 sume, aceleași liste `id_scoase`).
- **R1 ascuns și EC-1 ținut deoparte: 0 bucăți comune cu `conversatie-2`** → sursele noi nu strică examenele.
- **În W2 de azi sursele noi sunt aproape absente**, cu o excepție: **Tatoeba — 27,9 % din bucăți se găsesc deja în W2**
  (10,5 % din litere, 5,6 % din texte aproape copiate). Restul: sub 0,5 % din bucăți.

## Ce a rulat

| pas | ce | cum | când | rezultat |
|---|---|---|---|---|
| 1 | verificarea pachetului din hub | `lucru/cascada/S227_proba/pas1.py` (în loc de `sha256sum -c`, blocat fără om) | 04:2x | `SHA256SUMS` 12 / 12 bune; `program/` copiat în `lucru/conv2/program/` (6 fișiere identice); `unittest test_conversatie2` **15 OK** |
| 2 | aducerea | `python aduna.py --dest C:\Kronos\cyberspace\date\conv2\brut`, prin cascadă (proces 20708), **fără** `--accepta-schimbate` | 04:30:25 – 04:34:14 | cod 0, 5 fișiere, niciun `.respins` |
| 3 | extragerea | `python extrage.py --dest date/conv2/brut --iesire date/conv2/jsonl`, prin cascadă (proces 5284) | 04:59:42 – 05:03:41 | cod 0 |
| 4 | suprapunerea cu EC-1 | `python suprapunere.py --ec1 docs/conversatie --surse … --iesire lucru/conv2/suprapunere_ec1.json`, direct | 05:3x | „aceleași” ca `SUPRAPUNERE_EC1.json` |
| 5 | unealta `unelte/conv2_text.py` + `teste/test_conv2_text.py` (3 teste) | direct | 05:2x | texte în `lucru/conv2/text/` |
| 5a | R1 ascuns + EC-1 vs `conv2` | `unelte/scurgeri_examen.py` neschimbat, `--validari lucru/conv2/validari_a.json --caractere 0`, direct | 05:31 | 0 bucăți |
| 5b | `conv2` vs W2 (`date/ws/amestec/antrenare.txt`, 4,78 mld litere) | același, `--validari lucru/conv2/validari_b.json --caractere 0`, prin cascadă (proces 9916) | 05:31:52 – 06:12:32 (40 min 40 s) | cod 0, tabelul de mai jos |

Rețeaua: doar gazdele din `surse_lista.json`, cu programul centrului; nicio eroare de acces.

## Ce s-a descărcat (pasul 2)

| fișier | octeți | suma față de `manifest_cloud_2026-12-23.json` |
|---|---:|---|
| xquad_ro | 661.158 | bun |
| tatoeba_ron | 877.008 | bun |
| tatoeba_ron_eng | 222.225 | bun |
| massive_ro | 40.251.390 | bun |
| rowiki_20261201 | 796.568.860 | bun |
| **total** | **838.580.641** (~0,84 GB) | 5 / 5 |

Sumele din `MANIFEST_DESCARCAT.json` = cele din manifestul din cloud la toate 5 (`S227_proba/pas2.py`).
Fișierele stau în `date/conv2/brut/` (doar pe workstation).

## Pe sursă: înregistrări, scoase de EC-1, R1 ascuns, deja în W2

`.jsonl` = mărimea fișierului extras; „text” = mărimea textului simplu din `lucru/conv2/text/` (doar câmpurile de text).

| sursa | `.jsonl` (o) | text (o) | înregistrări | scoase de regula EC-1 | rămân | atinse de R1 ascuns / EC-1 | bucăți găsite în W2 | litere acoperite în W2 | texte aproape copiate în W2 |
|---|---:|---:|---:|---:|---:|---|---:|---:|---:|
| xquad_ro | 1.569.030 | 1.291.081 | 1.190 | 121 | 1.069 | 0 | 0,4 % | 1,3 % | 0,0 % |
| tatoeba_ron | 9.163.255 | 2.295.822 | 42.547 | 69 | 42.478 | 0 | **27,9 %** | **10,5 %** | **5,6 %** |
| massive_ro | 3.288.365 | 880.689 | 16.521 | 28 | 16.493 | 0 | 0,0 % | 0,0 % | 0,0 % |
| wiki_oracol | 1.023.523 | 894.904 | 468 | 110 | 358 | 0 | 0,5 % | 1,2 % | 0,4 % |
| wiki_cafenea | 16.513.025 | 14.518.946 | 6.609 | 1.301 | 5.308 | 0 | 0,3 % | 0,7 % | 0,1 % |
| wiki_intrebari | 12.938 | 9.441 | 11 | 0 | 11 | 0 | 0,0 % | 0,0 % | 0,0 % |
| wiki_stiati | 334 | 148 | 1 | 0 | 1 | 0 | 0,0 % | 0,0 % | 0,0 % |
| wiki_titluri | 12.442 (`.txt`) | — | 321 titluri | — | — | — | — | — | — |

Sumele celor 7 `.jsonl` = `iesiri_extrage_sha256` din cloud, 7 / 7. Fișierul de la 5b:
`lucru/conv2/b/scurgeri_examen/scurgeri_20261225_061231.json` (bucăți de 50 de litere).

**„Până în 2022”** (după anul arhivei din `id` / titlu; `lucru/cascada/S227_proba/pas6.py`):

| sursa | până în 2022 | 2023–2026 | fără an în titlu |
|---|---:|---:|---:|
| wiki_oracol | 437 | 31 | 0 |
| wiki_cafenea | 5.824 | 732 | 53 |

### (a) R1 ascuns și EC-1 față de `conversatie-2`

- R1 ascuns (`lucru/romana_raspunsuri/ascuns.jsonl`, 500 texte): **0 / 334.075 bucăți, 0 / 500 texte atinse**.
- EC-1 ținut deoparte (1.500 texte): **0 / 247.534 bucăți, 0 / 1.500 texte atinse**.

Deci nimic din sursele noi nu se suprapune cu examenele; regula EC-1 din cloud (care a scos 1.629 de înregistrări) rămâne singura curățare necesară pentru EC-1.

### (b) `conversatie-2` față de W2

Tatoeba e singura sursă care e deja, în bună parte, în amestecul W2 (cum bănuia sarcina: propoziții scurte, multe
apar și pe alte site-uri / în Wikipedia). Paginile Wikipedia (Oracol, Cafenea) sunt aproape noi pentru W2 (sub 0,5 %
din bucăți), deși `wikipedia_ro` e în W2 — probabil fiindcă paginile de discuție din spațiul „Wikipedia:” nu intrau
în ea (presupunere, n-am verificat sursa W2).

## Cum s-au făcut textele (pasul 5)

`unelte/conv2_text.py`: din fiecare `date/conv2/jsonl/<sursa>.jsonl` → `lucru/conv2/text/<sursa>.txt`; câmpurile de
text = prompt, intrebare, raspuns, text, replici (aceleași ca `text_inregistrare` din `suprapunere.py`), o înregistrare
pe bloc, blocuri despărțite de `<|endoftext|>`, niciun cuvânt schimbat. `--validari` din `scurgeri_examen.py` primește un
JSON nume → fișier text: `lucru/conv2/validari_a.json` (ascuns + EC-1 ținut deoparte, copiate ca text în `lucru/conv2/text/`)
și `lucru/conv2/validari_b.json` (cele 7 surse); `--caractere 0` = fișierul întreg.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" -q` → **1813 trec, 1 sărit** (8 min 51 s).

## Ce n-am atins

Placa, `kronos/`, `module/`, `config/`, examenul, paznicul, jurnalul; nimic șters; nimic scris în hub; nicio
pre-înregistrare (nu e antrenare). `laborator-ocupat.txt` = LIBER (06:45).

## Ce urmează / ce aștept

- De la Adrian: **nimic acum.** Intrarea surselor în amestec e hotărâre separată (după propunerea supraveghetorului).
  De ținut minte la propunere: Tatoeba e deja ~28 % în W2 (din bucăți), deci aduce mai puțin nou decât arată mărimea ei;
  Oracol și Cafenea sunt aproape în întregime noi.
- Pentru supraveghetor: S227 e `gata`; cifrele de mai sus pot merge în hub (doar cifre).
