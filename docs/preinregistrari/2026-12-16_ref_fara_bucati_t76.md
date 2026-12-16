# Pre-înregistrare: S198 — referința FĂRĂ bucăți la 76 min (rețeta 0), semințele 1163 și 1164

<!-- scrisa: 2026-12-16T12:30:00 -->
*Scrisă la 2026-12-16 12:30, înainte de rulări (R1 pornește imediat după urcarea acestui fișier; ultima pornire R1 15:45,
R2 17:05). După ce prima rulare a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea
„Ce a ieșit” (python unelte/preinregistrare.py --inchide ref_fara_bucati_t76) și „Verdictul”.*

## Întrebarea

**Ce notă dă referința FĂRĂ faza pe bucăți la un buget scurt, de 76 de minute, și cât ajută acolo faza pe bucăți?**
Fără bucăți avem referințe la 152, 304 și 608 min, dar niciuna mai scurtă; OS-ul nu are faza pe bucăți. Punctul de la
76 min completează curba și arată la ce notă să ne așteptăm de la o antrenare scurtă în OS (~1 h 20), dacă proba de
2 h nu încape într-o zi. A doua sămânță (1164) arată cât mișcă sămânța nota la 76 min.

(Sarcina S198 din `plan/coada.md`, REZERVA C-201, nota centrului 16 dec 04:55; aprobată de supraveghetor în granițe —
granița 1: aceeași linie de model, rețeta 0 ca S181 / S184 / S196, doar mai puține minute; nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), azi 16 dec ziua. Placa e înapoi la Kronos (supraveghetorul, coada 12:10: proba OS 1.6
  nu a rulat, Windows a revenit ~11:25, centrul a scris „placa înapoi la Kronos”). Condițiile verificate la 12:28–12:30:
  laboratorul LIBER (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără `porneste-test.txt` /
  `urmatorul-test.txt` (ultimul test OS folosit: 11:16:53), placa 451 MB / 31 °C, niciun alt proces greu, C: 150 GB
  liberi. Hub-ul nu e pe disc la executant; nota supraveghetorului de la 12:10 e citirea cea mai nouă a `placa/COADA.md`.
  Condițiile se verifică din nou înaintea R2 (dacă apare o rezervare OS nouă: R2 nu pornește, raportez R1 singură).
- `laborator-ocupat.txt` = „S198 R0_t76_s116x” cât rulează; martorul de memorie și `live_hub.py` (cu citirea urgenței)
  în fundal, ca la S197.
- Înainte: SHA 21/21 = `lucru/cascada/S197_proba/sha_dupa_R0_t152_s1167.json` (`lucru/cascada/S198_proba/sha_inainte.json`,
  16 dec 12:29, „diferite: []”, C: 160,1 GB liberi după unealtă).
- `pytest`: cel de la sfârșitul S197 (16 dec 11:05, **1744 trec / 1 sărit**, 612,46 s,
  `lucru/cascada/S197_proba/pytest_final.txt`) e verde, iar de atunci nu s-a schimbat nimic din cod
  (`git diff --stat b780e17 HEAD`: doar `plan/coada.md` și `plan/pentru_adrian.md`) → ajunge acela, cum permite sarcina.
  pytest întreg din nou la sfârșit.
- Modelele rămân doar în `lucru/laborator/S198_R0_t76_s1163` și `..._s1164` (nu în jurnal, interfață sau export).

### Comenzile exacte (prin `unelte/cascada.py porneste S198 -- …`, apoi `porneste --din-nou S198 -- …`)

Comanda S181 / S197 așa cum a rulat-o executantul (`lucru/cascada/S197.json`), cu cei 4 timpi ÷ 2, sămânța și `--iesire`:

R1: `.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 76 --minute-bucati 30.4 --incalzire-minute 3.8 --racire-minute 19 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S198_R0_t76_s1163`

R2: aceeași, cu `--samanta 1164` și `--iesire lucru/laborator/S198_R0_t76_s1164`.

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR cei 4 timpi, sămânța (și urma lor în
`setari_model`) și `iesire` → altfel `oprit`. **Fără L3.**

## Pragurile (copiate întocmai din coadă, S198)

- **Validitate, pe fiecare rulare:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii în
  **13.317–14.718** (±5 % față de jumătatea S181, 14.017,5). Altfel „nevalidă”, scrisă, fără reluare automată. Oprită
  din afară: nevalidă, nimic șters, `oprit`.
- **Verdictele, strict** (pe nota la română):
  - **bucățile la 76 min:** `b = română(R1) − 1,4153` (S170 (0), aceeași sămânță): **„faza pe bucăți ajută la 76 min”**
    dacă b > +0,0062; **„în zgomot”** dacă −0,0062 ≤ b ≤ +0,0062; **„fără bucăți e mai bun”** dacă b < −0,0062.
  - **zgomotul:** `d2 = |română(R1) − română(R2)|`: **„sub zgomotul de la 2 h”** dacă d2 ≤ 0,0082; altfel **„zgomot mai
    mare la 76 min”**. Dacă R2 lipsește sau e nevalidă: „nemăsurat”.
  Informativ: curba fără bucăți pe sămânța 1163 (76 / 152 / 304 / 608 min = R1 / 1,3441 / 1,2756 / S196), câștigul la
  fiecare dublare; `examen_bpb`, cod, numere, fabule, europarl. **NU fixează niciun prag K1** la 76 min și nu schimbă
  1,3503 sau 1,2818.

Cifrele de comparat:

| rulare | buget | bucăți | sămânța | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|---|---|---|
| S170 (0) | 76 | da | 1163 | 1,4153 | 0,4829 | 1,0087 | 0,5483 | 0,1269 | 24.572 |
| S181 | 152 | nu | 1163 | 1,3441 | 0,4608 | 0,9476 | 0,5315 | 0,1154 | 28.035 |
| S184 | 304 | nu | 1163 | 1,2756 | 0,4324 | 0,8987 | 0,5049 | 0,1031 | 55.876 |
| S196 | 608 | nu | 1163 | 1,2214 | — | — | — | — | 112.193 |

Fără bucăți, câștigul la dublare: 152 → 304 −0,0685; 304 → 608 −0,0542. Cu bucăți minus fără, aceeași sămânță:
152 min −0,0215, 304 min −0,0217, 608 min −0,0201. Zgomotul fără bucăți la 152 min: d5 = 0,0091 (cinci semințe).

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română R1 **~1,441** (1,430–1,452), b ≈ +0,026 → „ajută”
~95 %; d2 sub 0,0082 ~80 %; ~14.000 de pași, ~6.010 MB / ~64 °C.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| R1 fără bucăți, 1163 | ~1,440 (1,430–1,452) | ~0,494 | ~1,02 | ~0,56 | ~0,13 | ~14.000 |
| R2 fără bucăți, 1164 | ~1,438 (1,428–1,450) | ~0,493 | ~1,02 | ~0,56 | ~0,13 | ~14.000 |

- „faza pe bucăți ajută la 76 min” **93 %**, „în zgomot” **7 %**, „fără bucăți e mai bun” **~0 %**. De ce: la 152 / 304 /
  608 min diferența a fost stabilă, ~0,020–0,022; la un buget mai scurt faza pe bucăți ține o parte mai mare din timp,
  deci mă aștept la b ≈ +0,020–0,030.
- „sub zgomotul de la 2 h” **80 %**: la 152 min, două semințe diferă de obicei cu ~0,004; la 76 min modelul e mai puțin
  așezat, deci zgomotul poate fi ceva mai mare.
- Curba: 76 → 152 câștig ~−0,096 (mai mare decât −0,0685 la dublarea următoare).
- Memoria ~6.000 MB; temperatura ~63–65 °C; ~76–80 min pe rulare cu examenele (R1 ~12:32 → ~13:52; R2 → ~15:15).

## Ce ar infirma așteptările

- b ≤ +0,0062 → faza pe bucăți nu mai ajută la 76 min (sau ajută în zgomot).
- d2 > 0,0082 → la 76 min sămânța mișcă nota mai mult decât la 2 h.
- Pași în afara 13.317–14.718 → viteza diferă față de S181 (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar cei 4 timpi, `samanta`, `iesire` diferă); în log
  trebuie să scrie „rețeta (0)” și „K = 1”.
- Înaintea R2: din nou condițiile (coada / rezervări OS noi, laboratorul, `porneste-test.txt`, placa sub 1.000 MB și
  50 °C, C: ≥ 40 GB); SHA după R1.
- După rulări: română (cu părțile), `examen_bpb`, martorii, pașii, memoria max, °C; SHA după
  (`lucru/cascada/S198_proba/sha_dupa_R0_t76_s116x.json`); b, d2, curba; rândurile în
  `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S198_ref_fara_bucati_t76.md`;
  `--inchide ref_fara_bucati_t76` + Verdictul; pytest verde; coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus în
  `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / amestec /
  sămânță; fără L3; niciun pachet OS din S198; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-16 15:29, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Rulările din laborator nu intră în jurnalul Kronos, de aceea „niciun experiment”; cifrele de mai jos sunt din
`lucru/laborator/S198_R0_t76_s1163/rezultat.json` și `lucru/laborator/S198_R0_t76_s1164/rezultat.json`.)

| rulare | sămânța | română | wiki / web / cărți | examen_bpb | cod | numere | fabule | europarl | pași | placa |
|---|---|---|---|---|---|---|---|---|---|---|
| R1 S198_R0_t76_s1163 | 1163 | 1,4339 | 1,2614 / 1,5375 / 1,5293 | 0,5068 | 1,0246 | 0,5669 | 0,1334 | 1,0348 | 13.958 | 5.998 MB / 65 °C |
| R2 S198_R0_t76_s1164 | 1164 | 1,4331 | 1,2552 / 1,5358 / 1,5366 | 0,5036 | 1,0238 | 0,5652 | 0,1325 | 1,0401 | 13.970 | 5.998 MB / 65 °C |

Ambele valide: cod 0, fără NaN, sub 83 °C și 7.000 MB, SHA 21/21 identic după fiecare, pașii în 13.317–14.718,
argumentele = S181 afară de cei 4 timpi, sămânță și `iesire`. Rulate 12:30–13:47 și 14:00–15:16.

## Verdictul

- **bucățile la 76 min:** b = 1,4339 − 1,4153 = **+0,0186 > +0,0062** → **„faza pe bucăți ajută la 76 min”**
  (așteptarea mea, 93 %, confirmată; b mai mic decât ghicisem, +0,020–0,030).
- **zgomotul:** d2 = |1,43391 − 1,43306| = **0,0008 ≤ 0,0082** → **„sub zgomotul de la 2 h”** (așteptarea mea, 80 %,
  confirmată).
- Informativ: curba fără bucăți pe 1163: 1,4339 → 1,3441 → 1,2756 → 1,2214 (−0,0898 / −0,0685 / −0,0542 la fiecare
  dublare; ghicisem −0,096 la prima). Media pe două semințe la 76 min: 1,4335. Ghicitul pentru română (~1,440) a fost
  bun în bandă. Nu fixează niciun prag K1; 1,3503 și 1,2818 rămân neschimbate.
