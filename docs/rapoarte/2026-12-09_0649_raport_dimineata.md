# Raportul de dimineață — 9 decembrie 2026

Scris de Claude Code (sarcina „Kronos raport dimineata”, fără om de față), 9 decembrie 2026, 06:49.

## Pe scurt

- Noaptea a fost **curată**: o singură sarcină, S171, cu două rulări pe placă de câte ~2,5 ore. Amândouă s-au terminat bine (fără erori, fără căderi). După 01:02 placa a stat liberă, cum cere pauza C-190.
- **S171 (L3 la o antrenare de 4 ori mai lungă, 152 min) — „L3 se micșorează”.** Cu L3 româna **1,3153**, fără L3 **1,3226**: câștig **−0,0073** (pragurile: „se micșorează” între −0,015 și −0,006). L3 încă ajută puțin, dar e aproape de granița cu „dispare”.
- **Timpul de antrenare ajută mult mai mult:** româna fără L3 a coborât 1,5281 (38 min) → 1,4153 (76 min) → **1,3226** (152 min).
- **Teste: 1726 trec, 1 sărit, 0 picate.** (Testul instabil de ieri n-a mai picat.)
- Placa video e liberă (475 MB, 27 °C). CONTINUUM doar observă („repaus”). Copia Git e la zi cu GitHub.
- N-a fost examen de conversație, deci nu sunt cele 20 de răspunsuri de verificat.

La notele de mai jos, **mai mic înseamnă mai bine** (sunt „biți pe octet”: cât de surprins e modelul de textul adevărat).

## Ce a rulat noaptea

### S171 — L3 („ferestre scurte întâi”) la 152 de minute

Întrebarea: L3 (modelul învață întâi pe bucăți scurte de text, apoi pe bucăți lungi) mai aduce ceva când antrenarea e de 4 ori mai lungă decât la început (152 min în loc de 38)? Două rulări, aceeași sămânță 1163, totul identic în afară de L3:

- **(0) fără L3:** pornită 8 dec 19:39, terminată 22:11 (cod 0 = fără eroare).
- **(1) cu L3:** pornită 8 dec 22:29, terminată 9 dec 01:02 (cod 0).

| rulare | română | examen engleză | cod | numere | fabule | europarl | pași |
|---|---:|---:|---:|---:|---:|---:|---:|
| **(1) cu L3, 152 min** | **1,3153** | 0,4424 | 0,9317 | 0,5134 | 0,1078 | 0,8846 | 51.006 |
| **(0) fără L3, 152 min** | **1,3226** | 0,4427 | 0,9454 | 0,5147 | 0,1098 | 0,8917 | 50.496 |

Cum a evoluat câștigul lui L3 (aceeași sămânță) când antrenarea crește:

| durata antrenării | fără L3 | cu L3 | câștigul L3 |
|---|---:|---:|---:|
| 38 min (S160 / S168) | 1,5281 | 1,5008 | −0,027 |
| 76 min (S170) | 1,4153 | 1,3977 | −0,018 |
| **152 min (S171)** | **1,3226** | **1,3153** | **−0,007** |

- **Validitate:** ambele rulări valide — fără erori numerice, memoria plăcii max 6.094 MB (limita 7.000), max 64 °C (limita 83), fișierele importante 21/21 neschimbate, pașii în benzile cerute, cantitatea de text văzută aproape identică între cele două (99–101 %).
- **Martorii** (examen engleză, cod, numere, fabule): toți puțin mai buni cu L3, niciunul peste limitele scrise dinainte.
- **Ghicitul de dinainte:** atât executantul, cât și supraveghetorul pariaseră cel mai mult pe „se micșorează” (45 %) — corect. Dar câștigul a ieșit mai mic decât ghicit (−0,007 față de ~−0,012/−0,013).
- Raportul complet al executantului: `docs/rapoarte/2026-12-08_2230_S171_l3_t152.md`.

### Pre-înregistrarea și verdictul

Pre-înregistrarea `docs/preinregistrari/2026-12-08_l3_t152.md` era **deja închisă** de executant la 01:29–01:30, cu „Ce a ieșit” și „Verdictul”. N-am avut ce închide.

Am verificat eu verdictul față de pragurile scrise în ea: g = 1,3153 − 1,3226 = **−0,0073**, adică mai mare decât −0,015 și cel mult −0,006 → **„L3 se micșorează”**, iar niciun martor nu e mai rău. **Verdictul se potrivește** cu pragurile. Supraveghetorul l-a verificat și el la 02:15.

## Restul nopții

- **Executantul** (`lucru/executant_coada.log`): după S171 a mai trecut la fiecare jumătate de oră (ultima la 06:28) — nimic `aprobat`, n-a pornit nimic. Corect, din cauza pauzei C-190.
- **Supraveghetorul** a verificat S171 la 02:15 (commit 875ab5f). Recomandarea lui: o a doua sămânță la 152 min, ca să vedem dacă −0,007 e real sau doar zgomot, înainte de decizia despre L3 (S172).
- **CONTINUUM** (`lucru/continuum_ws/`): ciclul 14882 la 06:35, „repaus” — doar observă.
- **Jurnalul de experimente** (`lucru/jurnal/experimente.jsonl`): neschimbat din 20–21 noiembrie (rulările de laborator nu scriu acolo; normal).
- **Placa video acum:** 475 MB folosiți, 27 °C, 0 % ocupată — liberă.
- **Git:** copia locală e pe `main`, identică cu GitHub (875ab5f), înainte de acest raport. Singurul fișier rătăcit e tot `--help`.

## Examenul de conversație

Noaptea asta n-a fost examen de conversație (ultimele sunt din 20–21 noiembrie). Nu sunt cele 20 de răspunsuri de verificat.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` (pe procesor, ~06:39–06:48) → **1726 trec, 1 sărit, 0 picate** (8 min 59 s). Testul instabil care picase ieri dimineață (`test_clientul_din_afara_primeste_403`) a trecut de data asta.

## Ce aștept de la tine

1. **„Da” pentru repornirea Kronos după pauză** (`REPORNIT: kronos`, C-194), când hotărăști. Până atunci nu pornește nimic.
2. **Pentru L3 (S172):** ai spus la ședință „încă nu — întâi a doua sămânță la bugetul lung”. Rezultatul de azi întărește prudența: la 2,5 ore L3 abia mai ajută (−0,007, aproape de zgomot). Pasul recomandat de supraveghetor e exact a doua sămânță la 152 min (o noapte). Spune-i „da” dacă vrei s-o pună în coadă după repornire.
3. **De gândit:** fiecare dublare de timp a adus mult (−0,113, apoi −0,093), mult mai mult decât L3. Pare că direcția cu cel mai mare câștig sunt antrenările mai lungi.
4. Opțional: fișierul rătăcit `--help` din folderul principal se poate șterge.

Nimic nu arată stricat: rulările sunt valide, verdictul e corect, testele trec toate.
