# Raportul de dimineață — sâmbătă, 2 ianuarie 2027, 06:45

Scris de sarcina „Kronos raport dimineata”, fără om de față. Doar am citit, am rulat testele și am închis cele două
pre-înregistrări; n-am pornit nimic pe placă și n-am schimbat cod.

## Pe scurt

- **Noaptea a mers curat.** Pe placă n-a fost antrenare: noaptea 2 (pe OS) se terminase aseară la 22:17. Azi-noapte au rulat
  doar lucruri pe procesor: copia modelului nopții 2 pe laptop (S269), chatul cu Kronos pe stație (S270), notele celor două
  nopți (S271) și restul notelor (S272). Toate cu **cod 0** (adică s-au terminat fără eroare).
- **Verdictele (după regulile scrise dinainte):**
  - **Noaptea 1 față de Kronos cel vechi: NU CREȘTE** — nota principală 1,387 față de 1,373 (mai mic = mai bine; e cu ~1 % mai rău).
  - **Noaptea 2 față de noaptea 1: PARȚIAL** — a scăzut cu 2,6 % (la 1,351), dar „crește” cerea cel puțin 3 %.
  - Româna e păzită la amândouă (1,106 și 1,042, sub pragul 1,124); nu a învățat textul pe de rost.
- **Chatul rămâne pe modelul nopții 2**, pe portul **8788**.
- **Testele: 1912 trec, 1 sărit, 0 picate.**
- **Ce aștept de la tine:** nimic urgent. Când vrei: (1) „da” pentru noaptea 3 (după text nou), (2) portul chatului,
  (3) dacă ai chef, bifează coloana „e bine?” la cele 20 de răspunsuri de mai jos.

## Ce a rulat de aseară până acum

| ora | ce | cum s-a terminat |
|---|---|---|
| 1 ian, până la 22:17 | **Noaptea 2** a liniei noi, în OS (centrul): 123.819 pași, pornită din modelul nopții 1 | oprită singură la capătul timpului, fără erori |
| 23:49 → 23:55 | **S269** — modelul nopții 2 copiat de pe stick pe C: și pe laptopul TUF | gata, cod 0 |
| 23:55 → 00:16 | **S270** — chatul cu Kronos (modelul nopții 2) pornit pe stație, port 8788 | gata; chatul merge și acum |
| 00:29 → 01:38 | **S271** — notele principale ale nopților 1 și 2 (doar procesor) | gata, cod 0 |
| 02:30 → 03:44 | **S272** — restul notelor (examenul de conversație EC-1, europarl etc.), doar procesor | gata, cod 0 (73,8 min) |
| 02:15, 05:15 | supraveghetorul a verificat S271 și S272 | verdictele scrise; nicio sarcină nouă |
| 06:29 | ultima trecere a executantului | nimic aprobat de făcut |

**Placa acum (06:43):** 1.656 MB folosiți din 8.192, 33 °C, 0 % lucru — e doar chatul, care stă și așteaptă întrebări.

**Jurnalul Kronos** (`lucru/jurnal/experimente.jsonl`): nicio intrare nouă (ultima e #748, din 20 nov) — normal, fiindcă
antrenarea a rulat în OS, nu în Kronos. **CONTINUUM** (observatorul): nemișcat din 8 octombrie (ciclul 155), tot în repaus.

Alte jurnale: `paznic_procese.log` a repornit pagina veche de pe 8787 la 22:28 și 23:57 (de aceea chatul nou stă pe 8788);
`noapte_conversatie.log` e vechi (19 oct), azi-noapte n-a rulat „noaptea de conversație” clasică.

## Noaptea 2, pe scurt (raportul OS `D:\raport\ciclu-auto-20270101-2215.txt`)

- 123.819 pași din 126.500 plănuiți, „oprită la bugetul rețetei” (ceasul de 12 ore s-a terminat; era așteptat ~123.950).
- Greșeala medie pe text („pierderea”, mai mic = mai bine): de la 6,889 la început la **2,133** la sfârșit (noaptea 1 ajunsese la 2,263).
- A pornit chiar din modelul nopții 1 (suma fișierului de start se potrivește); primul rând scris pe text: 2,142 (regula cerea 2–3).
- Nicio refacere de pas, niciun pas sărit, nicio oprire de pază.

## Cifrele (mai mic = mai bine, în afară de EC-1 N2–N5)

**Notele care decid (S271):**

| notă | Kronos vechi (martor) | noaptea 1 | noaptea 2 | pragul |
|---|---|---|---|---|
| conversație CM-D (principala) | 1,373410 | **1,387232** | **1,351329** | N1: „crește” ≤ 1,332208, „nu crește” ≥ 1,373410 · N2: raport față de N1 ≤ 0,97 |
| paza română (Wikipedia + cărți) | — | 1,106292 | 1,041753 | ≤ 1,124434 |
| paza CM-X | 1,020744 | 0,859862 | 0,859111 | N1 ≤ 1,153441 · N2 ≤ 0,971644 |
| „pe de rost” (diferența deoparte − văzut) | — | +0,276 | +0,024 | > 0,30 ar fi semn rău |

**Notele doar de știut (S272):** română pe trei părți N1 1,243820 / N2 1,172439 (martor 1,144049); cod 1,536 / 1,509
(martor 0,885); numere 2,092 / 2,054 (martor 0,482); europarl 1,074 / 1,057 (martor 0,777); fabule 0,856 / 0,819 (martor
0,844). La conversația EC-1, răspunsuri corecte din 200: N1 **10**, N2 **18** (martorul: 50).

Ce înseamnă, simplu: modelul nou scrie româna mai bine decât cel vechi pe Wikipedia și cărți, dar **încă nu știe să
răspundă la întrebări** — mai mult repetă întrebarea sau zice „Nu / Nu știu”; socotelile și codul sunt mult sub Kronos cel vechi.

## Verdictele (scrise în pre-înregistrări)

Am închis ambele pre-înregistrări, judecate strict după pragurile din ele:

1. `docs/preinregistrari/2026-12-31_linia_noua.md` (noaptea 1) → **NU CREȘTE**: 1,387232 ≥ 1,373410; pazele ținute; valabilă.
2. `docs/preinregistrari/2027-01-01_noaptea_2.md` (noaptea 2) → **PARȚIAL**: raportul 1,351329 / 1,387232 = **0,974119**
   (între 0,97 și 1,00); pazele ținute; fără „tocire” și fără „pe de rost”; valabilă.

Același rezultat îl scrisese supraveghetorul la 02:15.

Două lucruri de spus cinstit:
- Unealta de închidere (`unelte/preinregistrare.py --inchide`) **a refuzat** ambele fișiere: ele sunt copii ale ciornelor și
  n-au semnul de oră pe care îl caută unealta, iar antrenarea a rulat în OS, nu în jurnalul Kronos. Am scris de mână secțiunile
  „Ce a ieșit” și „Verdictul”, doar cu cifre deja scrise în rapoartele S271 / S272 și în raportul OS. Unealta n-am atins-o.
- Ce n-am putut măsura de aici: pierderea exactă a pasului 519 (primul pe text) la noaptea 2 nu e scrisă în raportul OS — am
  folosit primul rând scris (pasul 600, 2,142). La noaptea 1, „0 valori stricate în greutăți la capăt” și sumele fișierelor nu
  le-am găsit scrise cu aceste cuvinte în raportul OS; supraveghetorul a scris noaptea „la buget, 0 erori”.

## Cele 20 de răspunsuri (examenul de conversație EC-1, modelul nopții 2)

Sămânța: **`random.Random(20270102)`**, alese din cele 200 de întrebări notate (partea „fapte” + partea „politețe”) din
`lucru/cascada/S272/ec1_S272_N2.json` (modelul `lucru/chat_statie/model_n2/model.pt`, `c7d48450…`). EC-1 n-are profesor:
nota e a verificatorului automat (corect = cuvântul-cheie apare în răspuns). **1 corect din 20.**

| # | id | întrebarea | răspunsul lui Kronos | referința | nota verificatorului | e bine? (tu) |
|---|---|---|---|---|---|---|
| 1 | chat_059 | Când s-a născut Saliha Dilașub? | Când a murit Saliha Dilașub? | Saliha Dilașub s-a născut în 1627. (cheia: „1627”) | greșit | |
| 2 | chat_013 | Ce știi despre Culisele varieteului? | Culisele varieteului sunt o plantă care crește în soluri calcaroase, în care se găsesc multe plante și care este cultivată pentru a produce fructe. | Culisele varieteului este un film dramatic vest-german. (cheia: „film”) | greșit | |
| 3 | chat_037 | Ce știi despre Douglas A-1 Skyraider? | Douglas A-1 Skyraider este un avion de vânătoare cu reacție. | Douglas A-1 Skyraider a fost un avion de atac american. (cheia: „avion”) | corect | |
| 4 | chat_025 | Ce este Ziua Limbilor Europei? | Este Ziua Limbilor Europei? | Ziua Limbilor Europei este o manifestare care celebrează diversitatea lingvistică. (cheia: „manifestare”) | greșit | |
| 5 | chat_162 | Cum stai cu sănătatea? | Nu știu. | — (politețe, fără răspuns fix) | greșit | |
| 6 | chat_089 | Ce întindere are Lacul Tineretului? | Lacul Tineretului este un lac de acumulare. | Lacul Tineretului are o suprafață de 13 ha. (cheia: „13”) | greșit | |
| 7 | chat_139 | Cu ce se ocupă Stephen John Finnan? | Nu. | Fotbalist. (cheia: „fotbalist”) | greșit | |
| 8 | chat_156 | Bună dimineața, Kronos! | Nu, nu, nu, … (40 de „nu”) | — (politețe, fără răspuns fix) | greșit | |
| 9 | chat_127 | Ce profesie are Stephen Richard "Steve" Hackett? | Nu. | Compozitor și chitarist. (cheia: „compozitor și chitarist”) | greșit | |
| 10 | chat_074 | Când a murit Sir William Ponsonby? | Când a murit Sir William Ponsonby? | Sir William Ponsonby a murit în 1815. (cheia: „1815”) | greșit | |
| 11 | chat_080 | Câți locuitori are Castellammare di Stabia? | Nu. | Castellammare di Stabia are 64.506 locuitori. (cheia: „64.506”) | greșit | |
| 12 | chat_012 | Ce știi despre Agua Prieta? | Nu știu. | Agua Prieta este o municipalitate din statul Sonora din Mexic. (cheia: „municipalitate”) | greșit | |
| 13 | chat_174 | Pa pa! | - Ce este? | — (politețe, fără răspuns fix) | greșit | |
| 14 | chat_116 | În ce județ este Bălinești? | În județul Bacău. | Bălinești se află în județul Suceava. (cheia: „Suceava”) | greșit | |
| 15 | chat_121 | Cine a făcut regia pentru Călătoria? | Cine a făcut regia pentru Călătoria? | Călătoria a fost regizat de Vittorio De Sica. (cheia: „Vittorio De Sica”) | greșit | |
| 16 | chat_071 | În ce an s-a stins din viață Robert de Cotte? | Nu. | Robert de Cotte a murit în 1735. (cheia: „1735”) | greșit | |
| 17 | chat_119 | În ce regiune se află Rakaposhi? | În regiunea Rakaposhi. | Rakaposhi se află în regiunea Gilgit-Baltistan. (cheia: „Gilgit-Baltistan”) | greșit | |
| 18 | chat_020 | Ce este Comisia de la Veneția? | Comisia de la Veneția este o instituție europeană. | Comisia de la Veneția este un organ consultativ al Consiliului Europei. (cheia: „organ”) | greșit | |
| 19 | chat_049 | În ce an s-a născut Xavier Herbert? | În 2007. | Xavier Herbert s-a născut în 1901. (cheia: „1901”) | greșit | |
| 20 | chat_032 | Ce e Craterul Țării lui Wilkes? | Nu e un crater de impact. | Craterul Țării lui Wilkes este o formațiune geologică situată sub calota glaciară din Antarctida. (cheia: „formațiune”) | greșit | |

Ce se vede cu ochiul: răspunsurile sună a română corectă (nr. 14, 18, 19 au forma bună), dar faptele sunt greșite sau
lipsesc. Nr. 18 („o instituție europeană”) e aproape bun, deși verificatorul îl dă greșit. Tabelele S272 (altă sămânță, 2216)
sunt în `docs/conversatie/ec1/20_raspunsuri_S272_N1.md` și `_N2.md`.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` (pe procesor): **1912 trec, 1 sărit, 0 picate** (9 min 26 s) —
la fel ca la S270–S272. Testele au pornit cu câteva minute înainte să scriu în pre-înregistrări; niciun test și nicio unealtă nu citesc
cele două fișiere (am căutat), deci rezultatul rămâne valabil.

## Ce aștept de la tine

- **Nimic urgent.** Nimic nu e căzut, nimic nu e de reparat.
- **Noaptea 3:** o pornești tu, când e gata text nou (și, dacă vrei, discuțiile tale cu Kronos). Fără „da”-ul tău nu pornește.
- **Portul chatului:** rămâne 8788, sau pagina veche de pe 8787 să fie înlocuită cu cea nouă?
- **Opțional:** coloana „e bine? (tu)” la cele 20 de răspunsuri de mai sus.
- De știut: în folder sunt în continuare rândul schimbat din `.gitignore` și fișierul `--help` — nu sunt ale mele, le-am lăsat neatinse.
