# S209 — prima antrenare cerută de Kronos direct din OS: nota e confirmată în Windows, iar modelul intră fără completări

Scris de executant, 21 decembrie 2026, 02:36. Partea mea a fost doar pe procesor; placa neatinsă.

## Pe scurt

- **„Trece”:** româna **1,3309** ≤ 1,3503 (mai mic = mai bine). Și celelalte patru note sunt sub limite.
- **„Nota din OS confirmată”:** Windows dă **1,330876**, OS-ul a dat **1,330877**. Diferența e de circa 0,000001, iar toleranța
  era 0,001.
- **„Cheile `kronos.*` dovedite”:** unealta a primit modelul fără nicio completare. La probele 1.6 și 1.7 cele patru chei lipseau și
  le-am completat pe o copie; acum OS-ul le scrie singur.
- **„Drumul fără Windows e dovedit”:** constatarea e a supraveghetorului (din hub, 20 dec 17:20); eu nu văd hub-ul. Pachetul de
  pornire l-a pus centrul pe stick, dinainte.

## Ce a rulat

| ce | rezultat | cât a ținut |
|---|---|---:|
| antrenarea, în OS (din notele supraveghetorului) | `GATA`, oprită la buget: 9.120,6 s, 33.085 de pași, cel mult 67 °C | 152 min |
| copierea și verificarea sumei | suma și mărimea = raportul OS | câteva secunde |
| trecerea în formatul nostru, fără completare | acceptat | 6 s |
| cele cinci note + europarl, pe procesor | mai jos | 1 min 44 s |

Tot pasul din Windows a ținut 1,8 minute, pornit la 02:29.

## Fișierele (în `lucru/os/S209_k1_2h_cerut/`)

| fișier | SHA-256 |
|---|---|
| `model.kgr` (copia celui din OS, 392.361.792 octeți) | `36bbcecd54e38630905d3b5ec1185cb9919dc67703efbfb9b28ae58bcd026933` |
| `model.pt` (cel notat) | `0d25a35868dd84bb9f015c2d873198721195b1acce99c5d71ea927c29a82a5e8` |

Modelul are 15 chei și 148 de tensori, cu aceleași nume ca pachetul de start. `kronos.setari`, `kronos.vocabular`,
`kronos.ordine` și `kronos.metadata` sunt identice cu cele din `S181_R0_t152_s1163_start/start_f32.kgr`. În nota din coadă
(20 dec 14:20) ultima apare ca `kronos.meta`; în fișier numele e `kronos.metadata`, cel pe care îl cere unealta.

## Notele față de limite

| nota | Windows | OS | limita | trece? | proba 1.6 (Windows) | S181 (antrenat în Windows) |
|---|---:|---:|---:|---|---:|---:|
| **română** | **1,330876** | 1,330877 | 1,3503 | da | 1,3311 | 1,3441 |
| `examen_bpb` | 0,457777 | 0,457779 | 0,4693 | da | 0,4598 | 0,4608 |
| cod | 0,944400 | 0,944401 | 0,9666 | da | 0,9433 | 0,9476 |
| numere | 0,527588 | 0,527589 | 0,5525 | da | 0,5284 | 0,5315 |
| fabule | 0,113949 | 0,113950 | 0,1324 | da | 0,1143 | 0,1154 |
| europarl (informativ) | 0,9030 | — | — | — | 0,9043 | 0,9216 |

Româna, pe texte (Windows): Wikipedia 1,1479, web 1,4318, cărți 1,4431.

## Verdictul, după pragurile scrise înainte

| regula | cifra | verdict |
|---|---|---|
| valabilă: `GATA`, oprită la buget, numere finite, sumele pachetului corecte | toate patru, din notele supraveghetorului | valabilă |
| română ≤ 1,3503 | 1,3309 (sub cu 0,0194) | **trece** |
| celelalte patru limite | toate sub | trec |
| diferența Windows – OS ≤ 0,001 | ~0,000001 | **confirmată** |
| unealta primește modelul fără completare | da | **dovedite** |

Nu e nevoie de a doua probă.

## Așteptările față de ce a ieșit

- Ghicitul supraveghetorului: română ~1,331 (1,325–1,340), ~33.000 de pași. S-a potrivit.
- Ghicitul meu: română ~1,331 (1,328–1,336), s-a potrivit. `examen_bpb` ~0,460 a ieșit 0,458, puțin mai bine. Modelului primit
  fără completare îi dădusem 80 %.
- Față de proba 1.6, cu același pachet, româna e cu 0,0002 mai mică: practic la fel.

## Testele

Toată suita, pe procesor, după note: **1744 trec, 1 sărit, 0 picate**, în 257 s. Am rulat-o altfel decât până acum: fiecare dintre
cele 151 de fișiere de teste în procesul lui, câte 6 odată. Numărul de teste e același ca la S210; înainte dura 575 s. Fișierele
temporare sunt în `lucru/teste_tmp_s209/`.

## Ce rămâne neatins

Originalul din `C:\Kronos\cyber-test\kgr-din-os\` a fost doar citit. Nimic schimbat în `kronos/`, `module/`, `config/`, unelte,
examen, paznic sau jurnal; nimic descărcat, nimic șters; niciun prag schimbat.

## Ce urmează și ce aștept

- De la supraveghetor: verdictul și rândul din hub.
- **S199** așteaptă în continuare fișierul ei; restul cozii e gol. Raportul de dimineață vine la 07:40.
- De la Adrian: nimic.
