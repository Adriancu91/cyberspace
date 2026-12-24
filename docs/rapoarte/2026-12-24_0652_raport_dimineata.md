# Raportul de dimineață — joi, 24 decembrie 2026

*Scris automat la 06:52 de sarcina „Kronos raport dimineata”, fără om de față. Doar am citit și am rulat testele; n-am
pornit nimic pe placă și n-am schimbat cod.*

## Pe scurt

- **Pe calculatorul ăsta (workstation-ul) n-a rulat nimic pe placa video azi-noapte**, cum era planificat („la noapte
  nimic pe placă în Windows”, rezumatul de ieri de la 17:20). Placa e liberă acum.
- **Antrenarea nopții a fost în Cyber Universe OS:** brațul A (Kronos 12 × 768, cu datele noi V1) a pornit la 21:44 și
  s-a terminat cum trebuie: **116.964 de pași, model valid**. Prima notă din OS: **româna 1,1441** (K-C1: 1,2396; mai mic
  = mai bine), cea mai bună de până acum. **Dar** examenul vechi `examen_bpb` a urcat la 1,509 (era 0,417) și fabulele
  la 0,844 (era 0,100). Era de așteptat să urce (poveștile englezești și fabulele au ieșit din antrenare), dar a urcat mult
  mai mult decât se ghicise (~0,425 și ~0,13).
- **Dimineață executantul a terminat proba A-1 („lista scurtă”, S223)**, pe procesor, între 06:04 și 06:25. Verdictul e
  mai jos.
- **Testele: 1778 trec, 1 sărit, 0 picate.**
- **Nu ai nimic urgent de hotărât.**

## Ce a rulat de ieri seară până acum

| ora | ce | cum s-a terminat |
|---|---|---|
| 18:29–20:40 | S221: Kronos mărit de la 12 la 16 straturi, verificat (G-1a) | **TRECE**: același rezultat ca modelul vechi (română 1,2441, N1 1,2057, N2 6, N4 7). Confirmat de supraveghetor la 23:20 |
| 20:59–21:09 | S225: pachetul de date V1 pentru brațul A | gata: 40,58 % din ferestre (textele scrise de alte modele) înlocuite cu Wikipedia, web și cărți în română |
| 21:30 | S223 oprit prima dată | lipsea pe disc un fișier din hub; deblocat de supraveghetor la 23:20 |
| 21:44 → ~03:00 | **brațul A în OS** (nu pe calculatorul ăsta) | gata, 116.964 de pași, valid; nota de română 1,1441 |
| 05:58–06:35 | S223: proba A-1 pe procesor | gata, cod 0, paza trece |
| 06:28 → acum | executantul încheie S223 (teste, raport) | lucrul lui e urcat pe GitHub |

Jurnalele citite: `lucru/executant_coada.log`, `lucru/paznic_procese.log` (la 06:13 a repornit singur interfața de pe
portul 8787, cum face de obicei), `lucru/raport_dimineata.log`. `lucru/noapte_conversatie.log` n-are nimic nou (ultima
intrare e din 19 octombrie). Nici `lucru/jurnal/experimente.jsonl` n-are nimic nou (ultimul experiment, #748, e din
21 noiembrie), pentru că probele de acum se notează cu uneltele lor separate. CONTINUUM: dosarul `lucru/continuum_ws` a
fost atins ultima dată la 06:35 (de lucrul executantului); nicio rulare CONTINUUM pornită azi-noapte.

## Verdictul probei A-1 (S223, judecat de executant strict după pragurile din pre-înregistrare)

Kronos a primit, înainte de fiecare întrebare de fapte (247 de întrebări), fie (1) cele 3 pasaje alese de centru
(„lista scurtă”), fie (2) 3 pasaje la întâmplare, fie (0) nimic.

| model | A-1a: „surpriza” (bpb) scade cu cel puțin 10 % cu lista | A-1b: răspunsul corect apare cu cel puțin 10 puncte mai des cu lista |
|---|---|---|
| K-C1 (antrenat pe conversație) | **NU TRECE**: bpb 0,4434 → 0,4815, adică urcă cu 8,6 % | **TRECE**: 26,7 % → 46,6 % (la întâmplare: 10,9 %) |
| 1.9 de noapte (fără conversație) | **TRECE**: 1,1391 → 0,7177 (−37 %) | **NU TRECE**: 0,4 % → 6,1 % (+5,7 puncte) |

Pe înțeles: K-C1 **folosește** pasajele ca să răspundă corect mai des, deși cifra de „surpriză” nu scade. Modelul 1.9
**citește** pasajele, dar încă nu știe să scoată un răspuns din ele. Pasajele alese la întâmplare strică la ambele.
Paza (promptul fără pasaje e identic cu EC-1, modelele n-au fost atinse) trece, deci verdictele sunt valide. Raportul
complet: `docs/rapoarte/2026-12-24_0635_S223_A1_lista_scurta.md`.

## Pre-înregistrările

- `2026-12-24_a1_lista_scurta.md`: închisă de executant, cu „Ce a ieșit” și „Verdictul”.
- `2026-12-23_marire_16x768.md` (mărirea 12 → 16 straturi, brațul A față de brațul B): **am lăsat-o deschisă, cu
  bună știință.** E o comparație între două brațe, iar azi-noapte s-a antrenat doar brațul A. Planul (S228) spune clar:
  „fără verdict A / B acum”; după ce sunt notate aici, cifrele brațului A intră la o secțiune separată, iar verdictul se
  dă abia după brațul B. Dacă aș fi închis-o acum, aș fi dat un verdict înainte de vreme.

## Examenul de conversație

Azi-noapte nu s-a dat examenul de conversație pe calculatorul ăsta, deci nu sunt cele 20 de răspunsuri de verificat.

## Placa video (06:4x)

RTX 3070 Ti: 523 MB din 8.192 MB folosiți, 11 % încărcare, 35 °C. Pe ea sunt doar programele Windows, nicio antrenare.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -q` → **1778 trec, 1 sărit, 0 picate** (10 min 49 s; a
mers mai încet pentru că executantul își rula și el testele în același timp).

## Ce aștept de la tine

1. **Nimic urgent.** Cascada merge singură mai departe.
2. **Pasul următor ține de centru:** modelul brațului A (`model_513_pas_116964.kgr`) trebuie adus din OS în
   `C:\Kronos\cyber-test\kgr-din-os\` (pe stick), ca executantul să-l poată nota (S228). La 06:05 încă nu ajunsese.
   Apoi brațul B (Kronos cu 16 straturi), după ce centrul verifică memoria plăcii.
3. **Dacă vrei să te uiți la ceva:** `examen_bpb` și fabulele au urcat mult la brațul A (1,509 și 0,844). Regula
   „mărit / nemărit” nu se schimbă din cauza asta, pentru că brațul B are aceleași date. Spune-ne doar dacă te
   îngrijorează: Kronos a „uitat” poveștile englezești mai mult decât ne așteptam.
4. **Un lucru mărunt de curățat:** în dosarul proiectului stă din 30 noiembrie un fișier numit `--help` (3 KB),
   făcut probabil din greșeală de o comandă. Nu e urcat pe GitHub. Nu l-am șters (n-am voie să schimb nimic la sarcina asta); îl poate șterge executantul la rularea
   următoare, dacă îi spui „da”.
5. **Pentru știință:** sarcina raportului de dimineață a pornit la 06:40, nu la 07:40, cum scrie în numele ei.
   E bine așa doar dacă tu ai mutat-o.
