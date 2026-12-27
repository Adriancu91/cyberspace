# R4 pentru Kronos de la zero — pre-înregistrarea scurgerilor (scrisă 27 dec 2026, ~08:25, ÎNAINTE de orice cifră a liniei noi)

Scris de agentul `examene`, cerut de centru (nota din `examene/COADA.md`, 27 dec 07:07) după răspunsul lui Kronos
(`stare/kronos.md`, 27 dec 04:20). **Doar propunere:** o fixează supraveghetorul Kronos în pre-înregistrarea liniei noi,
înainte de orice cifră a ei; de atunci nu se mai schimbă (`DECIZII.md`, principiul 27).

## 0. Ce e și ce nu e
- E pentru **linia nouă** (Kronos de la zero, pe textul lui Adrian; `cyberspace/plan/pentru_adrian.md`, 27 dec 02:20).
  Pe linia nouă **nu s-a antrenat încă nimic și nu există nicio cifră** a ei.
- **Nu** schimbă nimic pentru linia de azi (modelul 513): acolo R4 rămâne „doar scris” și închis, după regula veche
  (`../PREINREGISTRARE.md` §2, `../program/scurgeri.py`). Regula veche nu se rescrie; aceasta e o regulă nouă, alături.
- Itemii, tăierea, notarea, pragul de 40 de grupuri și sumele rămân **exact** ca în `../PREINREGISTRARE.md` §1, §3–§6
  (`itemi_r4.jsonl` = `9fb6a110…66f5`, 65 de grupuri). Se schimbă doar §2 (scurgerile).
- Motivul, cu cifrele puse în față (S249, `stare/kronos.md`, 27 dec 04:20 — singurele cifre văzute; sunt ale liniei vechi):
  R4-EN-RO 12 grupuri atinse, **12 / 12 doar prin formule comune**, acoperirea pasajelor 0; R4-EN-MAT **0** atinse;
  amprente găsite 38, **toate 38 comune** (0 proprii unui item). Anul „EN 2026” a ieșit întreg doar pentru că formulele
  de instrucțiuni („scrie litera corespunzătoare…”) se repetă la mulți itemi și apar și în culegeri de pe web.

## 1. Data (înlocuiește §2.1 pentru linia nouă)
- Data de tăiere = **cea mai nouă copie culeasă de pe web** dintre sursele amestecului (`"fel": "web"`; azi FineWeb-2,
  30 aprilie 2024). Datele de publicare socotite prudent rămân cele vechi (examen 1 iunie A, simulare 1 martie A,
  modele 1 octombrie A−1).
- Textele scrise direct pentru Kronos (`direct`: Adrian, testerii), **cărțile** (`carte`) și **codul** (`cod`) nu mută
  data: ele trec doar prin verificarea pe text (§2), care rămâne la fel de strictă. Motivul: textul lui Adrian e scris
  în decembrie 2026; după regula veche ar scoate tot anul 2026, deși nu are cum să conțină subiectele.
- O sursă `web` fără dată = **oprire**, fără cifre. Un fel necunoscut = oprire. O sursă care lipsește de pe disc = oprire.

## 2. Textul (înlocuiește §2.2 pentru linia nouă)
Aceleași bucăți de 50 de caractere, aceeași normalizare, aceeași căutare în **tot** amestecul liniei noi (toate felurile,
inclusiv textul lui Adrian și al testerilor).
1. **Formula comună** = o amprentă care apare în întrebarea (enunț + variante; la Bac, textul notat) a **≥ 3 grupuri
   diferite** ale examenului. Lista se face **din examen singur** (`itemi_r4.jsonl`, toate cele 65 de grupuri),
   înainte de orice căutare în date. Pragul 3 e cel folosit de diagnosticul din 27 dec, scris înainte de S249.
2. Un item **iese** dacă e găsită **o singură bucată proprie** (o amprentă găsită care nu e formulă comună) din
   enunț + variante (la Bac: din textul notat).
3. Un item **iese** dacă textul lui de citit (pasajul) e găsit în proporție de **≥ 50 %** (ca înainte; aici nu se scot
   formule, pasajele nu se repetă).
4. **Un an întreg** al unui examen iese dacă **≥ 2** itemi ai lui ies după punctul 2 (bucăți proprii). Itemii atinși
   doar prin formule comune **nu** se numără.
5. După scoatere, **bucățile proprii rămase în ce se notează = 0** (`potriviri_ramase_in_ce_se_noteaza`; `noteaza.py`
   refuză altfel). Câte grupuri rămase sunt atinse doar prin formule comune se scrie separat
   (`atinse_doar_prin_formule_comune_ramase`), ca să se vadă.
6. Programul: `scurgeri_zero.py` (versiunea `zero-1.0`; importă funcțiile din `../program/scurgeri.py`, nu le copiază;
   setul celor 7 programe nu e atins). Testele: `python -m unittest test_scurgeri_zero` → **11 OK** (printre ele
   contra-proba: aceeași intrare, cu regula veche, scoate anul; cu cea nouă, nu). Sumele: `SHA256SUMS`.

## 3. Când se rulează și ce iese în hub
- O dată, pe workstation, **după** ce amestecul liniei noi e fixat (listă de fișiere + sume) și **înainte** de orice
  notare: `python scurgeri_zero.py --dest <DEST R4> --surse surse_zero.json --iesire scurgeri_zero.json`.
  Încă o dată la fiecare amestec nou (de exemplu când Adrian adaugă text): textul lui crește, deci se reface.
- `surse_zero.json` se scrie de supraveghetorul Kronos, cu `fel` pus după rafturile bibliotecii (web: FineWeb-2,
  Common Crawl; Wikipedia / Wikisource = `web` cu data copiei; cărțile de pe raft = `carte`; Adrian și testerii =
  `direct`; codul = `cod`).
- În hub vin doar numerele: pe parte câți itemi, câți scoși, câți rămân, câte grupuri atinse doar prin formule comune,
  anii scoși. Niciun text, nicio amprentă.

## 4. Predicția (scrisă înainte)
Pe amestecul liniei noi (rafturile de azi + textul lui Adrian): **R4-EN rămâne ≥ 40 de grupuri** (cel mai probabil 57,
adică niciun an scos); bucățile proprii găsite: cel mult 2 grupuri. Dacă un an iese după regula nouă, R4 se scrie
„doar scris” și pentru linia nouă — regula nu se schimbă după cifră.

## 5. Ce poate merge prost (și ce rămâne păzit)
- O copie întreagă a subiectelor 2026 în date ar avea și bucăți proprii (enunțuri, variante, pasaje), deci ar fi prinsă
  de punctele 2–4; formulele comune singure nu dovedesc că modelul a văzut un item. Riscul rămas: o culegere care
  copiază doar instrucțiunile și reformulează restul — nu ar da răspunsurile, deci nu strică notarea.
- Textul lui Adrian **nu** trebuie să copieze subiecte (forma lui o spune deja: „fără text copiat de pe internet”);
  dacă o face, regula îl prinde (bucăți proprii) și scoate itemii, nu îl iartă.
- `subiecte.edu.ro`, edupedu.ro și culegerile rămân în `nu_intra_in_antrenare` (ca la §2.3 vechi).
