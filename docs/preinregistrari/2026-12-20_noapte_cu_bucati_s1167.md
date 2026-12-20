# Pre-înregistrare: S210 — rețeta CU bucăți la 304 min (rețeta 1), sămânța 1167

<!-- scrisa: 2026-12-20T17:31:00 -->
*Scrisă la 2026-12-20 17:31, înainte de rulare (noaptea 20→21 dec: prima pornire 19:00, ultima 01:30). După ce rularea a
început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide noapte_cu_bucati_s1167) și „Verdictul”.*

## Întrebarea

**Pică și noaptea sămânța care a picat la 2 ore?** La 152 min cu bucăți, sămânța 1167 a depășit pragul (S205: 1,3300 față
de 1,3288). Pragul K1 de noapte cu bucăți (română ≤ 1,2601), cu care se va judeca pasul 1.9 din OS, a ținut pe patru
semințe (S174, S178 de două ori, S203), dar nu a fost încercat pe 1167. Nu există pereche fără bucăți la 304 min pentru
sămânța asta, deci rularea nu măsoară câștigul fazei pe bucăți.

(Sarcina S210 din `plan/coada.md`, rezerva C-196, aprobată de supraveghetor în granițe — granița 1: aceeași linie de
model, rețeta 1, comanda S203 cu altă sămânță; nimic nou în cod. E întrebarea sarcinii S208, retrasă pe 18 dec fără să
pornească: nu există nicio cifră din ea.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), în noaptea 20→21 dec. S209 a trecut din OS din prima, deci noaptea nu e amânată
  (supraveghetorul, coada, 20 dec 17:20).
- Văzut la 17:28: Windows pornit din 14:46:59, laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa
  465 MB / 31 °C, niciun proces greu, C: 147,6 GB liberi.
- **Chiar înainte de pornire se verifică din nou toate condițiile din sarcină:** `git pull`, în „ACUM” nu scrie că noaptea
  e a OS-ului sau „S210 amânată”; Windows pornit de cel puțin 30 de minute; laboratorul LIBER, fără bilete; placa sub
  1.000 MB și 50 °C; pe C: cel puțin 40 GB; nicio notare (S209 / S199) în același timp.
- `laborator-ocupat.txt` = „S210 A_t304_s1167” cât rulează; martorul de memorie și `live_hub.py` (cu citirea urgenței)
  în fundal, ca la S203.
- Înainte: SHA 21/21 = `lucru/cascada/S207_proba/sha_dupa_A_t152_s1168.json` (`lucru/cascada/S210_proba/sha_inainte.json`,
  „diferite: []”).
- `pytest`: cel din raportul de dimineață de azi (**1744 trec / 1 sărit**); de atunci nu s-a schimbat nimic din cod
  (`git diff --stat 9c8fa29 HEAD`: doar fișiere din `plan/` și `docs/`) → ajunge acela, cum permite sarcina. pytest întreg
  din nou la sfârșit.
- Modelul rămâne doar în `lucru/laborator/S210_A_t304_s1167` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S210 -- …`)

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 304 --minute-bucati 121.6 --incalzire-minute 15.2 --racire-minute 76 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1167 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S210_A_t304_s1167`

Față de `lucru/laborator/S203_A_t304_s1166/rezultat.json` au voie să difere DOAR sămânța (și urma ei în `setari_model`) și
`iesire` → altfel `oprit`. **Fără L3.**

## Pragurile (copiate întocmai din coadă, S210)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii în **91.207–100.807**. Altfel
  „nevalidă”, scrisă, fără reluare automată. Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictul, strict** (pe nota la română), două rânduri:
  - **pragul:** română ≤ **1,2601** → **„Windows trece 5 din 5 la noapte”**; peste → **„Windows trece 4 din 5 la
    noapte”**.
  - **sămânța:** `d5 = max − min` dintre 1,2539 / 1,2538 / 1,2536 / 1,2534 și S210: **„marja acoperă sămânța”** dacă
    d5 ≤ 0,0062; **„la limită”** dacă 0,0062 < d5 ≤ 0,0124; **„prea strânsă”** dacă d5 > 0,0124.
  - Informativ: media și abaterea standard pe cinci semințe; `examen_bpb`, cod, numere, fabule, europarl. **Pragurile K1
    (1,3503 / 1,2818 / 1,3288 / 1,2601 / 1,2276) NU se schimbă din S210**; dacă iese peste prag sau „prea strânsă”, scriu
    o propunere în raport; hotărăște Adrian.

Cifrele de comparat (toate cu bucăți, 304 min):

| rulare | sămânța | română | `examen_bpb` | cod | numere | fabule | europarl | pași |
|---|---|---|---|---|---|---|---|---|
| S174 (0) | 1163 | 1,2539 | 0,4178 | 0,8859 | 0,4864 | 0,1001 | 0,8150 | 96.007 |
| S178 (0) | 1164 | 1,2538 | 0,4178 | 0,8854 | 0,4875 | 0,0996 | 0,8138 | 97.314 |
| S178 (1) | 1165 | 1,2536 | 0,4203 | 0,8938 | 0,4888 | 0,0990 | 0,8135 | 97.308 |
| S203 | 1166 | 1,2534 | 0,4192 | 0,8821 | 0,4907 | 0,1002 | 0,8137 | 97.566 |

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română **~1,255** (1,251–1,260); „5 din 5” ~95 %; „acoperă
sămânța” ~93 %; ~97.000 de pași, ~6.055 MB / ~65 °C.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S210 cu bucăți, 1167 | ~1,2555 (1,252–1,260) | ~0,419 | ~0,887 | ~0,489 | ~0,100 | ~97.200 |

- „5 din 5” **95 %**, „4 din 5” **5 %**. De ce: la 2 ore, 1167 a fost cea mai slabă sămânță, dar la 304 min cele patru
  semințe de până acum diferă cu doar 0,0005, iar pragul e la 0,0062 peste cea mai slabă dintre ele.
- „acoperă sămânța” **93 %**, „la limită” **6 %**, „prea strânsă” **1 %**.
- Memoria ~6.055 MB; temperatura ~65 °C; ~5 h 10 cu examenele.

## Ce ar infirma așteptările

- română > 1,2601 → sămânța 1167 pică și la 304 min, iar pragul de noapte poate pica și în OS doar din sămânță.
- d5 > 0,0062 → cele patru semințe apropiate au fost noroc.
- Pași în afara 91.207–100.807 → viteza diferă față de S178 / S203 (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate față de `S203_A_t304_s1166` (doar `samanta`, `iesire` diferă); în log trebuie să scrie
  „rețeta (1)”.
- După rulare, **înainte de orice altceva**: SHA după (`lucru/cascada/S210_proba/sha_dupa_A_t304_s1167.json`), cifrele
  scurte în coadă + push, `laborator-ocupat.txt` = LIBER.
- Apoi: d5, media și abaterea; rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul
  `docs/rapoarte/<data>_<ora>_S210_cu_bucati_t304_s1167.md`; `--inchide noapte_cu_bucati_s1167` + Verdictul; pytest verde;
  coada `gata`; un rând în `plan/de_la_executant.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, unelte, examen, paznic, jurnal; nicio altă rată / amestec / sămânță; fără L3;
  niciun pachet OS; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-21 00:30, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

| rulare | buget | bucăți | sămânța | română | wiki / web / cărți | `examen_bpb` | cod | numere | fabule | europarl | pași |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **S210** | 304 | da | 1167 | **1,2557** | 1,0630 / 1,3566 / 1,3806 | **0,4183** | 0,8841 | 0,4889 | 0,0994 | 0,8146 | **96.883** |

- Validitate: cod 0 (18:59:18 → 00:03:47); fără NaN în `progres.csv` (304 rânduri); vârf 6.093 MB / 65 °C (martorul:
  6.088 MB / 65 °C); SHA 21/21 identic după (`lucru/cascada/S210_proba/sha_dupa_A_t304_s1167.json`); pași 96.883 în
  91.207–100.807 (63.364 pe bucăți + 33.519 pe simboluri); argumentele față de `S203_A_t304_s1166`: diferă doar `samanta`
  (și în `setari_model`) și `iesire`; în log „rețeta (1)”. → **VALIDĂ**. (Abaterea de la pornire, cu 42 s înainte de
  19:00, e scrisă în coadă și acceptată de supraveghetor; nu e condiție de validitate.)
- Pragul: 1,2557 ≤ 1,2601 (cu 0,0044 sub).
- d5 = max − min (1,2539 / 1,2538 / 1,2536 / 1,2534 / 1,2557) = 1,2557 − 1,2534 = **0,0023** (exact: 0,00235).
- Informativ, pe cinci semințe: media **1,2541**, abaterea standard (n − 1) **0,0009**. S210 e cea mai slabă dintre cele
  cinci, cu 0,0018 peste următoarea (1,2539).
- Față de ghicit: româna 1,2557 în ambele ferestre (supraveghetorul ~1,255, 1,251–1,260; eu ~1,2555, 1,252–1,260);
  pașii 96.883 (ghicit ~97.000 / ~97.200); memoria 6.093 MB (ghicit ~6.055); 65 °C cum ghicisem; `examen_bpb` 0,4183
  (~0,419), cod 0,8841 (~0,887), numere 0,4889 (~0,489), fabule 0,0994 (~0,100).

## Verdictul

- **Pragul: „Windows trece 5 din 5 la noapte”** — română 1,2557 ≤ 1,2601.
- **Sămânța: „marja acoperă sămânța”** — d5 = 0,0023 ≤ 0,0062.

Pragurile K1 (1,3503 / 1,2818 / 1,3288 / 1,2601 / 1,2276) nu se schimbă din S210. Nu e nevoie de nicio propunere.
Sămânța 1167, care a picat la 2 ore (S205: 1,3300 > 1,3288), trece la noapte, dar rămâne cea mai slabă și aici.
