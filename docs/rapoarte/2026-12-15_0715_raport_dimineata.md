# Raportul de dimineață — 15 decembrie 2026

*Scris automat la 07:15 de sarcina „Kronos raport dimineata”. Am doar citit; n-am pornit nimic pe placă și n-am schimbat cod.*

## Pe scurt

- **Noaptea a mers bine.** A rulat S193: rețeta obișnuită a lui Kronos, dar **10 ore** în loc de 5. S-a terminat singură, curat.
- **Verdictul: „timpul încă aduce mult la 10 ore”.** Nota la română (mai mică = mai bine) a coborât de la **1,2539** (după 5 ore)
  la **1,2013** (după 10 ore). Diferența e **−0,0526**, iar pragul scris dinainte pentru „mult” era −0,0124.
- **Testele: 1744 trec, 1 sărit, niciunul picat.**
- Azi-noapte **n-a fost examen de conversație**, deci nu sunt cele 20 de răspunsuri de verificat.
- **Ce aștept de la tine:** nimic urgent. Ai trei întrebări deschise, mai jos.

## Ce a rulat noaptea

- **S193** (sarcina din coadă, aprobată de supraveghetor în granițe): pornită de cascadă **14 dec la 19:30:31**, terminată
  **15 dec la 05:39:02** (10 ore și 8 minute). S-a încheiat cu cod 0, adică fără eroare.
- Placa a stat la cel mult **6.162 MB** de memorie și **66 °C** (limitele: 7.000 MB și 83 °C).
- Cele 21 de fișiere păzite (examenul, nucleul etc.) sunt **neschimbate** înainte și după.
- Numărul de pași de antrenare: **197.652**, în banda cerută (182.413–201.615). Deci rularea e **validă**.
- Executantul a scris raportul complet la 06:05: `docs/rapoarte/2026-12-15_0605_S193_reteta_curenta_t608_s1163.md`.
- Supraveghetorul a verificat de două ori în timpul nopții (20:15 și 02:15): totul curat.
- **CONTINUUM** (bucla care se îmbunătățește singură) stă în repaus, cum trebuie: placa e a executantului. Ultimul ciclu,
  #16280 la 07:04, scrie „nu pornesc nimic, doar observ”.
- **Placa acum:** liberă, 436 MB folosiți, 33 °C. Laboratorul e marcat LIBER.

## Cifrele

| rulare | ore | română | `examen_bpb` | cod | numere | fabule | europarl |
|---|---|---|---|---|---|---|---|
| S171 (0) | 2,5 | 1,3226 | 0,4427 | 0,9454 | 0,5147 | 0,1098 | 0,8917 |
| S174 (0) | 5 | 1,2539 | 0,4178 | 0,8859 | 0,4864 | 0,1001 | 0,8150 |
| **S193** | **10** | **1,2013** | **0,3995** | 0,8496 | 0,4799 | 0,0931 | 0,7581 |
| diferența 10 h − 5 h | | **−0,0526** | −0,0183 | −0,0362 | −0,0065 | −0,0070 | −0,0568 |

(La toate notele, mai mic = mai bine. `examen_bpb` e examenul principal al lui Kronos; „cod”, „numere”, „fabule”, „europarl”
sunt martori: teste mici care arată dacă modelul s-a stricat la altceva.)

- Toate notele s-au îmbunătățit; niciuna nu e mai rea.
- Câștigul de la 5 la 10 ore e cam **trei sferturi (0,77)** din câștigul de la 2,5 la 5 ore. Adică învățarea încetinește
  încet, dar nu se oprește.
- Ghicitul supraveghetorului (~1,20) a ieșit exact; al executantului (~1,215) a fost puțin prea pesimist.

## Verdictul (pre-înregistrarea)

Pre-înregistrarea nopții, `docs/preinregistrari/2026-12-14_reteta_curenta_t608_s1163.md`, era **deja închisă** de executant
la 06:00, cu secțiunile „Ce a ieșit” și „Verdictul”. N-am mai avut nimic de închis.

Am verificat verdictul după pragurile scrise în ea: t = 1,2013 − 1,2539 = −0,0526; regula spune „timpul încă aduce mult”
dacă t ≤ −0,0124. −0,0526 e mai mic decât −0,0124, deci **verdictul e corect: „timpul încă aduce mult la 608 min”.**
Condițiile de validitate (cod 0, fără erori numerice, sub 83 °C și 7.000 MB, fișiere păzite neschimbate, pași în bandă)
sunt toate îndeplinite.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` (pe procesor, fără placă): **1744 trec, 1 sărit, 0 picate**
(9 min 48 s). La fel ca după S193 la 06:10.

## Ce urmează azi

- **S194** (rezerva: a patra încercare de 5 ore „fără bucăți”, sămânța 1166, pentru pragul de noapte al OS-ului) **n-a
  pornit încă**. După coadă, pornește la 06:10 dacă rezervarea OS-ului (05:40–11:00) a căzut, altfel după OS, cel târziu
  la 13:10. La 07:15 calculatorul e în Windows, laboratorul e LIBER și placa e goală, deci probabil o pornește următoarea
  trecere a executantului. Nu e o problemă, doar de știut.
- **S195** (pachetul Kronos de noapte pentru OS, ~1 oră, fără placă) așteaptă „da”-ul tău sau cererea centrului.

## Ce aștept de la tine

Nimic urgent, nimic stricat. Când ai timp:

1. **Propunerea din S193:** pentru că 10 ore dau clar mai mult decât 5, nopțile lungi din OS ar avea nevoie de un prag și
   la 10 ore (asta cere încă 1–2 nopți de câte 10 ore, cu alte semințe). **Da / nu / mai târziu?**
2. **S195** (pachetul de noapte pentru OS): un „da”, dacă vrei noaptea 1.7 a OS-ului cât mai curând.
3. Rămase de mai demult: marja K1 la 2 ore (1, 2 sau 3 — supraveghetorul recomandă 1) și „da”/„nu” la textul despre placă
   (nr. 6 din `plan/pentru_adrian.md`).
