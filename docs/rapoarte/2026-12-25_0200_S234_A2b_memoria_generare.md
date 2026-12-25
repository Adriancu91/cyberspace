# S234 — A-2b: memoria numărată la GENERARE, pe modelul nopții 1 a brațului A (doar procesor)

*Scris de executant la 25 dec 2026, 02:00. Sarcina S234 din `plan/coada.md` (aprobată de supraveghetor, 24 dec 14:20,
în granițe; rândul „ADĂUGAT 18:20” cu brațele F1 / F2). Pre-înregistrarea:
`docs/preinregistrari/2026-12-24_a2b_memoria_generare.md` (scrisă 23:16, urcată `fff7954` înainte de orice generare;
închisă acum, cu „Ce a ieșit” și „Verdictul”).*

## Pe scurt (pentru Adrian)

La S229, tabelul de memorie T1 a scăzut nota la română cu 3,05 %. Întrebarea de acum: **când Kronos scrie singur cu
tabelul pornit, începe să recite textul de învățare sau să se repete?** Răspunsul, după pragurile scrise dinainte:
**nu — „memoria nu strică”**, nici la alegerea celui mai probabil simbol (argmax), nici la temperatura 0,8. Pe modelul
mic al Echipei 25 tabelul făcea recitare masivă; la Kronos (model mare, λ = 0,07) creșterea e mică: bucata cea mai
lungă copiată din textul de învățare +10 % la argmax, răspunsurile cu bucăți lungi 50 → 53 din 200.

Un rezultat negativ, la fel de clar: cele două „frâne” propuse de Echipa 25 (F1, F2, contextul scurt) **pierd aproape
tot câștigul la notă** (−0,46 % și −0,32 % în loc de −3,05 %). Cum T1 simplu nu strică, frânele nu sunt necesare la
Kronos. **Legarea memoriei rămâne hotărârea ta**; nu ai nimic de făcut acum.

## Ce a rulat

- Comanda (prin cascadă, proces 14836, 24 dec 23:26:42 → 25 dec 01:36:17, **cod 0**, 2 h 09 min 29 s):
  `.venv/Scripts/python -X utf8 unelte/a2b_memoria_generare.py ruleaza --model lucru/os/S228_bratA/model.pt --sha b10f71f0…b901
  --sha-kgr 98c154eb…08a7 --pachet lucru/pachet_os/S225_A_v1_t304 --sir lucru/bucati/w2conv_kc1_be12 --vazute 2807136
  --iesire lucru/a2/s234.json --procese 8 --pana-la 06:50`. Jurnalul: `lucru/cascada/S234.log`.
- Doar procesor (`CUDA_VISIBLE_DEVICES=-1`); **placa neatinsă** (la 01:58: 336 MB, 32 °C, nimic pe ea).
- Modelul: `lucru/os/S228_bratA/model.pt`, SHA-256 `b10f71f0a7a7c7265a8c5e11e92143211867db969f098681393517ee1527b901`
  **înainte și după** (neschimbat); `model.kgr` `98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7` ✓.
- Tabelul T1, numărat **întreg** (toate contextele, ordinele 1–4), din aceleași 2.807.136 ferestre ca la S229
  (`ferestre.bin` `8e516596…80b5`): 9,42 GB pe disc în `lucru/a2/s234_lucru/tabel/`, suma
  `11a274fe3f06f1941d33394870deaaebae90b6e8dd24de446e2f1e15cc7fa9d3`, 548 s pe 8 procese. Mărimi: ordinul 1 16.294
  contexte / 10,1 mil. perechi; 2: 10,1 mil. / 83,0 mil.; 3: 83,0 mil. / 201,0 mil.; 4: 200,9 mil. / 296,4 mil.
- **Verificarea înainte de generare:** cu tabelul întreg, nota la română = **S229 exact** (1,1440494116 fără tabel,
  1,1091821752 cu λ = 0,07; identic la toate cifrele).
- Începuturile: 200 (proba, sha `a9056b48…af35`) și 100 de reglaj (sha `f52bf672…78c5a`), la pas egal, din cele 3 texte
  de română ale notării; 32 de simboluri început + 96 generate.
- Durate: fiecare braț 4,5–5 min (200 × 96 simboluri); reglajul frânei 9 × 2,3 min = 11 min; verificarea exactă 545 s;
  EC-1 2 × ~2,3 min.
- RAM: unealta nu scrie vârful; tabelul întreg are 9,4 GB pe disc (citit prin memorie mapată). Nicio problemă văzută.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nimic în datele de învățare; nu am scris în hub.

## Verificarea măsurii (a)

Metoda prin hash (bucăți de 1–16 simboluri, apoi lanțuri) comparată cu o **căutare exactă** pe o felie de 20 mil.
simboluri (799.346.029 … 819.346.029, 108.687 ferestre văzute întregi), pe 25 de răspunsuri (20 din T1 λ 0,07 argmax +
5 continuări adevărate): **25 din 25 egale** (de ex. 17 = 17, 32 = 32, 19 = 19, 12 = 12). Măsura (a) e verificată.

## Reglajul frânei (100 de începuturi de reglaj, F1 la argmax)

| frâna | a2 | a1 | pași în care memoria a tăcut (din 9.600) |
|---|---|---|---|
| k4m1 | 25 | 10,98 | 759 |
| k4m2 | 25 | 10,90 | 1.115 |
| k4m3 | 25 | 10,90 | 1.479 |
| k3m1 | 25 | 10,98 | 380 |
| k3m2 | 24 | 10,86 | 600 |
| **k3m3 (aleasă)** | **24** | **10,74** | 770 |
| k2m1 | 25 | 10,98 | 66 |
| k2m2 | 25 | 10,98 | 94 |
| k2m3 | 25 | 10,98 | 132 |

După regula scrisă înainte (cel mai mic a2, apoi cel mai mic a1): **k3m3**. Diferențele între frâne sunt foarte mici
(1 răspuns la a2). La F1 pe cele 200, memoria a tăcut în 1.620 din 19.200 de pași la argmax (8,4 %).

## Cifrele (200 de începuturi)

| brațul | a1 (cea mai lungă bucată copiată, medie) | a2 (răspunsuri cu bucată ≥ 13) | b (repetări 4 × 3) | c (din primele 8) |
|---|---|---|---|---|
| memoria oprită, argmax | 12,28 | 50 | 15 | 0,89 |
| **T1 λ 0,07, argmax** | 13,535 (+10,2 %) | 53 (+6,0 %) | 17 (+2) | 0,905 |
| F1 (c2 + frâna k3m3), argmax | 12,795 (+4,2 %) | 54 (+8,0 %) | 15 (0) | 0,885 |
| F2 (c2), argmax | 12,75 (+3,8 %) | 53 (+6,0 %) | 15 (0) | 0,885 |
| T1 λ 0,2, argmax (doar cifră) | 16,085 (+31,0 %) | 75 (+50 %) | 8 (−7) | 0,915 |
| memoria oprită, 0,8 (seria 1 / 2 → media) | 10,025 / 10,20 → 10,11 | 27 / 35 → 31,0 | 1 / 2 → 1,5 | 0,78 |
| **T1 λ 0,07, 0,8** | 10,26 / 9,89 → 10,075 (−0,4 %) | 29 / 21 → 25,0 (−19 %) | 1 / 2 → 1,5 (0) | 0,80 |
| F1, 0,8 | 10,89 / 10,055 → 10,47 (+3,6 %) | 37 / 26 → 31,5 (+1,6 %) | 1 / 1 → 1,0 | 0,76 |
| F2, 0,8 | 10,185 / 9,925 → 10,055 (−0,6 %) | 30 / 21 → 25,5 (−18 %) | 1 / 1 → 1,0 | 0,76 |
| continuarea adevărată (reper) | 12,255 | 63 | 0 | 8 |

**Zgomotul** (jumătățile pare / impare cu memoria oprită; la 0,8 și seria 1 față de 2): argmax a1 0,64, a2 4, b 2;
la 0,8 a1 0,43, a2 8, b 2.

**Biți pe octet la română** (pe textul adevărat, cele 3 texte): model singur 1,144049; T1 λ 0,07 **1,109182 (−3,05 %,
= S229)**; F2 (c2) **1,138749 (−0,46 %)**; F1 (c2 + frâna aplicată și la notare) **1,140414 (−0,32 %)**.

**EC-1, argmax (pasul 8, doar cifre):** λ = 0 → N2 50 / 200, N4 153 / 200 (= S228 ✓, deci bucla e aceeași);
λ = 0,07 → **N2 51, N4 153**.

## Verdictul (strict după pragul de la pasul 7)

| brațul | argmax | temperatura 0,8 |
|---|---|---|
| **T1 λ 0,07** | **memoria nu strică** (a1 +10,2 %, a2 +6,0 % < o treime; b +2 ≤ 4) | **memoria nu strică** (a1, a2 scad; b 0) |
| **F1** | **memoria nu strică** (+4,2 %, +8,0 %; b 0) | **memoria nu strică** (+3,6 %, +1,6 %; b −0,5) |
| **F2** | **memoria nu strică** (+3,8 %, +6,0 %; b 0) | **memoria nu strică** (−0,6 %, −18 %; b −0,5) |

λ = 0,2 e doar cifră: acolo a1 urcă cu 31 % (aproape de pragul de o treime) și a2 cu 50 % — peste prag ar fi fost
„strică” la a2. Deci λ mai mare începe să recite; λ = 0,07 (cel ales la S229) nu.

## Ce am învățat (citirea mea, nu verdict)

1. **Kronos recită deja singur, cam cât textul adevărat.** Fără memorie, la argmax, bucata cea mai lungă copiată din
   textul de învățare e în medie 12,3 simboluri — exact cât are și continuarea adevărată (12,3). Iar continuările
   adevărate, deși „nevăzute la învățare”, au bucăți de ≥ 13 simboluri comune cu textul de învățare în 63 din 200
   (n-am citit care sunt; probabil formule comune — liste, date calendaristice, titluri de secțiuni; poate se leagă de nota centrului despre articolele Wikipedia
   create automat). Măsura „recitării” are deci un fond mare care nu ține de memorie.
2. **Argmax-ul se învârte și fără memorie** (15 din 200 cu repetări; exemplu: „Lista țărilor după populație” iar și iar,
   până la capătul celor 96 de simboluri). Memoria nu schimbă asta (17 la T1, 15 la F1 / F2). La 0,8 repetările aproape dispar (1–2).
3. **Contextul scurt c2 strică folosul memoriei**: păstrează doar ~15 % din câștig (−0,46 % față de −3,05 %). Pe modelul
   mic al Echipei 25 c2 păstra câștigul; la Kronos nu. Câștigul T1 vine aproape tot din ordinele 3–4 (contextele lungi).
4. **Predicția mea**: verdictul a ieșit cum am scris („nu strică” la ambele), dar cifrele nu: am ghicit a1 ≈ 10 / a2 ≈ 50
   / b ≈ 40 la argmax fără memorie (a ieșit 12,3 / 50 / 15), la 0,8 a2 ≈ 10 (a ieșit 31), continuarea adevărată a2 ≈ 15
   (a ieșit 63), λ = 0,2 a2 ≈ 110 (a ieșit 75), (c) ≈ 3 / 8 (a ieșit ~0,9). N2 / N4 ± 3 a ieșit (51 / 153).

Trei exemple (începutul 0, 1, 2; primele ~300 de litere) sunt în `lucru/a2/s234.json` la `exemple`: memoria oprită și
T1 dau același text la începutul 0 și 1 („Lista țărilor după populație…” repetat, „Asociația Foștilor Medici…”
repetat); la 2, T1 schimbă revista („Luceafărul” în loc de „Viața Românească”) și tot se repetă.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" -q`: **1810 trec, 1 sărit** (8 min 52 s), la fel ca
înainte de pornire (`fff7954`). Nimic de cod schimbat în rularea asta.

## Ce rămâne / ce urmează

- `laborator-ocupat.txt` = LIBER (02:00); în laborator nu e `urmatorul-test.txt` / `porneste-test.txt`.
- Pe disc rămân `lucru/a2/s234_lucru/tabel/` (9,42 GB, tabelul întreg) și bucățile intermediare din
  `lucru/a2/s234_lucru/tabel_bucati/` — nu le-am șters (ștergerea e a ta). Tabelul întreg poate fi refolosit la S235
  (aceeași sumă) dacă supraveghetorul vrea.
- Următoarea în coadă: **S235** (memoria la mărime, doar procesor), apoi S227. O pornește trecerea următoare.
- De la tine: nimic acum. Legarea memoriei numărate rămâne hotărârea ta; datele de până acum (S229 + S234) spun:
  câștig −3,05 % la notă și nicio stricăciune la scris la λ = 0,07.
