# Pre-înregistrare: S185 — a patra sămânță (1166) a referinței FĂRĂ bucăți la 152 min (rețeta 0)

<!-- scrisa: 2026-12-13T09:29:00 -->
*Scrisă la 2026-12-13 09:29, înainte de rulare (rularea pe placă pornește azi ziua, ultima pornire 15:45).
După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide ref_fara_bucati_s1166) și „Verdictul”.*

## Întrebarea

**Zgomotul sămânței fără faza pe bucăți (rețeta 0, K = 1) la 152 min e cu adevărat ~0,008, sau S183 (1165) a fost un
capăt rar?** S183 a dat d3 = 0,0082 pe trei semințe („la limită”); marjele cu bucăți sunt măsurate pe patru semințe
(S180). A patra sămânță (1166) dă cifra de care are nevoie Adrian ca să aleagă între variantele (1) / (2) / (3) din
raportul S183 (`docs/rapoarte/2026-12-12_1159_S183_ref_fara_bucati_s1165.md`).

(Sarcina S185 din `plan/coada.md`, REZERVA C-196; aprobată de supraveghetor în granițe — granița 1: aceeași linie de
model, aceeași rețetă 0 ca S181 / S182 / S183, doar alt număr de sămânță; nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), azi 13 dec ziua. Condițiile verificate la 09:28: laboratorul LIBER
  (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără `porneste-test.txt` / `urmatorul-test.txt`, placa 467 MB /
  30 °C, niciun alt proces greu; S184 gata și raportată (12 dec 17:59). O rulare pornită nu se oprește pentru o probă OS.
  `laborator-ocupat.txt` = „S185 R0_t152_s1166” cât rulează; martorul de memorie și `live_hub.py` în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S184_proba/sha_dupa_R0_t304_s1163.json` (`lucru/cascada/S185_proba/sha_inainte.json`,
  13 dec 09:28, „diferite: []”, C: 159,5 GB liberi).
- `pytest`: cel de la sfârșitul S184 (12 dec, **1730 trec / 1 sărit**, 542,62 s, `lucru/cascada/S184_proba/pytest_final.txt`)
  e verde, iar de atunci nu s-a schimbat nimic din cod (`git diff --stat 48eb833 HEAD`: doar documente în
  `docs/integrare_kronos/` (S186, S187), raportul de dimineață, `plan/coada.md`, `plan/pentru_adrian.md` și arhiva lui) →
  ajunge acela, cum permite sarcina. pytest întreg din nou la sfârșit.
- Modelul rămâne doar în `lucru/laborator/S185_R0_t152_s1166` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S185 -- …`)

Comanda S181 / S182 / S183 așa cum a rulat-o executantul (`lucru/cascada/S183.json`), cu `--samanta 1166` și `--iesire` nou:

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1166 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S185_R0_t152_s1166`

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR `samanta` și `iesire` → altfel `oprit`.
**Fără L3.**

## Pragurile (copiate întocmai din coadă, S185)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii ±5 % față de S181
  (**26.634–29.436**). Altfel „nevalidă” (scrisă, fără reluare automată). Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictul, strict** — `d4 = max − min` al românei pe semințele valide fără bucăți (S181, S182, S183, S185):
  - **„zgomotul fără bucăți e ~0,008 (S183 nu e un capăt rar)”** dacă d4 > 0,0082 sau dacă româna S185 e în afara
    intervalului 1,3409–1,3491;
  - **„zgomotul fără bucăți rămâne 0,0082”** dacă româna S185 e în 1,3409–1,3491 (d4 = 0,0082).
  Plus, informativ: abaterea standard pe patru semințe și media; `examen_bpb` (marja 0,0085) și martorii (cod 0,019,
  numere 0,021, fabule 0,017), la fel; media cu bucăți (1,3237) minus media fără bucăți. Pragurile K1 din S181 **NU se
  schimbă din S185**; scriu în raport cum arată variantele (1) / (2) / (3) din S183 cu a patra sămânță — o decide Adrian.

Notă (a mea, nu schimbă regula de mai sus): cele două ramuri se citesc după cum cade româna S185 față de intervalul
1,3409–1,3491; dacă iese exact pe un capăt, d4 rămâne 0,0082 → a doua ramură.

Cifrele de comparat (fără bucăți, 152 min):

| rulare | sămânța | română | wikipedia | web | cărți | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|---|---|---|---|
| S181 | 1163 | 1,3441 | 1,1609 | 1,4464 | 1,4548 | 0,4608 | 0,9476 | 0,5315 | 0,1154 | 28.035 |
| S182 | 1164 | 1,3409 | 1,1573 | 1,4406 | 1,4554 | 0,4593 | 0,9514 | 0,5289 | 0,1143 | 28.020 |
| S183 | 1165 | 1,3491 | 1,1705 | 1,4502 | 1,4554 | 0,4638 | 0,9531 | 0,5298 | 0,1158 | 27.949 |

Media pe trei semințe 1,3447; cu bucăți (S180, patru semințe) media 1,3237, max − min 0,0035.

Variantele din S183 (pentru citirea de la sfârșit): (1) prag 1,3441 + 0,0082 = 1,3523; (2) media + 0,0082; (3) pragul
rămâne 1,3503. Cu a patra sămânță voi scrie: media pe patru, d4, câte semințe trec sub fiecare variantă.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română **~1,345** (1,339–1,351); „rămâne 0,0082” **65 %**,
„S183 nu e capăt rar / mai mare” **35 %**.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S185 fără bucăți, 1166 | ~1,345 (1,338–1,352) | ~0,461 | ~0,951 | ~0,530 | ~0,115 | ~28.000 |

- „rămâne 0,0082” **70 %**, „~0,008 / mai mare” **30 %**. De ce: trei semințe stau în 1,3409–1,3491 cu media 1,3447;
  dacă abaterea reală e ~0,004, o a patra sămânță cade în interval cam de 2 ori din 3. Cu bucăți, sămânța 1166 a ieșit
  cea mai slabă din patru (1,3260), deci aștept S185 puțin peste medie.
- Pașii ~28.000 (≈ 1.840 pe 10 minute, ca S181–S183); memoria ~6.000 MB; temperatura ~63–66 °C; durata ~155 min cu
  examenele (pornire ~09:35 → ~12:10).

## Ce ar infirma așteptările

- Româna S185 sub 1,3409 sau peste 1,3491 → zgomotul fără bucăți e cel puțin ~0,008 (sau mai mare); S183 nu era un
  capăt rar.
- Pași în afara 26.634–29.436 → viteza diferă între rulări identice afară de sămânță (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar `samanta`, `iesire` diferă); în log trebuie să
  scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii (și pe 10 minute), memoria max, °C; SHA după
  (`lucru/cascada/S185_proba/sha_dupa_R0_t152_s1166.json`); d4, media și abaterea standard pe patru semințe; media cu
  bucăți − media fără bucăți; variantele (1)/(2)/(3); rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul
  `docs/rapoarte/<data>_<ora>_S185_ref_fara_bucati_s1166.md`; `--inchide ref_fara_bucati_s1166` + Verdictul; pytest verde;
  coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / buget /
  amestec; fără L3; niciun pachet OS nou din S185; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-13 12:29, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Corect: rularea e în laborator, nu în jurnalul Kronos.) Cifrele din `lucru/laborator/S185_R0_t152_s1166/rezultat.json`
(comparate cu `lucru/cascada/S185_proba/dupa.py`):

| | S181 (1163) | S182 (1164) | S183 (1165) | **S185 (1166)** | d4 | media | ab. std. |
|---|---|---|---|---|---|---|---|
| **română** | 1,3441 | 1,3409 | 1,3491 | **1,3448** | **0,0082** | 1,3447 | 0,0034 |
| `examen_bpb` | 0,4608 | 0,4593 | 0,4638 | 0,4627 | 0,0045 | 0,4616 | 0,0020 |
| cod | 0,9476 | 0,9514 | 0,9531 | 0,9423 | 0,0107 | 0,9486 | 0,0048 |
| numere | 0,5315 | 0,5289 | 0,5298 | 0,5293 | 0,0026 | 0,5299 | 0,0011 |
| fabule | 0,1154 | 0,1143 | 0,1158 | 0,1155 | 0,0015 | 0,1152 | 0,0007 |
| pași | 28.035 | 28.020 | 27.949 | 27.940 | | | |

Rulare 09:30:22 → 12:02:51, cod 0; fără NaN; 6.017 MB / 65 °C; SHA 21/21 înainte = după; pași 27.940 în
26.634–29.436; argumentele = S181 afară de `samanta` și `iesire`; în log „rețeta (0) … K = 1” → **VALIDĂ**.

## Verdictul

Româna S185 = **1,3448** (exact 1,34482), în intervalul 1,3409–1,3491; d4 = 1,3491 − 1,3409 = **0,0082** →
**„zgomotul fără bucăți rămâne 0,0082”**. Informativ: media pe patru 1,3447, abaterea standard 0,0034; `examen_bpb`
d4 0,0045 (< 0,0085) și martorii (cod 0,0107 < 0,019, numere 0,0026 < 0,021, fabule 0,0015 < 0,017) sub marje; media
cu bucăți (1,3237) − media fără bucăți (1,3447) = **−0,0210**. Pragurile K1 din S181 NU se schimbă din S185.
Ghicitul s-a potrivit: supraveghetorul ~1,345 („rămâne” 65 %), eu ~1,345 („rămâne” 70 %). Raportul:
`docs/rapoarte/2026-12-13_1229_S185_ref_fara_bucati_s1166.md`.
