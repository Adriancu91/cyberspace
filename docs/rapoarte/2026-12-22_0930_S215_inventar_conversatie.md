# S215: inventarul pentru conversația în română antrenată în OS (C-205, pasul 2), 22 dec 2026, 09:30

**Pe scurt:** gata. Documentul e `docs/integrare_kronos/C205_INVENTAR_CONVERSATIE.md`, cu patru părți: date, modele,
examen, mărimi. Totul e din ce era deja pe disc și în repo. Placa n-a fost atinsă; nimic descărcat, șters, antrenat sau
schimbat în cod. Nicio mărime aleasă.

## Ce s-a întâmplat la pornire

S215 a fost pusă `in_lucru` la 07:41 (commitul `a7c25aa`), dar rularea de atunci s-a oprit fără să scrie vreun fișier.
N-a rămas niciun document și niciun fișier netrimis. Am făcut-o de la capăt în rularea de la 09:16, doar pe procesor
(~15 min). Placa la început: 350 MB, 34 °C, liberă.

## Cifrele principale

1. **Date de conversație deja pe disc.** Cel mai mare set gata de folosit e `lucru/conversatie_chat6/antrenare.jsonl`:
   99.636.468 o, 166.475 de înregistrări, cu repetări. E setul liniei 24zcj / S131, care n-a rulat niciodată (pauza C-156).
   Mai sunt seturile din octombrie, din `date/conversatie/` (Qwen, Wikipedia RO CC BY-SA 4.0, „din text”, „nu știu”).
   Seturile generate de Qwen, cele din șabloane și toate cele din `lucru/conversatie_chat*` au **licență nenotată**.
   Dialoguri pe mai multe replici sunt puține: ~1.362.
2. **Modele.** Cel mai bun model de conversație e **#651** (24 × 768, 183,1 mil. parametri): română curat 1,0878, 4/20
   răspunsuri bune. Baza din OS e **#513** (12 × 768, 98,0 mil.). Modelele antrenate în OS (1.6, 1.7, S209, 1.9 pașii 2 și 3;
   cel mai bun: 1,2441) au învățat **doar text, fără conversație**. Notele lor din Windows (S213, S214) încă lipsesc:
   modelele sunt pe stick, dar nu în `cyber-test\kgr-din-os`.
   Am văzut o diferență de 9.216 parametri (= 12 × 768) între modelul din OS și #513; trebuie lămurită.
3. **Examen.** Există ~7 examene de conversație. Unul singur e fixat prin amprentă (R1, 500 de perechi, oprit implicit).
   Cel principal e notat de Qwen, deci de alt AI, și nu e reproductibil. Niciunul nu are dialog pe mai multe replici. Am
   scris 8 lucruri care ar lipsi pentru un examen scris dinainte (doar propunere).
4. **Mărimi pe placa din OS** (de la 92,6 ms pe pas, lot 6 × 128, noapte de 5 h):

| mărimea | parametri | încape azi? | ms pe pas (est.) | pași în 5 h |
|---|---:|---|---:|---:|
| #513 (12 × 768) | 98,0 mil. | da | 92,6 | ~194.400 |
| 16 × 768 | 126,4 mil. | nu (Cyber-GPU; eu: la limită, ~+662 MB) | ~119,6 | ~150.500 |
| 24 × 768 (= #651) | 183,1 mil. | nu (~+1.985 MB) | ~173,6 | ~103.700 |
| 32 × 1024 (×4) | 420,4 mil. | nu (~+6.614 MB) | ~396,6 | ~45.400 |

   Cum am socotit e scris în document (16 o/param pentru stare, activări estimate, viteza proporțională cu lucrul pe
   simbol). Cu momentele AdamW în bf16 și recalcularea activărilor (cod nou în OS), 16 × 768 ar încăpea, iar 24 × 768 ar fi
   la limită.

## Ce n-am putut face

- Calculul Cyber-GPU din hub (`integrare/cyber-gpu/C-205/`) nu l-am putut citi: `gh api` cere aprobarea unui om.
  Am folosit cifra din nota supraveghetorului (12 × 768 încape cu ~670 MiB liberi; 16 straturi nu). N-am putut verifica
  dacă cei 670 MiB sunt sub pragul de 7.000 MB sau sub 8.192 MiB.
- Câteva mărimi în octeți (`text/`, `text_v2/`, `auto_v1/`, `e2/`, `chat2`–`chat5`) n-au fost listate; numărul de
  înregistrări e scris.

## Testele

N-am schimbat cod: `git diff` e gol pe `kronos/`, `module/`, `unelte/`, `config/`, `teste/`, `teste_contracte/`. Ultima
schimbare de cod e din 14 dec (`bfca657`). Ultima suită rulată, cea de la S211 (21 dec), e verde: **1744 trec, 1 sărit,
0 picate**. N-am rulat-o din nou, după regula din sarcină.

## Ce urmează

- Supraveghetorul: planul C-205 pasul 2 (date, mărime, examen) pentru Adrian, pe baza documentului.
- Executantul: raportul de dimineață, apoi S213 / S214 când modelele ajung în `cyber-test\kgr-din-os`.
- De la Adrian: nimic acum. Mărimea și examenul i le propune supraveghetorul.
