# Pre-înregistrare: S184 — referința FĂRĂ bucăți la bugetul de noapte (304 min, rețeta 0, sămânța 1163)

<!-- scrisa: 2026-12-12T12:30:00 -->
*Scrisă la 2026-12-12 12:30, înainte de rulare (rularea pe placă pornește azi ziua, ultima pornire 13:10, gata înainte
de 18:30). După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a
ieșit” (python unelte/preinregistrare.py --inchide ref_fara_bucati_t304) și „Verdictul”.*

## Întrebarea

**Unde ajunge referința FĂRĂ faza pe bucăți (rețeta 0, K = 1) la bugetul de noapte (304 min), pe sămânța 1163?** Pragul
K1 de noapte (română ≤ 1,2601, S176) e făcut CU faza pe bucăți (S174 (0)). OS-ul rulează fără bucăți, iar la 2 h asta
costă ~0,02 (S181) — deci la noapte l-am judeca după un prag pe care nu-l poate atinge din motive cunoscute. S184 dă
perechea corectă: rețeta 0 la 304 min → pragurile K1 de noapte fără bucăți. Informativ: cât ajută faza pe bucăți la
noapte și cât aduce timpul fără bucăți.

(Sarcina S184 din `plan/coada.md`, REZERVA C-196; aprobată de supraveghetor în granițe — granița 1: aceeași linie de
model și aceeași rețetă 0 ca S181 / S182 / S183, doar mai multe ore — bugetul de noapte deja folosit la S174 / S178;
nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), azi 12 dec ziua (NU în noaptea 12→13, care e a OS-ului, și nu în fereastra de probe OS
  07:00–09:00). Condițiile verificate la 12:28: S183 gata și raportată (11:59); laboratorul LIBER
  (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără `porneste-test.txt` / `urmatorul-test.txt`, placa
  483 MB / 31 °C, niciun alt proces greu. O rulare pornită nu se oprește pentru o probă OS. `laborator-ocupat.txt` =
  „S184 R0_t304_s1163” cât rulează; martorul de memorie și `live_hub.py` în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S183_proba/sha_dupa_R0_t152_s1165.json` (`lucru/cascada/S184_proba/sha_inainte.json`,
  12 dec 12:29, „diferite: []”, C: 159,8 GB liberi).
- `pytest`: cel de la sfârșitul S183 (12 dec, **1730 trec / 1 sărit**, 573 s) e verde, iar de atunci nu s-a schimbat nimic
  din cod (singurele commituri după: raportul S183 și starea `in_lucru` în `plan/coada.md`) → ajunge acela, cum permite
  sarcina. pytest întreg din nou la sfârșit.
- Modelul rămâne doar în `lucru/laborator/S184_R0_t304_s1163` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S184 -- …`)

Comanda S181 așa cum a rulat-o executantul (`lucru/cascada/S181.json`, la fel S182 / S183), cu argumentele de buget ale
S174 (0) / S178 (`--minute 304 --minute-bucati 121.6 --incalzire-minute 15.2 --racire-minute 76`, adică cei 4 timpi × 2;
cu rețeta 0 faza pe bucăți nu se folosește) și `--iesire` nou; sămânța rămâne 1163:

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 304 --minute-bucati 121.6 --incalzire-minute 15.2 --racire-minute 76 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S184_R0_t304_s1163`

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR bugetul (minutele) și `iesire` →
altfel `oprit`. **Fără L3.**

## Pragurile (copiate întocmai din coadă, S184)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii în banda **53.266–58.874**
  (2 × 28.035 ± 5 %; fără bucăți viteza pe pas e aceeași tot timpul). Altfel „nevalidă” (scrisă, fără reluare
  automată). Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Pragurile K1 de noapte FĂRĂ bucăți** (doar dacă e validă) = rezultatul + marjele de noapte, ca la S176: română
  **+0,0062**, `examen_bpb` **+0,0085**, cod **+0,019**, numere **+0,021**, fabule **+0,017**. Le scriu în raport, în
  pre-înregistrare și în `docs/integrare_kronos/PACHET_OS.md` (secțiune nouă „noapte fără bucăți, S184”); pragurile cu
  bucăți rămân neschimbate.
- **Verdictele, strict (informative, nu schimbă nimic singure):**
  - **bucățile la noapte:** `b = română(S184) − 1,2539` (S174 (0)): **„faza pe bucăți ajută la noapte”** dacă
    b > +0,0062; **„faza pe bucăți în zgomot la noapte”** dacă −0,0062 ≤ b ≤ +0,0062; **„fără bucăți e mai bun la
    noapte”** dacă b < −0,0062.
  - **timpul fără bucăți:** `t = română(S184) − 1,3441` (S181): **„timpul aduce mult”** dacă t ≤ −0,050; **„timpul
    aduce puțin”** dacă −0,050 < t ≤ −0,0062; **„timpul în zgomot”** dacă t > −0,0062.

Cifrele de comparat:

| rulare | bucăți | buget | sămânța | română | `examen_bpb` | pași |
|---|---|---|---|---|---|---|
| S174 (0) `S174_A_t304` | da (121,6 min) | 304 min | 1163 | 1,2539 | 0,4178 | 96.007 (62.550 + 33.457) |
| S181 `S181_R0_t152_s1163` | nu | 152 min | 1163 | 1,3441 | 0,4608 | 28.035 |
| S182 / S183 (fără bucăți, 152 min) | nu | 152 min | 1164 / 1165 | 1,3409 / 1,3491 | 0,4593 / 0,4638 | 28.020 / 27.949 |

Pragul pentru verdicte, în cifre: „ajută la noapte” dacă S184 > **1,2601**; „în zgomot” dacă 1,2477–1,2601; „mai bun”
dacă < 1,2477. „Timpul aduce mult” dacă S184 ≤ **1,2941**; „puțin” dacă 1,2941 < S184 ≤ 1,3379; „în zgomot” peste 1,3379.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română **~1,280** (1,270–1,292); b **~+0,026** → „ajută la
noapte” **85 %**, „în zgomot” **13 %**, „fără bucăți mai bun” **2 %**; t **~−0,064** → „timpul aduce mult” **70 %**,
„puțin” **29 %**, „în zgomot” **1 %**.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S184 fără bucăți, 304 min, 1163 | ~1,278 (1,266–1,292) | ~0,436 | ~0,86 | ~0,50 | ~0,10 | ~56.000 |

- b ~+0,024 → „ajută la noapte” **82 %**, „în zgomot” **16 %**, „fără bucăți mai bun” **2 %**. De ce: la 152 min faza pe
  bucăți a adus 0,0215 (1,3441 − 1,3226); la 304 min modelul vede de două ori mai multe simboluri în ambele cazuri,
  dar cu bucăți face ~96.000 de pași față de ~56.000 → diferența de pași rămâne, deci aștept un câștig cam la fel.
- t ~−0,066 → „timpul aduce mult” **72 %**, „puțin” **27 %**, „în zgomot” **1 %**. De ce: cu bucăți, timpul × 2 a adus
  −0,0687 (S171 (0) → S174 (0)); fără bucăți aștept cam la fel.
- Pașii ~56.000 (≈ 1.844 pe 10 minute, ca S181–S183); memoria ~5.980–6.030 MB (urcă direct la ~6 GB, fără faza pe
  bucăți); temperatura ~64–66 °C; durata ~307 min cu examenele (pornire ~12:40 → ~17:50).

## Ce ar infirma așteptările

- b ≤ +0,0062 → faza pe bucăți nu mai ajută la noapte (spre deosebire de 2 h); atunci pragurile K1 de noapte cu și fără
  bucăți ar fi aproape la fel.
- t > −0,050 → fără bucăți timpul aduce mai puțin decât cu bucăți.
- Pași în afara 53.266–58.874 → viteza pe pas nu e aceeași tot timpul (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar minutele și `iesire` diferă); în log trebuie
  să scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii (și pe 10 minute), memoria max, °C; SHA după
  (`lucru/cascada/S184_proba/sha_dupa_R0_t304_s1163.json`); b și t; pragurile K1 de noapte fără bucăți în raport, aici
  și în `docs/integrare_kronos/PACHET_OS.md`; rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul
  `docs/rapoarte/<data>_<ora>_S184_ref_fara_bucati_t304.md`; `--inchide ref_fara_bucati_t304` + Verdictul; pytest
  verde; coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / amestec /
  sămânță; fără L3; niciun pachet OS nou din S184; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-12 17:59, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Rularea e în laborator, nu în jurnal — cifrele din `lucru/laborator/S184_R0_t304_s1163/rezultat.json`.)

`S184_R0_t304_s1163` a mers 12:30:18 → 17:34:44, **cod 0**. Română **1,2756** (wikipedia 1,0871, web 1,3750, cărți
1,3968), `examen_bpb` **0,4324**, cod 0,8987, numere 0,5049, fabule 0,1031, europarl 0,8436. Pași **55.876** (toți pe
„simboluri”), 686.604.288 simboluri văzute; placa max **6.033 MB / 65 °C**; fără NaN; SHA 21/21 înainte = după
(`lucru/cascada/S184_proba/sha_dupa_R0_t304_s1163.json`, „diferite: []”). Față de S181 diferă doar `minute`,
`minute_bucati`, `incalzire_minute`, `racire_minute` (= cele ale S174 (0)) și `iesire` (plus `setari_model.incalzire_secunde`
/ `racire_secunde`, care decurg din ele) → **VALIDĂ**.

## Verdictul

- **Validitate:** cod 0 ✓, fără NaN ✓, 65 °C < 83 ✓, 6.033 MB < 7.000 ✓, SHA ✓, pași 55.876 în 53.266–58.874 ✓ → validă.
- **Pragurile K1 de noapte FĂRĂ bucăți** (vs `S184_R0_t304_s1163`): română **≤ 1,2818**, `examen_bpb` **≤ 0,4409**, cod
  **≤ 0,9177**, numere **≤ 0,5259**, fabule **≤ 0,1201**. Pragurile cu bucăți (S176) rămân neschimbate.
- **Bucățile la noapte:** b = 1,2756 − 1,2539 = **+0,0217** > +0,0062 → **„faza pe bucăți ajută la noapte”**.
- **Timpul fără bucăți:** t = 1,2756 − 1,3441 = **−0,0685** ≤ −0,050 → **„timpul aduce mult”**.
- Ghicitul supraveghetorului (română ~1,280, b ~+0,026, t ~−0,064) și al meu (~1,278, b ~+0,024, t ~−0,066): ambele
  verdicte potrivite; româna a ieșit cu ~0,003–0,004 mai bună decât am ghicit. `examen_bpb` 0,4324 (ghicit ~0,436), cod
  0,8987 (ghicit ~0,86 — mai slab decât ghicitul meu), pași 55.876 (ghicit ~56.000).
