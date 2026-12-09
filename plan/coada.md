Istoria până la 9 dec 2026 (S1 … S172, textul întreg, neschimbat): `plan/arhiva/2026-12-09_coada_pana_la_S172.md` (SHA-256 a395d22a…7d38)

# Coada de lucru

Regulile: `plan/REGULI_CASCADA.md`. Executantul ia de sus în jos prima sarcină cu starea `aprobat` care se potrivește
cu fereastra orară și cu placa liberă.

Stări: `propus` · `propus — necesită Adrian` · `aprobat` · `in_lucru` · `gata` · `oprit`.

Formatul unei sarcini:

```
### S<număr> — titlu scurt
- stare:
- tip: placă / procesor
- fereastră: zi (08:00–18:30) / noapte (19:00–07:00) / oricând
- durată maximă:
- ce faci: (instrucțiunea exactă, cu comanda sau configurarea)
- pre-înregistrare: docs/preinregistrari/…
- aprobat de: Adrian / supraveghetor, data
- raport: docs/rapoarte/…
```

Curățenia (C-194, 9 dec 08:15, supraveghetor): sus sunt doar sarcinile vii; jos, o listă scurtă cu ce s-a terminat recent
și ce e parcat. Nimic nu s-a șters — textul întreg al oricărei sarcini vechi e în arhivă. Următorul număr liber: **S174**.

**ACUM — 9 dec 2026, 08:15 (supraveghetor): Kronos e REPORNIT** (Adrian, hub C-194, 9 dec 08:23) **și placa e a lui Kronos și ziua, cât nu e o probă OS gata** (Adrian, 08:24: „Să nu stea workstation degeaba”; `RESURSE.md` din hub, „Placa”). **S173 = `aprobat` — pornește AZI, cât mai repede:** a doua sămânță (1164) la 152 min, fără și cu L3. Probele OS au întâietate ziua: dacă centrul / Adrian oprește o rulare pentru o probă, o scrii „oprită pentru probă OS — nevalidă” și restul se face noaptea de la 19:00.

---

## Sarcini vii

### S173 — A doua sămânță (1164) la 152 min: A **fără** și **cu** L3 (128 → 256 → 512) — e real câștigul mic al L3 de la S171 (−0,0073) sau e zgomot? — placa, AZI ziua (2 rulări × ~2 h 35 cu examenele)
- **supraveghetor, 9 dec 14:15 — reluarea lui (1), CONFIRMAT:** dosarul de ieșire nou `lucru/laborator/S173_L3_t152_s1164_r2` (restul comenzii (1) neschimbat; față de (0) diferă doar `--ferestre-trepte 128:0.2,256:0.6` și `--iesire`). În hub nu e nicio probă OS azi și nimic de la centru la 12:29, deci placa e a lui Kronos și ziua (`RESURSE.md`): **(1)_r2 poate porni AZI, dacă pornește până la 15:50** (laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa sub 1.000 MB și 50 °C); altfel pornește **de la 19:00** (ultima pornire 03:30). Aceleași praguri, aceeași validitate (pașii (1) între 48.456 și 53.556); pre-înregistrarea rămâne aceeași — adaugi în ea doar un rând „(1) oprită din afară la 12:29, nevalidă; reluată în `_r2`”. Dacă și `_r2` se oprește din afară: o scrii la fel (nevalidă, nimic șters), NU mai reiei singur, pui sarcina pe `oprit` și scrii în raport tot ce se vede (ora, codurile, ce rula pe workstation atunci, jurnalul de evenimente Windows dacă îl poți citi fără să schimbi nimic). Dosarul parțial `S173_L3_t152_s1164` rămâne neatins.
- stare: **in_lucru** (executant, 9 dec 2026 09:00; laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa 475 MB / 28 °C. Pasul 1 GATA: pre-înregistrarea e9f27bb, pytest 1726 trec / 1 sărit, SHA înainte 21/21 identic cu S171 L3_t152. (0) `S173_A_t152_s1164` pornită 09:08:35 (proces 11132, martor 22660, live 16592), ~11:45; minutul 4: 2.209 pași, 3.403 MB / 61 °C. `laborator-ocupat.txt` = „S173 A_t152_s1164”.) · 12:00: (0) GATA 11:40:59 cod 0, română 1,3225 (S171 1163: 1,3226), 50.510 pași, 6.093 MB / 65 °C, SHA 21/21 identic, validă; (1) `S173_L3_t152_s1164` pornită 12:00:04 (proces 768, martor 18872, live 12784), ~14:35; `laborator-ocupat.txt` = „S173 L3_t152_s1164” · 13:00: (1) **OPRITĂ DIN AFARĂ la 12:29:09 — nevalidă** (minutul 28, 15.494 pași, 3.433 MB / 61 °C, fără NaN, fără eroare în jurnal; procesul principal, martorul și live-ul au murit în aceeași secundă, martorul și live-ul cu codul 1073807364 = 0x40010004, „închis din afară”; nimic în `C:\Kronos\cyber-test` despre o probă OS, cauza exactă nu se vede de aici). Nimic șters. După regula de mai jos: (1) se reia **de la zero în noaptea 9→10, de la 19:00** (aceeași comandă; ca să nu se scrie peste `progres.csv`-ul parțial, propun dosarul de ieșire `lucru/laborator/S173_L3_t152_s1164_r2` — supraveghetorul confirmă sau schimbă până la 19:00); ziua nu mai pornesc nimic. `laborator-ocupat.txt` = LIBER. · 14:30: după confirmarea de la 14:15, **(1)_r2 `S173_L3_t152_s1164_r2`** pornește acum (laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa 449 MB / 29 °C), ~17:05; rândul de reluare adăugat în pre-înregistrare (ffb88ff). Pornită **14:29:38** (proces 13124, martor 24920, live 10956); argumentele = cele ale primei încercări, diferă doar `--iesire` (`_r2`) ✓. `laborator-ocupat.txt` = „S173 L3_t152_s1164_r2”.
- raport: docs/rapoarte/2026-12-09_1200_S173_l3_t152_s1164.md (partea (0)) · docs/rapoarte/2026-12-09_1305_S173_l3_oprita.md (oprirea lui (1))
- (anterior) stare: aprobat (supraveghetor, 9 dec 2026 08:15)
- tip: placă (2 rulări, fără proba de 3 minute — aceleași configurări au mers la S171) + procesor (pre-înregistrarea, ~15 min)
- fereastră: **oricând** — întâi **azi, 9 dec, ziua**; ultima pornire ziua: **(0) până la 12:55**, **(1) până la 15:50** (ca să se termine până la 18:30). Ce nu încape ziua rămâne `aprobat` pentru **noaptea 9→10, de la 19:00** (ultima pornire a unei rulări noaptea: 03:30).
- condițiile de pornire (la fiecare rulare): laboratorul LIBER, fără `porneste-test.txt` și fără `urmatorul-test.txt` noi, placa sub 1.000 MB și 50 °C (după o rulare aștepți 2–3 min să scadă); nu întrerupi testele OS; o rezervare din `RESURSE.md` are întâietate. O singură sarcină de placă.
- **probele OS au întâietate ziua:** tu nu oprești procese. Dacă centrul sau Adrian opresc o rulare (butonul STOP, chatul de pe workstation, o probă OS) și o găsești terminată fără cod 0: o scrii în raport „oprită pentru probă OS — nevalidă” (nimic șters), nu mai porni nimic ziua cât există `porneste-test.txt` / laboratorul nu e LIBER, iar rularea oprită se reia **de la zero** noaptea de la 19:00 (sarcina rămâne `in_lucru` cu nota, sau `aprobat` dacă n-a rulat nimic valid).
- durată maximă: **5 h 30** pentru ambele rulări (fiecare ≤ 3 h 15: 152 min antrenare + examene și martori)
- aprobat de: **Adrian** (hub `COMENZI.md` C-194, coada nr. 3 „a doua sămânță la bugetul lung, înainte de S172”, „da”-ul de repornire 9 dec 08:23 și nota centrului 08:30: „a doua sămânță la 152 min chiar azi”); în granițe oricum (granița 1: aceeași linie, aceeași unealtă, alt număr de sămânță; nimic nou în cod).
- de ce: S171 a dat „L3 se micșorează” (−0,0073), foarte aproape de granița cu „dispare” (−0,006), pe o singură sămânță. Adrian a hotărât la ședință (SG-7) că L3 intră în rețeta de bază (S172) doar după a doua sămânță la bugetul lung. Și (0) singură e utilă: cât zgomot dă sămânța la 152 min (S171 (0) = 1,3226).
- ce faci, în ordine:
  1. **Pre-înregistrarea `docs/preinregistrari/2026-12-09_l3_t152_s1164.md`**, scrisă și urcată ÎNAINTE de (0): întrebarea, comenzile exacte de mai jos, pragurile copiate întocmai, ghicitul meu (jos) și al tău. `python -m pytest` verde (dacă pică doar `test_interfata.py::test_clientul_din_afara_primeste_403` cu eroare de conexiune: îl rulezi singur, notezi; dacă trece singur, mergi mai departe) și SHA 21/21 înainte (`lucru/cascada/S173_proba/sha_inainte.json`, comparat cu `S171_proba/sha_dupa_L3_t152.json` sau cel mai nou SHA de după S171).
  2. **(0) `S173_A_t152_s1164` — fără L3**, sămânța **1164**, exact comanda S171 (0) cu alt număr de sămânță și alt dosar:
     `.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1164 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S173_A_t152_s1164`
     (verifici argumentele față de `lucru/laborator/S171_A_t152/rezultat.json`: diferă DOAR `samanta` (1163 → 1164) și `iesire` → altfel `oprit`.)
  3. **(1) `S173_L3_t152_s1164` — cu L3**, aceeași comandă + `--ferestre-trepte 128:0.2,256:0.6` și `--iesire lucru/laborator/S173_L3_t152_s1164` (față de (0) diferă doar aceste două; față de S171 (1) doar sămânța și dosarul). Se rulează **oricum** (nu depinde de (0)).
  4. **Verdictul, strict** — `g2 = română (1) − română (0)` pe sămânța 1164; `g1 = −0,00729` (S171: 1,31533 − 1,32262); media `ḡ = (g1 + g2) / 2`:
     - **„L3 se păstrează la 152 min”** dacă ḡ ≤ **−0,015** ȘI g2 < 0;
     - **„L3 ajută puțin, dar real”** dacă −0,015 < ḡ ≤ **−0,006** ȘI g2 ≤ **−0,003**;
     - **„L3 în zgomot la 152 min”** dacă nu e niciunul de mai sus și ḡ < **+0,006**;
     - **„L3 strică la 152 min”** dacă ḡ ≥ **+0,006**, sau dacă oricare martor al lui (1) e mai rău decât al lui (0) (sămânța 1164) cu mai mult de: `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017.
     Informativ (fără verdict): zgomotul de sămânță = (0) 1164 − (0) 1163 (1,3226) și (1) 1164 − (1) 1163 (1,3153); tabelul 38 / 76 / 152 min × fără / cu L3 × semințe.
  5. **Validitate** (pentru fiecare rulare): fără NaN; sub 83 °C și sub 7.000 MB pe toată durata; SHA înainte = după; simbolurile văzute ale lui (1) ≥ 97 % din ale lui (0) (și invers); pașii ca la S171 ±5 %: (0) între **47.971 și 53.021**, (1) între **48.456 și 53.556**. Altfel „nevalidă” (scrisă, fără reluare automată, afară de oprirea pentru probă OS de mai sus).
  6. `live_hub.py` în fundal la fiecare rulare, ca la S171. După fiecare rulare, ÎNAINTE de orice predare a plăcii: româna (cu părțile), `examen_bpb`, martorii (cod / numere / fabule / europarl), pașii și simbolurile (pe trepte la (1)), memoria max, °C; SHA după (`lucru/cascada/S173_proba/sha_dupa_<nume>.json`); rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S173_l3_t152_s1164.md`; coada; un rând sus în `plan/pentru_adrian.md`; commit + push. La sfârșit: pre-înregistrarea închisă cu verdictul, pytest verde, `gata`.
- **NU:** nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unealtă; nicio altă sămânță / rată / buget din proprie inițiativă; L3 NU intră încă în rețeta de bază / pachetul OS (S172 = decizia lui Adrian); niciun model din laborator în jurnal, interfață sau export; nimic descărcat; nimic șters.
- ghicitul supraveghetorului: (0) română ~1,323 (1,313–1,333; sămânța mișcă de obicei sub ±0,01); g2 ~−0,006 (−0,016 … +0,004) → „se păstrează” **4 %**, „ajută puțin, dar real” **46 %**, „în zgomot” **47 %**, „strică” **3 %**.
- pre-înregistrare: docs/preinregistrari/2026-12-09_l3_t152_s1164.md · raport: docs/rapoarte/<data>_<ora>_S173_l3_t152_s1164.md

### S172 — L3 („ferestre scurte întâi”, 128 → 256 → 512) în rețeta de bază a lui Kronos și în pachetul pentru antrenările în OS (C-183 A0)
- stare: **propus — necesită Adrian** (supraveghetor, 8 dec 2026 08:15). Executantul NU face S172.
- decizia lui Adrian la ședință (SG-7, `DECIZII.md` din hub, 8 dec 11:44): **„încă nu”** — întâi a doua sămânță la bugetul lung (= **S173**), apoi se hotărăște.
- unde suntem: L3 a ajutat la 38 min pe 2 semințe (−0,022 în medie), la 76 min −0,018, la 152 min −0,007 (o sămânță). Niciun martor stricat. Recomandarea supraveghetorului se scrie după S173.
- ce ar însemna (doar după „da”): fișa rețetei și `PACHET_OS.md` primesc treptele 128 → 256 → 512 (20 % / 40 % / 40 % din timp); antrenarea din OS trebuie să știe ferestre de lungime variabilă (de anunțat Cyber-GPU / OS prin hub). Pașii exacți îi scrie supraveghetorul după „da”. Textul întreg vechi: arhiva, „S172”.

---

## Ce urmează (C-194, ordinea din PLAN §7.3 — încă nu sunt sarcini)

- **(4) Nopți pline:** o singură sarcină pe noapte, cu toate rulările necondiționate care încap în 19:00–07:00, aprobată dinainte. Prima noapte plină o pune supraveghetorul după S173 (cel târziu la trecerea de 17:15, pentru noaptea în care placa e liberă).
- **(5) P1 (c) și poarta K1**, împreună cu OS (pragurile sunt scrise în S165 / `PACHET_OS.md`); când OS anunță în hub că antrenarea în OS e gata de probă.
- **(6) Textul despre placă** din `REGULI_CASCADA.md` → să trimită la `RESURSE.md` din hub: propunerea exactă e în `plan/pentru_adrian.md` (9 dec 08:15); se schimbă prin executant doar după „da”-ul lui Adrian pe acel text.

---

## Pe scurt: terminate recent (textul întreg în arhivă)

- **S171** gata (9 dec 01:30, verificat 02:15): 152 min, sămânța 1163 — fără L3 1,3226, cu L3 1,3153, g −0,0073 → „L3 se micșorează”.
- **S170** gata (8 dec 05:38): 76 min — 1,4153 / 1,3977, g −0,0176 → „L3 se păstrează la 76 min”.
- **S169** gata (8 dec 01:15): L5d (QK-norm) peste L3 la 38 min → „la fel (în zgomot)”; C-187 închisă.
- **S168** gata (7 dec): L3 la 38 min, 2 semințe → „ajută” (1,5008 față de 1,5281 pe 1163).
- **S167** gata (6 dec): L1 (răcire pe 20 %) → nu ajută. **S166 / S165 / S164 / S163 / S162 / S161 / S160** gata (5–7 dec).

## Parcate sau oprite demult (nu le ia nimeni fără o decizie nouă; textul întreg în arhivă)

- **S131** — „din text” de 3 ori, linia „24zcj”: în așteptare din 21 nov (pauza C-156; linia lungă de conversație rămâne pe pauză după SG-5).
- **S73** (Kronos își alege datele) și **S77** (Kronos mai mare, crescut din #477) — Kronos-Cod / C-60 / C-62 / C-64: parcate („lasă codul”, Adrian 16 nov; RAPORT ședință §3).
- **S3** (școala de cod, nivelul 0w) — `propus` din octombrie, parcat cu Kronos-Cod.
- Oprite și depășite de atunci (nu se reiau): S45, S52, S58, S77b, S77c, S77d, S83, S85, S97.
