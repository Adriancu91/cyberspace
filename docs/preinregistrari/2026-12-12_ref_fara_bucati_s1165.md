# Pre-înregistrare: S183 — a treia sămânță (1165) a referinței FĂRĂ bucăți la 152 min (rețeta 0)

<!-- scrisa: 2026-12-12T08:59:00 -->
*Scrisă la 2026-12-12 08:59, înainte de rulare (rularea pe placă pornește azi ziua, de la 09:00, ultima pornire 15:45).
După ce rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide ref_fara_bucati_s1165) și „Verdictul”.*

## Întrebarea

**Cât mișcă sămânța nota la referința FĂRĂ faza pe bucăți (rețeta 0, K = 1) la 152 min, pe trei semințe?** Pragurile K1
cu bucăți au marjele măsurate pe 3–4 semințe; cu S181 (1163) + S182 (1164) + S183 (1165), pragurile fără bucăți (pe care
le va folosi treapta de 2 h din OS) au la fel trei semințe. Marja de verificat: română +0,0062.

(Sarcina S183 din `plan/coada.md`, REZERVA C-196; aprobată de supraveghetor în granițe — granița 1: aceeași linie de
model, aceeași rețetă 0 ca S181 / S182, doar alt număr de sămânță; nimic nou în cod.)

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), azi 12 dec ziua (NU în noaptea 12→13, care e a OS-ului). Condițiile verificate la 08:58:
  laboratorul LIBER (`C:\Kronos\cyber-test\laborator-ocupat.txt` = „LIBER”), fără `porneste-test.txt` /
  `urmatorul-test.txt`, placa 467 MB / 31 °C, niciun alt proces greu; ultimul test OS (P6-442, pornit 07:11:52) încheiat —
  Windows e înapoi. O rulare pornită nu se oprește pentru o probă OS. `laborator-ocupat.txt` = „S183 R0_t152_s1165” cât
  rulează; martorul de memorie și `live_hub.py` în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S182_proba/sha_dupa_R0_t152_s1164.json` (`lucru/cascada/S183_proba/sha_inainte.json`,
  12 dec 08:59, „diferite: []”, C: 159,2 GB liberi).
- `pytest`: cel de la sfârșitul S182 (12 dec, **1730 trec / 1 sărit**, 566 s) e verde, iar de atunci nu s-a schimbat nimic
  din cod (`git diff --stat ed646b8 HEAD`: doar raportul de dimineață, `plan/coada.md`, `plan/pentru_adrian.md` și arhiva
  lui) → ajunge acela, cum permite sarcina. pytest întreg din nou la sfârșit.
- Modelul rămâne doar în `lucru/laborator/S183_R0_t152_s1165` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S183 -- …`)

Comanda S181 / S182 așa cum a rulat-o executantul (`lucru/cascada/S182.json`), cu `--samanta 1165` și `--iesire` nou:

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1165 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S183_R0_t152_s1165`

Față de `lucru/laborator/S181_R0_t152_s1163/rezultat.json` au voie să difere DOAR `samanta` și `iesire` → altfel `oprit`.
**Fără L3.**

## Pragurile (copiate întocmai din coadă, S183)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după; pașii ±5 % față de S181 (28.035 →
  **26.634–29.436**). Altfel „nevalidă” (scrisă, fără reluare automată). Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictul, strict** — `d3 = max − min` al românei pe semințele valide fără bucăți (S181, S182, S183):
  - **„marja K1 fără bucăți acoperă sămânța”** dacă d3 ≤ **0,0062**;
  - **„marja K1 fără bucăți e la limită”** dacă 0,0062 < d3 ≤ **0,0124**;
  - **„marja K1 fără bucăți e prea strânsă”** dacă d3 > 0,0124.
  Informativ: `examen_bpb` (marja 0,0085) și martorii (cod 0,019, numere 0,021, fabule 0,017), la fel; media pe semințe.
  Pragurile K1 din S181 **NU se schimbă din S183**; la „la limită” / „prea strânsă” scriu o propunere în raport — o decide
  Adrian.

Cifrele de comparat (fără bucăți, 152 min):

| rulare | sămânța | română | wikipedia | web | cărți | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|---|---|---|---|
| S181 | 1163 | 1,3441 | 1,1609 | 1,4464 | 1,4548 | 0,4608 | 0,9476 | 0,5315 | 0,1154 | 28.035 |
| S182 | 1164 | 1,3409 | 1,1573 | 1,4406 | 1,4554 | 0,4593 | 0,9514 | 0,5289 | 0,1143 | 28.020 |

Acum (două semințe) max − min = 0,0032. Ca d3 să treacă de 0,0062, S183 trebuie să iasă sub **1,3379** sau peste **1,3471**.

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** d3 **~0,003** (0–0,007) → „acoperă” **80 %**, „la limită”
**17 %**, „prea strânsă” **3 %**.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| S183 fără bucăți, 1165 | ~1,343 (1,337–1,350) | ~0,460 | ~0,95 | ~0,53 | ~0,115 | ~28.000 |

- d3 ~0,004 → „acoperă” **78 %**, „la limită” **19 %**, „prea strânsă” **3 %**. De ce: cu bucăți, la 152 min, patru
  semințe au dat max − min 0,0035; fără bucăți primele două diferă cu 0,0032. Cu bucăți, sămânța 1165 a ieșit cea mai
  slabă din primele trei (1,3238 față de 1,3226 / 1,3225), deci aștept S183 puțin peste media S181 / S182.
- Pașii ~28.000 (≈ 1.844 pe 10 minute, ca S181 / S182); memoria ~5.980 MB; temperatura ~63–66 °C; durata ~155 min cu
  examenele (pornire ~09:10 → ~11:45).

## Ce ar infirma așteptările

- d3 > 0,0062 → zgomotul sămânței fără bucăți e mai mare decât cu bucăți; marja K1 fără bucăți ar trebui lărgită
  (propunere pentru Adrian; pragurile din S181 rămân neschimbate din S183).
- Pași în afara 26.634–29.436 → viteza diferă între rulări identice afară de sămânță (nevalidă).
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Argumentele verificate după pornire față de `S181_R0_t152_s1163` (doar `samanta`, `iesire` diferă); în log trebuie să
  scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii (și pe 10 minute), memoria max, °C; SHA după
  (`lucru/cascada/S183_proba/sha_dupa_R0_t152_s1165.json`); d3 și media pe trei semințe; rândul în
  `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S183_ref_fara_bucati_s1165.md`;
  `--inchide ref_fara_bucati_s1165` + Verdictul; pytest verde; coada `gata`; `laborator-ocupat.txt` = LIBER; un rând sus
  în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unelte; nicio altă rată / buget /
  amestec; fără L3; niciun pachet OS nou din S183; nimic descărcat, nimic șters; nimic pe `CYBERDATE` sau pe stick.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-12 11:59, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Rularea e din laborator, deci nu intră în jurnalul Kronos — de aceea „niciun experiment”.) Cifrele, din
`lucru/laborator/S183_R0_t152_s1165/rezultat.json`: rularea 09:00:25 → 11:32:54, **cod 0**; română **1,3491**
(1,34906; wikipedia 1,1705, web 1,4502, cărți 1,4554); `examen_bpb` 0,4638; cod 0,9531, numere 0,5298, fabule 0,1158,
europarl 0,9236; pași **27.949** (în 26.634–29.436), ~1.839 / 10 min; placa max 6.028 MB / 65 °C; fără NaN; SHA 21/21
înainte = după (`lucru/cascada/S183_proba/sha_dupa_R0_t152_s1165.json`, „diferite: []”); argumentele = S181 afară de
`samanta` și `iesire` → **VALIDĂ**.

## Verdictul

Româna pe trei semințe fără bucăți: 1,3441 (S181) / 1,3409 (S182) / **1,3491** (S183) → **d3 = 1,3491 − 1,3409 = 0,0082**
(exact 0,00819). 0,0062 < 0,0082 ≤ 0,0124 → **„marja K1 fără bucăți e la limită”**. Media pe trei semințe 1,3447.

Informativ (toate sub marjele lor): `examen_bpb` d3 0,0045 (≤ 0,0085), cod 0,0054 (≤ 0,019), numere 0,0026 (≤ 0,021),
fabule 0,0015 (≤ 0,017).

Așteptările mele (d3 ~0,004, „acoperă” 78 %) și ale supraveghetorului (d3 ~0,003, „acoperă” 80 %) **NU s-au potrivit**:
sămânța 1165 a ieșit mai slabă decât am ghicit (1,3491 față de ~1,343), mai ales pe wikipedia (+0,010 față de S181).
Pragurile K1 din S181 **nu se schimbă din S183**; propunerea pentru Adrian e în raport.
