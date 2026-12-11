# Pre-înregistrare: S181 — rularea de referință în Windows la 152 min FĂRĂ faza pe bucăți (rețeta 0, sămânța 1163) + pachetul ei pentru OS

<!-- scrisa: 2026-12-11T16:02:00 -->
*Scrisă la 2026-12-11 16:02, înainte de rulare (rularea pe placă pornește cel mai devreme la 19:00, noaptea 11→12). După ce
rularea a început, textul de mai jos nu se mai schimbă; la închidere se adaugă doar secțiunea „Ce a ieșit”
(python unelte/preinregistrare.py --inchide ref_fara_bucati) și „Verdictul”.*

## Întrebarea

**Cât de bine antrenează rețeta de bază la 2 h (152 min) FĂRĂ faza pe bucăți (K = 1 tot timpul), pe aceeași sămânță (1163)
ca referința cu bucăți `S171_A_t152` (română 1,3226)?** Două folosuri: (1) OS-ul nu are încă pasul pe bucăți pe drumul
rapid; cu o pereche din Windows fără bucăți, treapta de 2 h din OS se poate compara cu Kronos (poarta K1) fără să aștepte
Cyber-GPU; (2) aflăm cât ajută faza pe bucăți la 2 h. Orice rezultat (ajută / nu contează / mai bine fără) e la fel de util.

(Sarcina S181 din `plan/coada.md`, cerută de centru în hub `COMENZI.md` C-197, nota 10:55, varianta C; aprobată de
supraveghetor în granițe — granița 1: aceeași linie de model, aceeași rată / amestec / buget / sămânță ca `S171_A_t152`,
doar rețeta 0, care există deja în `laborator_date.py`; granițele 2/5 pentru pachet. Nu e o rețetă nouă de căutat.)

## Pasul 0 — datele W2 ale pachetelor față de copia de pe `CYBERDATE` (doar citire)

Întrebarea OS-ului (hub `stare/cyber-universe.md`, „De ce are nevoie … Kronos (1)”): datele W2 ale pachetelor
(`lucru/bucati/w2_amestec_be12`, 28 de fișiere) sunt aceleași cu cele copiate pe `CYBERDATE` (27 de bucăți + `index.json`,
amprenta `2b2492ec78569c2b`)?

Ce am făcut (11 dec 16:00, `lucru/cascada/S181_proba/pas0_sha.py` → `pas0_sha.json`): SHA-256 pe toate cele 28 de fișiere.

- **Manifestul cerut în sarcină, `docs/rapoarte/S164_manifest-2026-12-06.sha256`, NU conține datele W2** (are 243 de
  fișiere din `memorie_mare/`, `avans/`, `w2_mare_*`, `laborator/S1xx_*` etc., niciun rând din `bucati/`). În depozit nu
  există alt manifest al copierii pe `CYBERDATE` (am căutat „CYBERDATE” și `bucata_00026` în tot depozitul, fără `lucru/`;
  hub-ul nu e clonat pe calculator). Deci comparația directă cu copia de pe `CYBERDATE` **nu o pot face de aici**.
- Ce pot spune sigur: cele 28 de fișiere = **exact 27 de bucăți + `index.json`**, nimic în plus, nimic lipsă; **toate cele
  27 de bucăți au SHA-256 identic cu cel scris în `index.json`**; `sha256_tot` = `560863a9…d4af`; amprenta calculată ca în
  `module/date_bucati.py` (rândul 200) = **`2b2492ec78569c2b`** — aceeași cu a copiei din OS.
- **`index.json` local: SHA-256 `792e69dde8408f79d10e4b10b9bfb9ec932953b72e25112fada780b71362be29`** (5.436 o; la fel în
  `docs/integrare_kronos/FISA_ANTRENARE.md`, „792e69dd…be29”).
- **Răspunsul pentru OS:** datele sunt aceleași dacă `index.json` de pe `CYBERDATE` are SHA-256 `792e69dd…be29` și fiecare
  bucată de acolo are SHA-ul scris în el (lista completă, cu octeții, în `lucru/cascada/S181_proba/pas0_sha.json`; o copiez
  și în raport). Amprenta `2b2492ec78569c2b` singură nu ajunge: vine doar din `index.json` (SHA-ul șirului + al
  tokenizerului), nu din bucăți — dar `DateBucati` din Windows refuză să pornească dacă vreo bucată nu se potrivește cu indexul.

## Rețeta 0 = „fără faza pe bucăți” (verificat în cod înainte)

- `unelte/laborator_trepte.py`, rândul 59 (`setari_model`, folosit de `laborator_date.py` prin `lt.setari_model(a)`):
  `"k_bucata": a.k if a.reteta == 1 else 1, "minute_bucati": a.minute_bucati if a.reteta == 1 else 0.0,`
- `module/model_trepte.py`, rândul 164: `return min(self.minute_bucati * 60.0, buget_secunde) if self.k_bucata > 1 else 0.0`
  → cu K = 1 faza pe bucăți are 0 secunde; tot bugetul (152 min) e pe ferestre de context (faza „simboluri”).
- `laborator_date.py` rândul 472 verifică `--k` / `--minute-bucati` doar la rețeta 1 → la rețeta 0 **nu le refuză, le
  ignoră**. Le las în comandă ca să rămână identică cu S171 afară de `--reteta` și `--iesire`; în `rezultat.json`,
  `argumente` va avea tot `k` 4 / `minute_bucati` 60,8, iar `setari_model` va avea `k_bucata` 1 / `minute_bucati` 0 (asta e
  ce contează).
- O diferență mică, de știut: `lungime_fereastra` (rândul 488) = context + K → la rețeta 0 ferestrele trase au 513
  simboluri (la S171, 516). E consecința rețetei 0, nu o schimbare.

## Ce rulează

- Pe placă (RTX 3070 Ti 8 GB), **noaptea 11→12, prima, de la 19:00** (ultima pornire 01:45), după S180 (gata). Condițiile:
  laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, nicio probă OS în `placa/COADA.md` / rezervare în
  `RESURSE.md` pentru acel moment, placa sub 1.000 MB și 50 °C. O singură sarcină de placă. O rulare pornită nu se oprește
  pentru o probă OS. `laborator-ocupat.txt` = „S181 R0_t152_s1163” cât rulează; martorul de memorie și `live_hub.py` în fundal.
- Înainte: SHA 21/21 = `lucru/cascada/S180_proba/sha_dupa_A_t38_s1166.json` (cel mai nou de după S180)
  (`lucru/cascada/S181_proba/sha_inainte.json`, 11 dec 16:00, „diferite: []”, C: 154,9 GB liberi); `pytest` întreg pornit
  16:00 (rezultatul în raport; rularea pornește doar după pytest verde).
- Modelul rămâne doar în `lucru/laborator/S181_R0_t152_s1163` (nu în jurnal, interfață sau export).

### Comanda exactă (prin `unelte/cascada.py porneste S181 -- …`)

`.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 0 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S181_R0_t152_s1163`

Față de `lucru/laborator/S171_A_t152/rezultat.json` au voie să difere DOAR `reteta`, `iesire` (în `argumente`) și
`k_bucata` / `minute_bucati` (în `setari_model`) → altfel `oprit`. **Fără L3.**

### Pachetul OS (doar dacă rularea e validă)

`python -X utf8 unelte/pachet_os.py --din-rulare lucru/laborator/S181_R0_t152_s1163 --rulari-referinta lucru/laborator/S181_R0_t152_s1163 --iesire lucru/pachet_os/S181_R0_t152_s1163_start`
— verific că `reteta.json` spune clar că nu există faza pe bucăți (`faze.bucati_secunde` = 0, `k_bucata` = 1). Dacă unealta
scrie altceva sau refuză, o repar în `unelte/pachet_os.py` cu un test nou (pachetele vechi neatinse). Secțiunea nouă în
`docs/integrare_kronos/PACHET_OS.md` cu pragurile K1 fără bucăți (mai jos).

## Pragurile (copiate întocmai din coadă, S181)

- **Validitate:** cod 0; fără NaN; sub 83 °C și sub 7.000 MB; SHA înainte = după. Pașii: prima rulare de felul ăsta, deci
  **fără bandă**; scriu pașii pe 10 minute și îi compar cu faza a doua (simboluri) din S171 (0), informativ. Altfel
  „nevalidă” (scrisă, fără reluare automată). Oprită din afară: nevalidă, nimic șters, `oprit`.
- **Verdictul (informativ, strict după cifre)** — `b = română(S181) − 1,3226` (S171, cu bucăți, aceeași sămânță):
  - **„faza pe bucăți ajută la 2 h”** dacă b > **+0,0062**;
  - **„faza pe bucăți nu contează la 2 h”** dacă −0,0062 ≤ b ≤ +0,0062;
  - **„fără bucăți e mai bine la 2 h”** dacă b < −0,0062.
  Martorii (`examen_bpb`, cod, numere, fabule) cu diferențele față de S171 (0), informativ.
- **Pragurile K1 fără bucăți** (în `PACHET_OS.md`) = valorile S181 + aceleași marje (română +0,0062, `examen_bpb` +0,0085,
  cod +0,019, numere +0,021, fabule +0,017), cu nota că marjele vin din semințele cu bucăți (zgomotul fără bucăți nemăsurat
  încă — S182 îl măsoară).

## Așteptările, în cifre

**Ghicitul supraveghetorului (din coadă, copiat întocmai):** română **~1,330** (1,315–1,350) → „bucățile ajută” **55 %**,
„nu contează” **35 %**, „fără bucăți e mai bine” **10 %**.

**Ghicitul meu (al executantului):**

| rulare | română | `examen_bpb` | cod | numere | fabule | pași |
|---|---|---|---|---|---|---|
| reper S171 (0), cu bucăți, 1163 | 1,3226 | — | — | — | — | 50.496 (33.698 bucăți + 16.798 simboluri) |
| S181 fără bucăți, 1163 | ~1,334 (1,322–1,350) | ~0,447 | ~0,95 | ~0,52 | ~0,11 | ~28.000 |

- b ~+0,011 → „bucățile ajută” **60 %**, „nu contează” **33 %**, „fără bucăți e mai bine” **7 %**. De ce: la S135 (60 min,
  alt cadru) rețeta 1 a bătut rețeta 0 cu ~0,05 pe română curat; la 2 h, cu 91 de minute pe simboluri după bucăți,
  avantajul ar trebui să fie mult mai mic, dar tot pozitiv.
- Pașii: în S171 faza „simboluri” a mers ~184 pași/min (1.843 pe 10 min) → fără bucăți ~152 × 184 ≈ **~28.000** pași
  (cam 55 % din S171), cu aceleași ~184/min pe tot parcursul dacă nu e încetinire.
- Memoria: faza „simboluri” din S171 a fost vârful (~6.050 MB) → ~6.050 MB; temperatura ~63–66 °C.
- Durată: ~155–160 min cu examenele (pornire 19:00 → ~21:40).

## Ce ar infirma așteptările

- b ≤ +0,0062 → faza pe bucăți nu mai aduce nimic măsurabil la 2 h (atunci OS-ul poate sări peste ea la treapta de 2 h fără
  pierdere).
- Română în afara 1,315–1,350 (ambele ghiciri) → efectul bucăților la 2 h e altul decât credem.
- Pași mult sub ~26.000 (sub ~171/min) → aceeași încetinire ca în faza „bucăți” din S173 / S174 apare și aici.
- NaN, peste 83 °C, peste 7.000 MB, SHA schimbat, cod ≠ 0 → nevalidă, scrisă, fără reluare automată.

## Să nu uit

- Laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa sub 1.000 MB și 50 °C la pornire.
- Argumentele verificate după pornire față de `S171_A_t152` (doar `reteta`, `iesire`, `k_bucata`, `minute_bucati` diferă);
  în log trebuie să scrie „rețeta (0)” și „K = 1”.
- După rulare: română (cu părțile), `examen_bpb`, martorii, pașii (și pe 10 minute), memoria max, °C; SHA după
  (`lucru/cascada/S181_proba/sha_dupa_R0_t152_s1163.json`); pachetul OS + `PACHET_OS.md`; rândul în
  `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S181_ref_fara_bucati.md` (cu pasul 0);
  `--inchide ref_fara_bucati` + Verdictul; pytest verde; coada `gata`; un rând sus în `plan/pentru_adrian.md`; commit + push.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio altă sămânță / rată / buget / amestec; fără L3;
  nimic descărcat, nimic șters; **nimic copiat pe `CYBERDATE` sau pe stick**.
- Rezultatul negativ se scrie la fel de clar ca cel pozitiv.

## Ce a ieșit

*Adăugat la 2026-12-11 22:30, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Rularea e în laborator, nu în jurnalul Kronos — de aceea „niciun experiment”. Cifrele din
`lucru/laborator/S181_R0_t152_s1163/rezultat.json`.)

## Verdictul

*Scris 11 dec 2026, ~22:40, de executant, strict după pragurile de mai sus.*

- **Validitate: VALIDĂ.** Cod 0 (22:01:52); 0 NaN în `progres.csv`; maxim 5.982 MB / 65 °C (sub 7.000 MB / 83 °C); SHA
  21/21 identic înainte și după (`lucru/cascada/S181_proba/sha_dupa_R0_t152_s1163.json`, „diferite: []”); față de
  `S171_A_t152` diferă doar `argumente.reteta` (1 → 0), `argumente.iesire`, `setari_model.k_bucata` (4 → 1) și
  `setari_model.minute_bucati` (60,8 → 0). Pași: 28.035, toți pe „simboluri” (fără bandă); ~1.844 pe 10 minute tot timpul,
  la fel ca faza „simboluri” din S171 (0) (~1.840–1.843).
- **Română 1,3441** (wikipedia 1,1609 · web 1,4464 · cărți 1,4548). **b = 1,3441 − 1,3226 = +0,0215 > +0,0062 →
  „faza pe bucăți ajută la 2 h”.**
- Martorii față de S171 (0), informativ: `examen_bpb` 0,4608 (+0,0180), cod 0,9476 (+0,0023), numere 0,5315 (+0,0168),
  fabule 0,1154 (+0,0055), europarl 0,9216 (+0,0299) — toți mai slabi fără bucăți.
- Față de ghiciri: supraveghetorul ~1,330 (1,315–1,350), eu ~1,334 (1,322–1,350) → 1,3441 e în ambele intervale, dar mai
  sus decât ambele ghiciri centrale (bucățile ajută mai mult decât credeam: +0,0215 față de +0,011 ghicit). Pașii 28.035 ≈
  ghicitul ~28.000; memoria 5.982 MB (ghicit ~6.050); °C 65 (ghicit 63–66).
- Pragurile K1 fără bucăți (în `docs/integrare_kronos/PACHET_OS.md`): română ≤ 1,3503, `examen_bpb` ≤ 0,4693, cod ≤
  0,9666, numere ≤ 0,5525, fabule ≤ 0,1324; P1 la min 5 / 30 / 120: 4,38648 / 2,48023 / 2,06257. Marjele vin din semințele
  cu bucăți (zgomotul fără bucăți se măsoară în S182 / S183).
