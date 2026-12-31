# S260 partea (a): simbolurile liniei noi pe sursă (cu pasul 0b, copia textului pe C:)

Executantul, 31 dec 2026, 03:13. Rulare fără om, cerută prin „SEMNAL S260 partea (a)” (supraveghetorul, 31 dec 02:15).
Doar procesor, fără rețea, placa neatinsă. Nimic șters, nimic scris pe D: (stick-ul), nimic în hub.
Partea (b), pachetul, **NU** a pornit: are semnalul ei.

## Pe scurt

- **Pasul 0b:** am copiat textul pe C:, iar copia are **50 / 50 sume egale**. Dosarul e `C:\Kronos\biblioteca\linia_noua_20261230\`. Locul liber pe C: a scăzut de la 98,55 la 97,61 GiB. Pe D: n-am atins nimic, iar arhiva din Descărcări a rămas.
- **(a):** am tăiat 32 de surse de învățare și cele 4 fișiere de măsurare (ținute separat), toate cu cod 0, în 9 min (03:03–03:12).
- **U = 482.623.688 simboluri de învățare (~0,48 mld.)**, **sub cât aștepta supraveghetorul (~0,63–0,70 mld. cu partea C)**. Am verificat textul: e întreg. Documentele și cuvintele sunt exact cele de la S259, deci diferența vine din estimare (vezi mai jos). Nu era scris niciun prag pentru U, așa că asta nu oprește sarcina. Îl semnalez supraveghetorului pentru rețeta de la (b).
- Simbolurile de măsurare (DOAR-PENTRU-MASURARE): **11.294**, în `lucru/bucati/linia_noua_masurare/`, separat de amestec.
- Toate cele 36 de șiruri trec `unelte/date_bucati.py verifica`: suma fiecărei bucăți și suma șirului întreg sunt OK.
- Teste: **1856 trec, 1 sărit, 0 picate**.

## Pasul 0b: copia pe C:

| ce | cifra |
|---|---|
| loc liber pe C: înainte / după copiere | 98,55 / 97,61 GiB |
| fișiere copiate | toate (aceleași nume ca pe D:) |
| sumele din `SOSIRE.tsv` (sha256 + octeți) față de copia de pe C: | **50 / 50 egale**, 0 recopiate |
| `CAI.tsv`, `PLECARE.tsv`, `SOSIRE.tsv`, `ATRIBUIRI.md` | egale la octet cu cele de pe D: |
| durata copierii | 4,7 s |

Scriptul: `lucru/cascada/S260/copie_0b.py`, iar jurnalul lui e `lucru/cascada/S260/s260_0b.json`. Scriptul refuză să ruleze a doua oară.
De aici înainte textul se citește din copia de pe C:. `amestec_lista.tsv` și `surse_zero.json` au rămas neschimbate.

## (a) Cum am tăiat

- **Tokenizerul:** `date/ws/bpe_16384.json`, același ca la W2, cu sha256 `2fcb9937a02ae3fb23723399d8fb2fdbecad96b697e0c626109d53232974b546`. Are 16.384 de simboluri, iar singurul special e `<|endoftext|>`.
- **Intrările:** `amestec_lista.tsv` (sha256 `d22bae652773a92b8607c079d9be085ead82b61f8221fc4d0ef2f7aea4f2c47f`) și
  `de_scos.tsv` (sha256 `ca9e7f36664fae7f766bb1cc314c7cb7700c68ce3b99b8c91002e1ea395fff31`, 9.676 de documente). Ambele sunt exact cele de la S259.
- **Textul fiecărei surse:** documentele fără cele din `de_scos.tsv`, numărate pe rând exact ca la S259:
  - la `.jsonl`, după numărul rândului (câmpul `text`, iar la Taskmaster-1 și MultiWOZ rostirile);
  - la Wikipedia W2, după bucata dintre despărțitori.
- **Formatul**, ca la W2: documentul, apoi `\n<|endoftext|>\n`. Am verificat W2 înainte: între documente are `\n<|endoftext|>\n` și se termină cu despărțitorul. La Wikipedia W2 am lipit bucățile rămase cu despărțitorul, exact ca în `filtrat/` de la S259.
- **Verificări pe drum:** fiecare număr de document din `de_scos.tsv` a fost găsit în sursa lui, iar la `.jsonl` fiecare `id` s-a potrivit. Nepotriviri: 0. Documente goale sărite: 0.
- **Tăierea în bucăți:** am folosit `unelte/bucati_din_text.py` (funcția `scrie`, neschimbată), cu bucăți de 50.000.000 de simboluri, în formatul `lucru/bucati/…` de la W2 (`index.json`, `bucata_*.bin`, int16).
- **Unde stau:** sursele de învățare în `lucru/bucati/linia_noua/<raft>/` (la rafturile cu nume din două cuvinte, `programare-en/python-p3/` etc.), iar cele de măsurare în `lucru/bucati/linia_noua_masurare/<raft>/`.
- **Lanțul:** `lucru/cascada/S260/s260a.py`, pornit prin `cascada.py porneste S260` (procesul 7612). Jurnalul e `lucru/linia_noua/s260a.json` (sha256 `6889d681…0c28`).
- **Proba de dinainte:** am rulat întâi doar legi-istorice și o măsurare, în `lucru/cascada/S260/proba2/`. Prima probă (`proba/`) a picat din vina mea: rândul de final „50 / 50 egale” din `SOSIRE.tsv` nu e un rând de tabel. Am reparat scriptul înainte de rularea adevărată.
- **Resurse:** RAM de vârf 6.289 MB (Wikipedia W2 citită întreagă). Placa n-a fost folosită.
- **Ce am lăsat pe C::** bucățile (922 MB) și textele de lucru (`lucru/linia_noua/text_simboluri/`, 1,65 GB, din care se poate reface orice bucată). Nu le-am șters. Locul liber pe C: a scăzut de la 97,61 la 94,96 GiB.

## (a) Cifrele pe sursă (învățare)

| raft | doc. păstrate | doc. scoase | goale | cuvinte păstrate | simboluri | bucăți | verifica | sha256_tot |
|---|---:|---:|---:|---:|---:|---:|---|---|
| wikisource-ro | 8.893 | 9 | 0 | 15.494.375 | 29.557.381 | 1 | OK | `7f40aaec6daf4081…` |
| dgt-acquis | 14.809 | 627 | 0 | 20.635.440 | 38.192.585 | 1 | OK | `25ccdba9a63cbf58…` |
| legi-istorice | 26 | 1 | 0 | 61.411 | 115.060 | 1 | OK | `5518aa157c012184…` |
| wikivoyage-ro | 241 | 0 | 0 | 107.382 | 227.018 | 1 | OK | `dc43f25de4602890…` |
| proverbe-ro | 1.145 | 0 | 0 | 7.935 | 17.668 | 1 | OK | `f630126dc3da1348…` |
| alecsandri-1866 | 189 | 0 | 0 | 38.902 | 90.659 | 1 | OK | `d7e6873c4291d18f…` |
| europarl-ro | 787 | 451 | 0 | 3.508.057 | 5.623.097 | 1 | OK | `76f292a3469fa2ee…` |
| curia-ro | 1.469 | 51 | 0 | 11.372.707 | 19.874.560 | 1 | OK | `4fdcafeb54d19d69…` |
| dgt-tm-2012 | 1.661 | 100 | 0 | 4.075.697 | 7.538.164 | 1 | OK | `027992d6a12ecdbf…` |
| adrian-carti | 18 | 0 | 0 | 8.734 | 15.335 | 1 | OK | `1c0863e9b68b2f09…` |
| adrian-chatgpt | 1.029 | 0 | 0 | 31.185 | 52.052 | 1 | OK | `d0efb3e2f4a7a3ff…` |
| adrian-claude | 1.306 | 0 | 0 | 38.814 | 61.030 | 1 | OK | `7c4f214eb15a51f1…` |
| adrian-claude-canale | 127 | 0 | 0 | 4.593 | 7.071 | 1 | OK | `b8c0915f9e351e1a…` |
| taskmaster-1 | 4.295 | 0 | 0 | 769.903 | 1.269.475 | 1 | OK | `c0d976b1c87a5006…` |
| multiwoz-2.0 | 7.473 | 0 | 0 | 1.362.213 | 2.161.397 | 1 | OK | `973294878c08bdda…` |
| programare-en python-p3 | 409 | 0 | 0 | 1.261.113 | 2.529.340 | 1 | OK | `b027cd54bd8d8b97…` |
| programare-en sicp | 30 | 0 | 0 | 177.929 | 320.251 | 1 | OK | `2792db5a8dc248a2…` |
| programare-en go | 263 | 0 | 0 | 427.099 | 761.896 | 1 | OK | `bbc6def509d8810d…` |
| programare-en rust-book | 91 | 0 | 0 | 176.796 | 315.029 | 1 | OK | `cfada92e1d1723a3…` |
| programare-en rust-reference | 82 | 0 | 0 | 85.020 | 164.293 | 1 | OK | `573850fbd9fe2082…` |
| programare-en rust-nomicon | 51 | 0 | 0 | 43.336 | 84.622 | 1 | OK | `72136cb98f811e4e…` |
| programare-en rust-by-example | 182 | 0 | 0 | 48.319 | 107.603 | 1 | OK | `999f6544459a4e9f…` |
| programare-en postgresql | 684 | 0 | 0 | 811.829 | 1.530.633 | 1 | OK | `f19ad734c137b8fc…` |
| ratiune-en g13n | 33 | 0 | 0 | 2.517.085 | 4.049.188 | 1 | OK | `92e6783b65fe3fe1…` |
| ratiune-en boole-legi | 1 | 0 | 0 | 135.663 | 274.324 | 1 | OK | `8f3870da49e38940…` |
| ratiune-en boole-mal | 1 | 0 | 0 | 23.752 | 51.401 | 1 | OK | `0aaa9aa4d78b494f…` |
| ratiune-en rouse-ball | 1 | 0 | 0 | 122.995 | 218.830 | 1 | OK | `d74228010847fe9e…` |
| ratiune-en forallx | 7 | 0 | 0 | 41.183 | 80.985 | 1 | OK | `c2fbb30d84136761…` |
| gutenberg-t6t7 | 1.287 | 0 | 0 | 83.384.904 | 146.469.749 | 3 | OK | `b542338d95f5d23e…` |
| manuale-en M1 | 37 | 0 | 0 | 246.775 | 420.404 | 1 | OK | `f4d58cbef9df32a0…` |
| manuale-en M2 | 1 | 0 | 0 | 638.173 | 1.135.818 | 1 | OK | `d80f1f41b0f47fd0…` |
| wikipedia-ro-w2 | 268.920 | 8.437 | 0 | 104.409.270 | 219.306.770 | 5 | OK | `fd9cd9c572f2339a…` |
| **total (U)** | **315.548** | **9.676** | 0 | **252.068.589** | **482.623.688** | | | |

Pe parte: **A 101.236.192**, **B 135.488**, **C 161.945.238**, **W2 (Wikipedia RO) 219.306.770** simboluri.
Sumele întregi (sha256_tot și sha256-ul fiecărui `index.json`) stau în `lucru/linia_noua/s260a.json`.

### Măsurarea (DOAR-PENTRU-MASURARE, separat, nu intră în amestec)

| raft | doc. | cuvinte | simboluri | verifica | sha256_tot |
|---|---:|---:|---:|---|---|
| adrian-carti | 2 | 1.370 | 2.423 | OK | `56895da5e3b355bc…` |
| adrian-chatgpt | 12 | 331 | 541 | OK | `ca24608571634def…` |
| adrian-claude | 161 | 4.513 | 7.255 | OK | `70877e0ac5effda9…` |
| adrian-claude-canale | 19 | 682 | 1.075 | OK | `6a2ce69efb90ec09…` |
| **total** | 194 | 6.896 | **11.294** | | |

Partea B (textul lui Adrian) apare aici doar ca numere și sume, fără niciun rând din ea.

## De ce U e sub așteptare (0,48 față de ~0,63–0,70 mld.)

- **Textul e întreg.** Documentele păstrate + scoase dau exact cifrele de la S259: A 29.220 + 1.239 = 30.459, B 2.480, C 14.928. La Wikipedia W2, 268.920 + 8.437 = 277.357; S259 a numărat 277.358, fiindcă a pus la socoteală și bucata goală de după ultimul despărțitor. Cuvintele păstrate, 252.068.589, sunt exact 264.774.682 − 12.706.093 (cifrele S259).
- **Simboluri pe cuvânt:** 482,6 mil. / 252,1 mil. = **1,91**. Textele de lucru au 1,65 GB, adică 3,43 octeți pe simbol, aproape ca W2 (3,34 în măsurarea de azi). Ca să iasă 0,63–0,70 mld. ar fi trebuit 2,5–2,8 simboluri pe cuvânt, cât n-are tokenizerul acesta pe textele noastre.
- **Concluzia:** estimarea era prea mare, nu lipsește text. **Rețeta de la (b)** (trecerile pe sursă, pașii) trebuie socotită pe **U = 482.623.688**.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" -q` dă **1856 trec, 1 sărit, 0 picate** (548 s).
N-am schimbat nimic în repo în afară de coadă și raport. Scripturile mele stau în `lucru/`, care nu intră în git.

## Ce n-am făcut (după cum cerea sarcina)

- N-am făcut partea (b): nici pachetul, nici `amestec_linia_noua.py`, nici setul deoparte.
- N-am atins placa și n-am pornit nicio antrenare.
- N-am atins `kronos/`, `module/`, `config/`, examenele, paznicul sau jurnalul.
- N-am schimbat nicio unealtă.
- N-am șters nimic: nici de pe D:, nici arhiva, nici textele de lucru.
- N-am scris nimic pe stick sau în hub.
- N-am atins `punct.ck`, `--help` și `.gitignore`.

## Ce aștept

- **De la supraveghetor:** să verifice (a) și să scrie rețeta (b) (`reteta_linia_noua.json`) pe U = 482.623.688, apoi „SEMNAL S260 partea (b)”.
- **De la Adrian:** nimic acum. De știut: după 0b, textul liniei noi există de două ori, pe C: și pe stick. Arhiva `mutare-20261230.tar` din Descărcări (0,94 GiB) a devenit ștergibilă, după corectura supraveghetorului de la S262. Se șterge doar cu „da”-ul tău, prin centru.

Laboratorul: `laborator-ocupat.txt` = LIBER (03:12, scris de lanț la final).
