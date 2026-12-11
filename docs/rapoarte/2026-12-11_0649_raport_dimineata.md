# Raportul de dimineață — 11 decembrie 2026

*Scris automat de sarcina „Kronos raport dimineata”, 11 dec 2026, 06:49. Doar am citit jurnalele și am rulat testele;
n-am pornit și n-am modificat nimic pe placă sau în cod.*

## Pe scurt

- **Noaptea a rulat S178**: două antrenări de câte ~5 ore (304 minute), aceeași rețetă, doar cu altă „sămânță” (sămânța =
  numărul care hotărăște norocul de la pornire: ordinea textelor și valorile de început). Scopul: să vedem cât schimbă
  norocul nota la o antrenare de o noapte.
- **Amândouă s-au terminat curat** (cod 0, fără erori, fără căderi) și **amândouă sunt valide** după regulile scrise dinainte.
- **Nota la română** (mai mic = mai bine): **1,2538** (sămânța 1164) și **1,2536** (sămânța 1165). Cu rularea din noaptea
  trecută (1,2539, sămânța 1163) avem trei note aproape identice.
- **Verdictul** (strict după pragul scris dinainte): **„marja K1 de noapte acoperă sămânța”** — diferența dintre cea mai
  bună și cea mai slabă notă e **0,0003**, iar marja permisă e **0,0062**. Adică norocul aproape nu mai contează la 5 ore.
- **Testele: 1728 trec, 1 sărit, niciunul picat.**
- **De la tine nu e nevoie de nicio decizie nouă azi.**

## Ce a rulat noaptea, pe ore

| ora | ce s-a întâmplat |
|---|---|
| 10 dec 19:19–19:20 | executantul pune S178 „în lucru” și urcă pre-înregistrarea `2026-12-10_t304_seminte.md` (pragurile fixate dinainte) |
| 19:30 → 00:34 | (0) `S178_A_t304_s1164`, sămânța 1164 — terminată cu cod 0, validă |
| 20:15, 23:15, 02:15 | supraveghetorul verifică: rularea merge curat, placa sub limite |
| 11 dec 00:59 → 06:04 | (1) `S178_A_t304_s1165`, sămânța 1165 — terminată cu cod 0, validă |
| 06:30 | executantul scrie raportul final (`docs/rapoarte/2026-12-11_0630_S178_t304_seminte.md`), închide pre-înregistrarea cu verdictul, pune S178 pe `gata` |

Commituri de aseară (18:00) până acum: 9 (cascada și supraveghetorul), ultimul `c190b6f` la 06:38.

## Cifrele

| | S174 (0), sămânța 1163 | S178 (0), sămânța 1164 | S178 (1), sămânța 1165 | diferența max − min | marja permisă |
|---|---:|---:|---:|---:|---:|
| **română** | 1,2539 | 1,2538 | **1,2536** | **0,0003** | **0,0062** |
| examen (`examen_bpb`) | 0,4178 | 0,4178 | 0,4203 | 0,0025 | 0,0085 |
| martor cod | 0,8859 | 0,8854 | 0,8938 | 0,0084 | 0,019 |
| martor numere | 0,4864 | 0,4875 | 0,4888 | 0,0024 | 0,021 |
| martor fabule | 0,1001 | 0,0996 | 0,0990 | 0,0011 | 0,017 |
| pași făcuți | 96.007 | 97.314 | 97.308 | | |
| placa, cel mai mult | 6.064 MB / 64 °C | 6.048 MB / 65 °C | 6.084 MB / 65 °C | | |

(„Martorii” = teste mici pe alte feluri de text — cod, numere, fabule — ca să vedem că nu se strică nimic pe lângă română.)

Condițiile de validitate, la ambele rulări de azi-noapte: zero erori numerice, placa sub 7.000 MB și 83 °C tot timpul,
fișierele protejate identice înainte și după (21 din 21), pașii în banda cerută (91.207–100.807), aceleași setări ca
S174 în afară de sămânță. Toate ✓.

O observație care rămâne: prima parte a antrenării merge cu ~5 % mai încet decât la S171 (~524 față de 554 pași pe minut).
Încetinirea e stabilă de la o rulare la alta, deci nu strică comparațiile, dar cauza nu se vede din jurnale.

## Pre-înregistrarea și verdictul

Pre-înregistrarea nopții, `docs/preinregistrari/2026-12-10_t304_seminte.md`, **a închis-o deja executantul** la 06:30,
cu „Ce a ieșit” și „Verdictul”. Am verificat: are ambele secțiuni, deci n-am mai atins-o. Nicio altă pre-înregistrare
nu e rămasă deschisă.

Verdictul, verificat de mine față de pragurile ei: d = 1,2539 − 1,2536 = **0,0003 ≤ 0,0062** → **„marja K1 de noapte
acoperă sămânța”**. Pe înțeles: când antrenarea făcută în OS va fi comparată cu cea din Windows, dacă OS-ul iese peste
**1,2601** (adică 1,2539 + 0,0062), nu va fi din ghinion. Pragurile K1 rămân cum erau.

## Examenul de conversație

Noaptea **n-a avut** examen de conversație (ultimul e din 21 noiembrie, pe modelul #720), deci azi nu sunt cele 20 de
răspunsuri de verificat.

## Alte verificări

- **Placa acum:** 433 MB folosiți, 31 °C, 0 % ocupată → liberă.
- **CONTINUUM:** doar observă („REPAUS: placa e a executantului”), cum e stabilit. Ultima trecere 06:38.
- **Paznicul de procese:** a repornit interfața (portul 8787) aseară la 19:19, cum face de obicei; nimic altceva.
- **Testele:** `CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` → **1728 trec, 1 sărit**, 8 min 59 s. Nimic picat.

## Ce urmează (deja aprobat, nu cere nimic de la tine)

- 07:00–09:00: fereastra probelor OS, deci executantul nu pornește nimic pe placă.
- **S179** (mică, pe procesor): `pachet_os.py` să refuze rulările cu L3, ca să nu iasă un pachet greșit fără eroare.
- **S180** (rezerva, ziua 09:00–18:30): a patra sămânță (1166) la 2,5 ore.

## Ce aștept de la tine

1. **Nimic nou pentru noaptea asta** — totul s-a terminat curat, verdictul e clar, testele trec.
2. Rămâne din zilele trecute, fără grabă: „da”/„nu” la textul despre placă (nr. 6 din `plan/pentru_adrian.md`).
3. Opțional, de gândit: încetinirea de ~5 % la începutul antrenărilor are cauză necunoscută; se poate cerceta cu o probă
   separată, dacă vrei.
