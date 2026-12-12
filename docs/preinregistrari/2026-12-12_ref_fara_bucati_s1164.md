# Pre-înregistrare: S182 — a doua sămânță (1164) a referinței FĂRĂ bucăți la 152 min (rețeta 0)

<!-- scrisa: 2026-12-12T00:23:00 -->
*Scrisă la 2026-12-12 00:23, înainte de rulare (rularea pe placă pornește în noaptea 11→12, ultima pornire 03:45). După ce
rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide ref_fara_bucati_s1164) și „Verdictul”.*

## Întrebarea

**Cât mișcă sămânța nota la referința FĂRĂ faza pe bucăți (rețeta 0, K = 1) la 152 min?** Pragurile K1 fără bucăți
(S181, în `docs/integrare_kronos/PACHET_OS.md`) folosesc marjele măsurate pe semințele CU bucăți (română +0,0062). Fără
faza pe bucăți zgomotul sămânței poate fi altul; o a doua sămânță (1164) spune dacă marja +0,0062 e potrivită și pentru
treapta de 2 h din OS, care va rula fără bucăți.

(Sarcina S182 din `plan/coada.md`, REZERVA C-196; aprobată de supraveghetor în granițe — granița 1: aceeași linie de
model, aceeași rețetă 0 ca S181, doar alt număr de sămânță; nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), noaptea 11→12, după S181 (gata, validă, raportată 22:40). Condițiile verificate la 00:22:
  laboratorul LIBER (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără `porneste-test.txt` /
  `urmatorul-test.txt`, placa 424 MB / 37 °C, niciun alt proces greu; ultimul test OS (3A bis, 22:56:54) încheiat —
  Windows e înapoi. O rulare pornită nu se oprește pentru o probă OS. `laborator-ocupat.txt` = „S182 R0_t152_s1164” cât
  rulează; martorul de memorie și `live_hub.py` în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S181_proba/sha_dupa_R0_t152_s1163.json` (`lucru/cascada/S182_proba/sha_inainte.json`,
  12 dec 00:22, „diferite: []”, C: 155,6 GB liberi); `pytest` întreg pornit 00:22 (rezultatul în raport; rularea pornește
  doar după pytest verde).
- Modelul rămâne doar în `lucru/laborator/S182_R0_t152_s1164` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S182 -- …`)

Comanda S181 așa cum a rulat-o executantul (`lucru/cascada/S181.json`), cu `--samanta 1164` și `--iesire` nou:

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1164 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S182_R0_t152_s1164`

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR `samanta` și `iesire` → altfel `oprit`.
**Fără L3.**

## Pragurile (copiate întocmai din coadă, S182)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii ±5 % față de S181 (28.035 →
  **26.634–29.436**). Altfel „nevalidă” (scrisă, fără reluare automată). Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictul, strict** — `d = |română(S182) − română(S181)|`, cu română(S181) = **1,3441**:
  - **„marja K1 fără bucăți acoperă sămânța”** dacă d ≤ **0,0062**;
  - **„marja K1 fără bucăți e la limită”** dacă 0,0062 < d ≤ **0,0124**;
  - **„marja K1 fără bucăți e prea strânsă”** dacă d > 0,0124.
  Informativ: `examen_bpb` (marja 0,0085) și martorii (cod 0,019, numere 0,021, fabule 0,017), la fel. Pragurile K1 din
  S181 **NU se schimbă din S182**; la „la limită” / „prea strânsă” scriu o propunere în raport — o decide Adrian.

Cifrele S181 (sămânța 1163, fără bucăți), de comparat: română 1,3441 (wikipedia 1,1609 · web 1,4464 · cărți 1,4548),
`examen_bpb` 0,4608, cod 0,9476, numere 0,5315, fabule 0,1154; 28.035 pași; 5.982 MB / 65 °C.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** d **~0,002** (0–0,006) → „acoperă” **85 %**, „la limită”
**12 %**, „prea strânsă” **3 %**.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S181 fără bucăți, 1163 (reper) | 1,3441 | 0,4608 | 0,9476 | 0,5315 | 0,1154 | 28.035 |
| S182 fără bucăți, 1164 | ~1,345 (1,338–1,352) | ~0,461 | ~0,95 | ~0,53 | ~0,115 | ~28.000 |

- d ~0,003 → „acoperă” **80 %**, „la limită” **17 %**, „prea strânsă” **3 %**. De ce: cu bucăți, la 152 min, semințele
  1163 / 1164 / 1165 / 1166 au dat 1,3226 / 1,3225 / 1,3238 / 1,3260 (max − min 0,0035); fără faza pe bucăți toată
  ordinea datelor e pe aceeași fază, deci zgomotul ar trebui să fie de același ordin.
- Pașii ~28.000 (≈ 1.844 pe 10 minute, ca S181); memoria ~5.980 MB; temperatura ~63–66 °C; durata ~155 min cu examenele
  (pornire ~00:40 → ~03:15).

## Ce ar infirma așteptările

- d > 0,0062 → zgomotul sămânței fără bucăți e mai mare decât cu bucăți; marja K1 fără bucăți ar trebui lărgită (propunere
  pentru Adrian, pragurile din S181 rămân neschimbate din S182).
- Pași în afara 26.634–29.436 → viteza diferă între rulări identice afară de sămânță (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar `samanta`, `iesire` diferă); în log trebuie să
  scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii (și pe 10 minute), memoria max, °C; SHA după
  (`lucru/cascada/S182_proba/sha_dupa_R0_t152_s1164.json`); rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul
  `docs/rapoarte/<data>_<ora>_S182_ref_fara_bucati_s1164.md`; `--inchide ref_fara_bucati_s1164` + Verdictul; pytest verde;
  coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / buget /
  amestec; fără L3; niciun pachet OS nou din S182; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-12 03:29, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

Rularea de laborator (în afara jurnalului Kronos, `lucru/laborator/S182_R0_t152_s1164/rezultat.json`): pornită 00:33:08,
încheiată 03:05:36, cod 0. Română **1,3409** (wikipedia 1,1573 · web 1,4406 · cărți 1,4554), `examen_bpb` **0,4593**,
cod 0,9514, numere 0,5289, fabule 0,1143, europarl 0,9276; 28.020 pași; 5.981 MB / 65 °C; fără NaN; SHA 21/21 identic
(`lucru/cascada/S182_proba/sha_dupa_R0_t152_s1164.json`, „diferite: []”); argumentele = S181 afară de `samanta`, `iesire`.

## Verdictul

*Scris la 2026-12-12 03:40, strict după pragurile de mai sus.*

- **Validitate:** cod 0 ✓; fără NaN ✓; 65 °C < 83 ✓; 5.981 MB < 7.000 ✓; SHA înainte = după ✓; pași 28.020 în
  26.634–29.436 ✓ → **VALIDĂ**.
- d = |1,3409 − 1,3441| = **0,0032 ≤ 0,0062** → **„marja K1 fără bucăți acoperă sămânța”**.
- Informativ: `examen_bpb` −0,0015 (marja 0,0085), cod +0,0038 (0,019), numere −0,0026 (0,021), fabule −0,0011 (0,017) —
  toți sub marje. Pragurile K1 din S181 rămân cum sunt; nicio propunere de schimbare.
- Față de ghicituri: supraveghetorul d ~0,002 (0–0,006), eu ~0,003 (română ~1,345 în 1,338–1,352) — amândouă în bandă;
  română a ieșit puțin mai bună decât S181, nu mai slabă cum ghiceam.
