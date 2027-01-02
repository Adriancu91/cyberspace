# Noaptea 3: ponderile pe hârtie (mai puțin parlament) — NU e rețetă, NU e aprobată

*Scris de supraveghetor, 2 ian 2027, 11:15, din tabelul S274 (`docs/rapoarte/2027-01-02_0925_S274_semne_discurs.md`, pasul 2).
Cerut de Adrian prin C-220 (nota centrului 2 ian 05:52: „Kronos propune și ponderile nopții 3: mai puține discursuri de
parlament”). Pornirea nopții 3 cere „da”-ul lui Adrian; rețeta adevărată (JSON, sume, pre-înregistrare) vine abia după el.*

## 1. Ce spune tabelul S274

- Adresările de discurs („domnule președinte”, „doamnelor și domnilor” …) vin **97 %** din `europarl-ro` (4.416 din 4.543),
  deși raftul e doar **1,08 %** din ferestrele nopții 2 (31.997 din 2.971.656).
- `dgt-acquis`, `curia-ro`, `dgt-tm-2012` dau mult „consiliul” / „statele membre” = limbaj de lege europeană, nu discurs.
  Împreună cu europarl, dreptul UE e **9,46 %** din ferestrele nopții 2 (281.055).
- La 22 de întrebări puse modelului nopții 2: 5 încep cu „… strategie a Parlamentului European”, iar 16 din 22 încep cu
  același tipar („Media această …”, „Tot această …”).

**Concluzia mea, spusă deschis:** europarl e prea mic (1 %) ca să fie singura cauză. Modelul cade pe discurs fiindcă, în tot
ce a citit în română, doar discursurile au forma „cineva vorbește cuiva”. Tăierea parlamentului ajută, dar **leacul adevărat
sunt perechile** întrebare–răspuns (chat-kronos + `perechi-ro` ale bibliotecii). Fără ele, noaptea 3 doar cu ponderi noi ar
aduce puțin.

## 2. Propunerea (varianta A, a mea)

Același model 16 × 768, pornit din modelul nopții 2; aceleași rafturi ca noaptea 2, cu schimbările de mai jos. Tot restul
rămâne ca la noaptea 2 (treceri, ceas, rata), până la rețeta adevărată.

| raft | treceri N2 | treceri N3 (A) | ferestre N2 | ferestre N3 (SOCOTIT) | semne văzute N2 → N3 |
|---|---:|---:|---:|---:|---:|
| europarl-ro | 3 | **1** | 31.997 (1,08 %) | ~10.670 (0,36 %) | 52.988 → ~17.660 |
| dgt-acquis | 2 | **1** | 145.064 (4,88 %) | ~72.530 (2,44 %) | 177.424 → ~88.710 |
| curia-ro | 2 | **1** | 75.409 (2,54 %) | ~37.700 (1,27 %) | 40.699 → ~20.350 |
| dgt-tm-2012 | 2 | **1** | 28.585 (0,96 %) | ~14.290 (0,48 %) | 25.697 → ~12.850 |
| **dreptul UE, tot** | | | **281.055 (9,46 %)** | **~135.200 (4,55 %)** | semnele văzute, pe toată noaptea: 404.369 → ~247.100 (−39 %) |

- Se eliberează **~145.900 de ferestre (~4,9 %)**. Le iau, în ordinea asta:
  1. **chat-kronos** (perechile cu răspunsul scris de Adrian, fișierul `-date` de la S273: azi 13 schimburi): profil `apasat`,
     **8 treceri** (ca textul lui Adrian) — sunt puține, deci aproape nimic din ferestre;
  2. **perechi-ro** (biblioteca, §1–§6 din `biblioteca/retete/perechi-ro/PROPUNERE.md`), doar felurile care au trecut proba de
     30 și „da”-ul lui Adrian: **4 treceri**. SOCOTIT: ~1,5–2,5 mil. de cuvinte de definiții → ~5.000–8.000 de ferestre pe
     trecere → ~20.000–32.000 de ferestre (~0,7–1,1 %);
  3. **WhatsApp-ul lui Adrian** (`prieteni-whatsapp`, după proba cititorului pe TUF) și **cărțile lui**: `apasat`, 8 treceri;
  4. restul îl umple, ca acum, Wikipedia W2 (umplerea).
- Româna crește ușor peste ~69 %; engleza rămâne ~21 %.

**Varianta B (mai tăios):** `europarl-ro` **0 treceri** (scos de tot), celelalte trei rafturi de drept ca la A. Se pierd și
cele ~10.700 de ferestre de română vorbită din parlament; nu o aleg eu, pentru că atunci modelul nu mai vede deloc forma „cineva
vorbește cuiva” până nu sunt gata perechile.

## 3. Ce NU schimb pe hârtie

- Nicio linie nouă, nicio mărime nouă, niciun tokenizer nou.
- Nicio sursă nouă descărcată: tot ce e mai sus e deja la noi sau vine de la bibliotecă, cu proba lui Adrian.
- Perechile trec întâi prin filtrul Kronos față de examene (să nu fie în ele întrebări din CM-1 / EC-1).

## 4. Pentru numărătorile viitoare

- La semnele de discurs adaug **„dle președinte”** și **„dnă președintă”** (prescurtările pe care modelul le scrie des; S274 nu
  le-a putut număra). Cifrele S274 pe răspunsuri sunt deci un minim.
