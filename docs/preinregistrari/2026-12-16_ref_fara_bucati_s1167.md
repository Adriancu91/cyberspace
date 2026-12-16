# Pre-înregistrare: S197 — a cincea sămânță (1167) a referinței FĂRĂ bucăți la 152 min (rețeta 0)

<!-- scrisa: 2026-12-16T06:00:00 -->
*Scrisă la 2026-12-16 06:00, înainte de rulare (rularea pe placă pornește imediat după, ultima pornire 15:45).
După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide ref_fara_bucati_s1167) și „Verdictul”.*

## Întrebarea

**Cât de sigur e pragul K1 de 2 h (română ≤ 1,3503) pentru Windows, în ziua probei 1.6?** Pe patru semințe fără bucăți
(S181 / S182 / S183 / S185) cea mai slabă rulare (S183, 1,3491) trece pragul la doar 0,0012. A cincea sămânță (1167)
arată dacă zgomotul rămâne 0,0082 și dacă Windows trece pragul 5 din 5.

(Sarcina S197 din `plan/coada.md`, REZERVA C-196 / C-201 p.4; aprobată de supraveghetor în granițe — granița 1: aceeași
linie de model, aceeași rețetă 0 ca S181 / S182 / S183 / S185, doar alt număr de sămânță; nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), azi 16 dec, imediat după S196 (gata 05:42, cifrele urcate în c7a25c0). Condițiile
  verificate la 05:58–06:00: laboratorul LIBER (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără
  `porneste-test.txt` / `urmatorul-test.txt`, placa 436 MB / 31 °C, niciun alt proces greu, C: 148 GB liberi.
  Rezervarea OS a căzut (centrul, 04:55, scris de supraveghetor în coadă la 05:15). O rulare pornită nu se oprește
  pentru o probă OS. `laborator-ocupat.txt` = „S197 R0_t152_s1167” cât rulează; martorul de memorie și `live_hub.py`
  (cu citirea urgenței) în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S196_proba/sha_dupa_R0_t608_s1163.json` (`lucru/cascada/S197_proba/sha_inainte.json`,
  16 dec 06:00, „diferite: []”, C: 158,5 GB liberi după unealtă).
- `pytest`: cel de la sfârșitul S196 (16 dec, **1744 trec / 1 sărit**, 587,80 s, `lucru/cascada/S196_proba/pytest_final.txt`)
  e verde, iar de atunci nu s-a schimbat nimic din cod (`git diff --stat c7a25c0 HEAD`: doar `plan/coada.md`) → ajunge
  acela, cum permite sarcina. pytest întreg din nou la sfârșit.
- Modelul rămâne doar în `lucru/laborator/S197_R0_t152_s1167` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S197 -- …`)

Comanda S181 / S182 / S183 / S185 așa cum a rulat-o executantul (`lucru/cascada/S185.json`), cu `--samanta 1167` și
`--iesire` nou:

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1167 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S197_R0_t152_s1167`

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR `samanta` (și urma ei în
`setari_model`) și `iesire` → altfel `oprit`. **Fără L3.**

## Pragurile (copiate întocmai din coadă, S197)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii în **26.634–29.436** (±5 % față
  de S181). Altfel „nevalidă”, scrisă, fără reluare automată. Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictele, strict** (semințele: 1,3441 / 1,3409 / 1,3491 / 1,3448 + S197):
  - **zgomotul:** `d5 = max − min` al românei pe cele cinci semințe. **„zgomotul rămâne 0,0082”** dacă româna S197 e în
    1,3409–1,3491; altfel **„zgomotul e mai mare”**, cu d5 scris.
  - **pragul:** **„Windows trece 5 din 5”** dacă româna S197 ≤ 1,3503; **„Windows trece 4 din 5”** dacă româna S197 > 1,3503.
  Informativ: media și abaterea standard pe cinci semințe; `examen_bpb` (marja 0,0085) și martorii (cod 0,019, numere
  0,021, fabule 0,017). **Pragul 1,3503 e hotărât de Adrian (15 dec 11:09) și NU se schimbă din S197**, oricum iese;
  nici regula pentru 1.6. La „4 din 5” scriu cifra clar în raport, iar ce facem cu ea hotărăște Adrian.

Notă (a mea, nu schimbă regula de mai sus): dacă româna S197 iese exact pe un capăt al intervalului 1,3409–1,3491,
d5 rămâne 0,0082 → „rămâne”.

Cifrele de comparat (fără bucăți, 152 min):

| rulare | sămânța | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|---|
| S181 | 1163 | 1,3441 | 0,4608 | 0,9476 | 0,5315 | 0,1154 | 28.035 |
| S182 | 1164 | 1,3409 | 0,4593 | 0,9514 | 0,5289 | 0,1143 | 28.020 |
| S183 | 1165 | 1,3491 | 0,4638 | 0,9531 | 0,5298 | 0,1158 | 27.949 |
| S185 | 1166 | 1,3448 | 0,4627 | 0,9423 | 0,5293 | 0,1155 | 27.940 |

Media pe patru semințe 1,3447, abaterea standard 0,0034, d4 = 0,0082. Pragul K1 la 2 h: 1,3503.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română **~1,345** (1,339–1,351); „rămâne 0,0082” ~67 %;
„5 din 5” ~92 %; ~27.990 de pași, ~6.010 MB / ~65 °C.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S197 fără bucăți, 1167 | ~1,345 (1,338–1,352) | ~0,462 | ~0,949 | ~0,530 | ~0,115 | ~27.990 |

- „rămâne 0,0082” **70 %**, „mai mare” **30 %**; „5 din 5” **93 %**, „4 din 5” **7 %**. De ce: patru semințe au media
  1,3447 și abaterea ~0,0034; intervalul 1,3409–1,3491 e cam ±1,2 abateri în jurul mediei (~75 % dacă e normal, puțin
  mai puțin cu o abatere estimată din 4); pragul 1,3503 e la ~+1,65 abateri (~95 %).
- Memoria ~6.000 MB; temperatura ~63–66 °C; durata ~155 min cu examenele (pornire ~06:02 → ~08:40).

## Ce ar infirma așteptările

- Româna S197 sub 1,3409 sau peste 1,3491 → zgomotul fără bucăți e mai mare decât 0,0082.
- Româna S197 peste 1,3503 → și Windows ar rata pragul K1 de 2 h pe o sămânță din cinci.
- Pași în afara 26.634–29.436 → viteza diferă între rulări identice afară de sămânță (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar `samanta`, `iesire` diferă); în log trebuie să
  scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii, memoria max, °C; SHA după
  (`lucru/cascada/S197_proba/sha_dupa_R0_t152_s1167.json`); d5, media și abaterea standard pe cinci semințe; rândul în
  `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S197_ref_fara_bucati_s1167.md`;
  `--inchide ref_fara_bucati_s1167` + Verdictul; pytest verde; coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus
  în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / buget /
  amestec; fără L3; niciun pachet OS din S197; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-16 09:00, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Rularea e din laboratorul datelor, nu intră în jurnalul Kronos — de aceea „niciun experiment” mai sus.)
`lucru/laborator/S197_R0_t152_s1167/rezultat.json`, rulată 06:00:14 → 08:32:39, cod 0:

| rulare | sămânța | română | `examen_bpb` | cod | numere | fabule | europarl | pași |
|---|---|---|---|---|---|---|---|---|
| **S197** | 1167 | **1,3400** (1,34001) | 0,4595 | 0,9452 | 0,5284 | 0,1150 | 0,9181 | 27.993 |

Wikipedia / web / cărți: 1,1561 / 1,4406 / 1,4538. Placa max 6.002 MB / 65 °C; fără NaN; SHA 21/21 înainte = după
(`lucru/cascada/S197_proba/sha_dupa_R0_t152_s1167.json`, „diferite: []”); argumentele = S181 afară de `samanta` și
`iesire` → **validă**. Pe cinci semințe: 1,3441 / 1,3409 / 1,3491 / 1,3448 / 1,3400 → media **1,3438**, abaterea
standard **0,0036**, d5 = 1,3491 − 1,3400 = **0,0091** (pe valorile exacte 0,0090).

## Verdictul

*Scris la 2026-12-16 09:00, strict după pragurile de mai sus.*

- **zgomotul:** româna S197 = 1,3400 e **sub** 1,3409, deci în afara intervalului 1,3409–1,3491 → **„zgomotul e mai
  mare”**, d5 = **0,0091** (față de 0,0082 pe patru semințe). A ieșit în partea bună (cea mai bună notă din cinci).
- **pragul:** 1,3400 ≤ 1,3503 → **„Windows trece 5 din 5”** (rezerva cea mai mică rămâne S183, 0,0012).
- Informativ: `examen_bpb` d5 0,0045 (marja 0,0085), cod 0,0107 (0,019), numere 0,0031 (0,021), fabule 0,0015
  (0,017) — toți sub marje. Pragul 1,3503 nu se schimbă din S197.
- Ghicitul: supraveghetorul și eu ~1,345, „rămâne” 67 % / 70 % → greșit (în partea bună); „5 din 5” 92 % / 93 % → corect.
