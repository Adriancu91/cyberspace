# Raportul de dimineață — 8 decembrie 2026

Scris de Claude Code (sarcina „Kronos raport dimineata”, fără om de față), 8 decembrie 2026, 06:51.

## Pe scurt

- Noaptea a fost **plină și curată**: workstation-ul a rămas în Windows, iar executantul a rulat pe placă trei sarcini la rând, de la 19:29 la 05:16. Toate s-au terminat bine (fără erori, fără căderi).
- **S168 (L3 = „ferestre scurte întâi”) — CONFIRMAT pe două semințe.** Româna 1,5008 și 1,5052, față de 1,5281 / 1,5218 fără L3. Cel mai mare câștig de până acum la 38 de minute.
- **S169 (QK-norm peste L3) — „la fel (în zgomot)”.** Româna 1,4964 față de 1,5008; pragul pentru „ajută” era 1,4948. Nu strică, dar nici nu adaugă destul. Seria de idei C-187 e închisă.
- **S170 (L3 la antrenare de două ori mai lungă, 76 min) — „L3 se păstrează”.** Cu L3 româna 1,3977, fără L3 1,4153 (câștig −0,0176; pragul era −0,015 → trece, la limită).
- **Surpriza nopții:** doar dublarea timpului de antrenare a coborât româna de la 1,5281 la 1,4153. Toți ghiciserăm în jur de 1,505.
- **Teste: 1725 trec, 1 sărit, 1 picat** — cel picat e unul cunoscut ca instabil (`test_interfata.py`, eroare de conexiune); rulat imediat singur, trece (39 din 39 în fișierul lui). Detalii mai jos.
- Placa video e liberă (424 MB, 28 °C). CONTINUUM doar observă („repaus”). Copia Git e curată și la zi cu GitHub — problema de ieri cu commitul dublat nu mai există.
- N-a fost examen de conversație, deci nu sunt cele 20 de răspunsuri de verificat.

La toate notele de mai jos, **mai mic înseamnă mai bine** (sunt „biți pe octet”: cât de surprins e modelul de textul adevărat).

## Ce a rulat noaptea

### 1. S168 — L3, ferestre scurte întâi, 38 de minute (19:29 → 21:35, terminată bine)

Ce s-a încercat: în primele 20 % din timp modelul învață pe bucăți scurte de text (128 de simboluri), până la 60 % pe 256, apoi pe 512 ca de obicei. Restul identic cu referința S160.

| rulare | română | examen engleză | cod | numere | fabule |
|---|---:|---:|---:|---:|---:|
| **S168 (1), cu L3, sămânța 1163** | **1,5008** | 0,5229 | 1,0906 | 0,5818 | 0,1479 |
| **S168 (2), cu L3, sămânța 1164 (confirmarea)** | **1,5052** | 0,5229 | 1,0827 | 0,5832 | 0,1467 |
| S160 (3), fără L3, sămânța 1163 | 1,5281 | 0,5359 | 1,1110 | 0,5949 | 0,1531 |
| S160 (4), fără L3, sămânța 1164 | 1,5218 | 0,5336 | 1,1139 | 0,5927 | 0,1508 |

- (1) „ajută” (pragul 1,5221), (2) „confirmat” (pragul 1,5188). Toți martorii mai buni. Placa max 6.038 MB / 62 °C la probă; fișierele importante neschimbate (21/21).
- Pre-înregistrarea `docs/preinregistrari/2026-12-07_l3_ferestre.md` era deja închisă de executant, cu verdictul. Raport: `docs/rapoarte/2026-12-07_2030_S168_l3_ferestre.md`.

### 2. S169 — QK-norm peste L3, 38 de minute (23:59 → 00:41, terminată bine)

Ce s-a încercat: aceeași rulare ca S168 (1), plus o „normare” a întrebărilor și cheilor din atenție (o mică schimbare în felul în care modelul compară cuvintele între ele).

| rulare | română | examen engleză | cod | numere | fabule |
|---|---:|---:|---:|---:|---:|
| **S169, L3 + QK-norm, sămânța 1163** | **1,4964** | 0,5212 | 1,0806 | 0,5801 | 0,1465 |
| S168 (1), doar L3 (referința) | 1,5008 | 0,5229 | 1,0906 | 0,5818 | 0,1479 |
| prag „ajută” | ≤ 1,4948 | ≤ 0,5314 | ≤ 1,1098 | ≤ 0,6025 | ≤ 0,1648 |
| prag „strică” | ≥ 1,5068 | | | | |

- Verdict: **„la fel (în zgomot)”**. Câștigul (−0,0044) e cât diferența obișnuită între două semințe (S168: 1,5008 vs 1,5052). Confirmarea nu s-a rulat, cum cerea regula.
- Validă: 0 erori numerice, max 6.553 MB / 64 °C (puțin peste L3 singur, dar sub limita de 7.000), 21/21 fișiere neschimbate.
- Pre-înregistrarea `docs/preinregistrari/2026-12-07_l5d_qknorm.md` deja închisă, cu verdictul. Raport: `docs/rapoarte/2026-12-08_0115_S169_l5d_qknorm.md`.

### 3. S170 — L3 la buget dublu, 76 de minute (02:40 → 05:16, terminată bine)

Ce s-a încercat: două rulări de 76 de minute (de două ori mai lungi), aceeași sămânță 1163: (0) fără L3 și (1) cu L3. Întrebarea: câștigul L3 rămâne și când modelul învață mai mult timp?

| rulare | română | examen engleză | cod | numere | fabule | pași |
|---|---:|---:|---:|---:|---:|---:|
| **(1) cu L3, 76 min** | **1,3977** | 0,4770 | 0,9974 | 0,5449 | 0,1223 | 24.718 |
| **(0) fără L3, 76 min** | **1,4153** | 0,4829 | 1,0087 | 0,5483 | 0,1269 | 24.572 |
| S168 (1) cu L3, 38 min | 1,5008 | 0,5229 | 1,0906 | 0,5818 | 0,1479 | 12.345 |
| S160 (3) fără L3, 38 min | 1,5281 | 0,5359 | 1,1110 | 0,5949 | 0,1531 | 12.331 |

- Pragurile scrise dinainte: „se păstrează” dacă diferența ≤ −0,015 și martorii nu sunt mai răi; „se micșorează” între −0,015 și −0,006; „strică” la ≥ +0,006.
- Diferența: 1,3977 − 1,4153 = **−0,0176** → **„L3 se păstrează la 76 min”**. Toți martorii mai buni cu L3. Am verificat eu verdictul față de pragurile din pre-înregistrare: se potrivește.
- Ambele rulări valide: 0 erori numerice, max 6.047 MB / 64 °C, 21/21 fișiere neschimbate, pașii ≈ dublul celor de la 38 min (cum cerea regula).
- Câștigul L3 la 76 min (−0,018) e cam ⅔ din cel de la 38 min (−0,027 pe aceeași sămânță) — deci L3 nu e doar un truc „de început”, dar se mai micșorează puțin cu timpul.
- Pre-înregistrarea `docs/preinregistrari/2026-12-08_l3_t76.md` deja închisă, cu verdictul. Raport: `docs/rapoarte/2026-12-08_0530_S170_l3_t76.md`.

### Pre-înregistrările

Toate cele trei pre-înregistrări ale nopții (`l3_ferestre`, `l5d_qknorm`, `l3_t76`) aveau deja „Ce a ieșit” și „Verdictul”, scrise de executant. N-am avut ce închide.

## Restul nopții

- **Executantul** (`lucru/executant_coada.log`): după S170 (05:39) a mai trecut la 05:58 și 06:28 — nimic `aprobat` în coadă, n-a pornit nimic. Singura sarcină apropiată e S77 („aprobat de Adrian, cu condiție”), pe care corect n-a atins-o, fiindcă pașii ei îi scrie supraveghetorul.
- **Supraveghetorul** a verificat S168 (23:15) și S169 (02:15); verificarea S170 e programată la 08:15.
- **CONTINUUM** (`lucru/continuum_ws/`): ciclul 14606 la 06:35, „repaus” — placa e a executantului, nu pornește nimic, doar observă.
- **Jurnalul de experimente** (`lucru/jurnal/experimente.jsonl`): neschimbat din 21 noiembrie (rulările de laborator nu scriu acolo; asta e normal).
- **Placa video acum:** 424 MB folosiți din 8.192, 28 °C, 1 % ocupată — liberă.
- **Git:** copia locală e pe `main`, identică cu GitHub (50a0284). Commitul dublat de ieri nu mai e.

## Examenul de conversație

Noaptea asta n-a fost examen de conversație (ultimele sunt din 21 noiembrie). Nu sunt cele 20 de răspunsuri de verificat.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest` (pe procesor, 06:41–06:50) → **1725 trec, 1 sărit, 1 picat** (8 min 54 s).

- Testul picat: `teste/test_interfata.py::test_clientul_din_afara_primeste_403`, cu eroare de conexiune (`ConnectionAbortedError`). Testul verifică că un calculator din afară e refuzat de interfața Kronos.
- E un test cunoscut ca instabil: a mai picat la fel pe 27 octombrie, iar singur trecea.
- L-am rulat imediat încă o dată, doar fișierul lui: **39 din 39 trec**. Executantul avusese 1726 trec / 1 sărit la 05:35, cu același cod.
- Nu l-am reparat și n-am schimbat nimic (regula e să nu ocolesc testele pe ascuns).

## Ce aștept de la tine

1. **Decizia principală: L3 intră în rețeta de bază a lui Kronos (și în pachetul OS)?** Rezultatele spun „da”: a ajutat pe două semințe la 38 de minute și s-a păstrat la 76 de minute. Supraveghetorul te întreabă după verificarea de la 08:15. Eu nu pornesc nimic.
2. **De gândit:** antrenarea de două ori mai lungă a adus mult mai mult decât orice truc încercat (−0,113 față de −0,018 de la L3). Poate merită ca următorul pas să fie bugete mai mari, nu încă o idee mică.
3. **Testul instabil `test_clientul_din_afara_primeste_403`:** a picat a doua oară în ~6 săptămâni, doar în rularea completă. Nu e urgent, dar dacă vrei să nu mai apară în rapoarte, spune-i supraveghetorului să-l pună în coadă ca sarcină de reparat.
4. Opțional: fișierul rătăcit `--help` din rădăcina proiectului se poate șterge.

Nimic nu arată stricat în Kronos: toate rulările din noapte sunt valide, iar singurul test picat trece când e rulat singur.
