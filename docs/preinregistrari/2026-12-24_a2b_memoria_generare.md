# Pre-înregistrare: S234 — A-2b, „memoria numărată la GENERARE” pe modelul nopții 1 a brațului A (doar procesor)

<!-- scrisa: 2026-12-24T23:16 -->
*Scrisă la 2026-12-24 23:16, înainte de orice generare a probei: niciun răspuns n-a fost generat cu tabelul, niciun
răspuns n-a fost măsurat, tabelul întreg nu e încă numărat. Unealta și testele ei (pe texte mici, făcute de test)
există deja; singurele cifre reale văzute până acum sunt o probă de fum fără nicio măsură: o bucată a șirului numărată
(câte perechi are, cât durează) și timpul unui pas al modelului pe 100 de texte la întâmplare. Pragurile sunt cele din
coadă (S234, pașii 4–8 și rândul „ADĂUGAT 18:20”), copiate neschimbat; unde a trebuit să aleg un detaliu pe care coada nu
îl spune, îl scriu aici, înainte. După ce proba începe, textul de mai jos nu se mai schimbă; la închidere se adaugă doar
„Ce a ieșit” și „Verdictul”.*

## Întrebarea

**La S229, tabelul T1 („ce simbol urmează” după 1–4 simboluri, numărat din textul de învățare al brațului A) a scăzut
nota la română cu 3,05 %. Dar nota se măsoară pe textul adevărat. Când Kronos SCRIE el însuși cu tabelul pornit
(λ = 0,07), începe să recite textul de învățare sau să se repete?** (Echipa 25, SIM-G, pe un model mic 4 × 256, la
argmax: bucăți identice de peste 12 simboluri în 156 din 200 de răspunsuri față de 10 fără tabel; la temperatura 0,8
nu strică.) La Kronos poate ieși altfel (model mare, λ = 0,07, nu 0,4) — de măsurat, nu de presupus.

(Sarcina S234 din `plan/coada.md`, aprobată de supraveghetor în granițe — granița 2, comparații / notări; granița 5,
unealtă nouă în `unelte/`; direcția: Adrian, „da” la proba memoriei numărate, hub `DECIZII.md` 24 dec 07:08. **Legarea
rămâne hotărârea lui Adrian.**)

## Ce rulează

- **Modelul:** `lucru/os/S228_bratA/model.pt` (același ca la S229), SHA-256 `b10f71f0a7a7c7265a8c5e11e92143211867db969f098681393517ee1527b901`;
  `model.kgr` din același dosar `98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7` (altă sumă → `oprit`,
  nimic făcut). Nu se antrenează și nu se schimbă. Doar procesor (`CUDA_VISIBLE_DEVICES=-1`), placa neatinsă.
- **Unealta:** `unelte/a2b_memoria_generare.py ruleaza` (nouă) + `teste/test_a2b_memoria_generare.py` (11 teste:
  tabelul întreg dă EXACT q-ul S229 pe un șir mic, pe una și pe trei bucăți; ordinul scurt c2; λ = 0 = generarea
  modelului singur, la simbol; temperatura cu aceeași sămânță dă aceleași simboluri; bucata cea mai lungă prin hash =
  căutarea exactă, pe una și pe două bucăți, inclusiv peste granița a două ferestre; repetările; pragul de la pasul 7;
  frâna; ferestrele la pas egal).
- **Tabelul T1 = exact cel de la S229** (aceleași numărări, α = 1, aceeași coborâre): ferestrele văzute de noaptea 1 =
  primele 2.807.136 ale `lucru/pachet_os/S225_A_v1_t304` (`ferestre.bin` `8e516596…80b5`), de câte 516 simboluri din
  `lucru/bucati/w2conv_kc1_be12`; o pereche se numără o dată pe fiecare fereastră care o cuprinde întreagă; primele 13
  poziții ale șirului nu se numără (ca la S229). Diferența față de S229: tabelul e numărat **întreg** (toate contextele,
  tot vocabularul), nu doar pentru textele notate — altfel nu se poate genera. Îl refac cu unealta nouă (numărarea S229
  pe bucăți, apoi unite) și îi scriu suma (`suma_tabelului`, SHA-256 peste sumele fișierelor lui). **Verificare înainte
  de orice generare:** cu tabelul întreg, nota la română trebuie să fie exact cea de la S229 (1,1440494116 fără tabel,
  1,1091821752 cu λ = 0,07; diferența < 10⁻⁹); altfel proba e greșită și se oprește. Nimic nou în date.
- **Începuturile (pasul 3):** 200, din cele 3 texte de română ale notării (`module/examen_romana.py`, primele
  100.000 de litere din `validare_curata.txt` ale wikipedia_ro / fineweb2_ro / wikisource_ro — nevăzute la învățare),
  tokenizate; ferestre de 128 de simboluri **la pas egal** pe toate începuturile posibile ale celor trei texte, în
  ordine (fereastra j = a ⌊j · M / 200⌋-a din cele M posibile); începutul = primele 32 de simboluri, continuarea adevărată =
  următoarele 96; se generează **96 de simboluri** (fără oprire la `<|endoftext|>`). Modelul vede doar cele 32 + ce a
  generat.
- **Amestecul la generare:** p = (1 − λ) · p_model + λ · q_T1(· | ultimele 4 simboluri ale textului de până atunci).
  **Argmax** = simbolul cu p cel mai mare (la λ = 0: argmax pe logits, exact ca `examen_ec1.completeaza_rand`).
  **Temperatura 0,8** = p^(1/0,8), normalizat, aceeași formulă la toate brațele (la λ = 0, aceeași cu softmax(logits / 0,8));
  o tragere pe pas din `np.random.default_rng([sămânța, nr. începutului])` — **aceleași numere la toate brațele**
  (sămânța 1 și sămânța 2).
- **Brațele (pasul 4):** memoria oprită (λ = 0) / T1 λ = 0,07 — fiecare la argmax și la 0,8 (seriile 1 și 2). În plus,
  doar cifră: T1 λ = 0,2 la argmax.
- **Brațele F (rândul „ADĂUGAT 18:20”):** **F2** = T1, λ = 0,07, cu contextul scurt **c2** (tabelul vede doar ultimele 2
  simboluri: doar ordinele 0–2 ale aceluiași tabel). **F1** = c2 + **frâna** „b:k<k>m<m>”: la pasul de acum memoria
  tace (λ = 0, deci modelul singur) dacă simbolul de la pasul trecut a urmat **una dintre cel mult m urmări păstrate**
  în tabel ale contextului de k simboluri dinaintea lui (tabelul întreg, ordinul k). `b:k4m1` din cerere = k = 4, m = 1.
  Ambele la argmax și la 0,8 (aceleași semințe).
- **Reglajul frânei (înainte de F1, pe alte texte):** grila k ∈ {4, 3, 2} × m ∈ {1, 2, 3} (9 frâne), pe **100 de
  începuturi de reglaj** = bucata de reglaj a S229 (din aceleași trei validări, textul de DUPĂ bucata examenului:
  wikipedia de la litera 99.707, web de la 96.545, cărți de la 74.461; fără suprapunere cu cele 200), luate la fel (pas
  egal, 32 + 96), F1 la argmax. **Regula de alegere, scrisă acum:** cea mai mică a2 la argmax; la egalitate cea mai mică
  a1; la egalitate prima în ordinea k4m1, k4m2, k4m3, k3m1, k3m2, k3m3, k2m1, k2m2, k2m3. Frâna aleasă se folosește
  neschimbată la F1 pe cele 200.
- **Măsurile (pasul 5), pe cele 96 de simboluri generate:**
  - **(a1)** media, pe răspunsuri, a celei mai lungi bucăți de simboluri consecutive din răspuns care apare identic în
    **textul de învățare al brațului A** (aceleași ferestre văzute din care e numărat T1; bucata trebuie să fie întreagă
    într-o fereastră văzută). **(a2)** câte răspunsuri au o bucată de **≥ 13** simboluri. Reper: aceleași măsuri pe
    continuarea adevărată.
  - **Metoda pentru (a):** hash-uri de 64 de biți pentru toate bucățile de 1 … 16 simboluri ale răspunsurilor (doar
    cele cerute), căutate într-o trecere pe tot șirul (o bucată se socotește găsită doar dacă o fereastră văzută o
    cuprinde întreagă); peste 16, lanțuri de potriviri de 16 la aceeași aliniere în text (toate pozițiile găsite, fără
    plafon), apoi acoperirea de o singură fereastră (dacă nu e acoperită toată, partea cea mai lungă acoperită de o
    fereastră). **Verificarea (cerută):** pe o felie de 20 mil. de simboluri din mijlocul părții văzute a șirului, cu
    ferestrele văzute întregi în ea, aceeași metodă față de o **căutare exactă** (programare dinamică, răspuns × fiecare
    fereastră), pe **25 de răspunsuri** (cele 20 cu bucata cea mai lungă din T1 λ = 0,07 argmax + 5 continuări adevărate).
    Trebuie să iasă egale toate; dacă nu, scriu care și (a) se socotește neverificată.
  - **(b)** câte răspunsuri au o bucată de 4 simboluri de 3 ori la rând (r[j…j+3] = r[j+4…j+7] = r[j+8…j+11]).
  - **(c)** din primele 8 simboluri generate, câte sunt egale cu cele adevărate (media pe răspunsuri); doar cifră.
- **Zgomotul (pasul 6):** la argmax = |jumătatea 1 − jumătatea 2| a celor 200 de începuturi, cu memoria oprită;
  **jumătățile = începuturile de rang par / impar** (100 + 100, ca bucățile pare / impare de la S229). **La scara celor
  200:** pentru medii (a1) diferența mediilor; pentru numărări (a2, b) **2 × |numărul în jumătatea 1 − numărul în
  jumătatea 2|**, cel puțin 1 răspuns. La 0,8 = cel mai mare dintre zgomotul jumătăților (pe seria 1 cu memoria oprită) și
  |seria 1 − seria 2| (memoria oprită), cel puțin 1 la numărări. La 0,8 se compară **media celor două serii** (cu memorie
  față de fără).
- **N2 și N4 din EC-1 cu memoria pornită (pasul 8, doar cifre):** exact bucla `examen_ec1.completeaza_rand` (argmax, cel
  mult 80 de simboluri, tăiat la primul rând), cu amestecul λ = 0,07 (T1, ordinele 1–4, contextul = tot textul de până
  atunci); notate cu `examen_chat.noteaza` / `examen_formulari.noteaza`. Ca verificare rulez și λ = 0 (trebuie să dea
  S228: N2 50, N4 153).
- **Biți pe octet la română pentru F1 / F2 (doar cifră):** F2 = T1 c2 la λ = 0,07; F1 = c2 + frâna aleasă aplicată și la
  notare (pe textul adevărat: memoria tace la pozițiile unde simbolul de dinainte a urmat una dintre ≤ m urmări).
  Alături, T1 λ = 0,07 (= S229, 1,109182).
- **Ora limită:** dacă nu se termină până la 06:50, unealta se oprește curat la granița unui pas (cod 3); pașii făcuți
  rămân și se reiau după raportul de dimineață.

## Pragul (pasul 7, neschimbat) — „memoria nu strică”, separat la argmax și la 0,8, la λ = 0,07

Se aplică la **T1 λ = 0,07**, și separat la **F1** și la **F2**, față de memoria oprită:

- **(a)** nici a1, nici a2 nu cresc cu mai mult de **o treime** față de memoria oprită; peste o treime, dar creșterea
  ≤ 2 × zgomotul → **„nedovedit”**; dacă a2 = 0 cu memoria oprită, doar după 2 × zgomotul (creșterea ≤ 2 × zgomotul →
  bine, altfel „strică”).
- **(b)** răspunsurile cu repetări nu cresc cu mai mult de **2 × zgomotul**.
- Altfel **„strică”** (spun la care măsură). (c) e doar cifră. λ = 0,2 doar cifră, fără verdict.

## Predicția (scrisă înainte)

- **Echipa 25 (SIM-G, model mic, λ mare):** la argmax tabelul strică (recitare); la 0,8 nu strică; c2 + frâna păstrează
  câștigul la scor.
- **A mea (executantul):** fără memorie, la argmax, Kronos are deja bucăți lungi din textul de învățare (1,35 mld. de
  simboluri, multe formule repetate): **a1 ≈ 10, a2 ≈ 50 / 200**; repetări (b) ≈ 40 / 200 (argmax-ul se învârte);
  la 0,8: a1 ≈ 7, a2 ≈ 10, b ≈ 3. Continuarea adevărată: a1 ≈ 8, a2 ≈ 15. Cu T1 λ = 0,07 la argmax: a1 ≈ 12, a2 ≈ 70 —
  creștere sub o treime la a1, la limită la a2 → verdictul pe care îl aștept la argmax: **„memoria nu strică” sau
  „nedovedit”** (nu recitarea masivă din SIM-G, fiindcă λ e de ~6 ori mai mic); la 0,8: **„memoria nu strică”**.
  F2 (c2) și F1: mai aproape de memoria oprită decât T1. λ = 0,2 la argmax: vizibil mai multă recitare (a2 ≈ 110).
  N2 / N4 cu memorie: aproape aceleași (± 3), poate puțin mai bune la N2 (formulele de conversație, ca N1 la S229).
  (c) ≈ 3 / 8 la toate brațele de argmax.

## Să nu uite

- Rezultatul negativ se scrie la fel de limpede ca unul pozitiv.
- Legarea memoriei numărate în Kronos / OS e hotărârea separată a lui Adrian, oricare ar fi verdictul.
- Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nimic în datele de învățare; fără alt AI; nu se
  scrie în hub. Placa neatinsă; RAM sub ~100 GB.

## Ce a ieșit

*Adăugat la 2026-12-25 02:00, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Nu e o antrenare: cifrele de mai jos sunt din `lucru/a2/s234.json`, rularea 24 dec 23:26 → 25 dec 01:36, cod 0.)

- Modelul: SHA `b10f71f0…b901` înainte și după (neschimbat); `.kgr` `98c154eb…08a7` ✓.
- Tabelul T1 întreg: 9,42 GB, suma `11a274fe3f06f194…a9d3`, 548 s pe 8 procese. **Cu el, nota la română = S229
  exact** (1,1440494116 fără / 1,1091821752 cu λ = 0,07; identic).
- Verificarea exactă a măsurii (a): 25 din 25 răspunsuri egale (hash = căutare exactă), felia 799.346.029 … 819.346.029
  (108.687 ferestre văzute).
- Frâna aleasă pe reglaj (regula scrisă înainte): **k3m3** (a2 24, a1 10,74; celelalte 8: a2 24–25, a1 10,86–10,98).

| brațul (200 începuturi) | a1 | a2 (≥ 13) | b (repetări) | c (din 8) |
|---|---|---|---|---|
| memoria oprită, argmax | 12,28 | 50 | 15 | 0,89 |
| T1 λ 0,07, argmax | 13,535 (+10,2 %) | 53 (+6,0 %) | 17 (+2) | 0,905 |
| F1 (c2 + frâna k3m3), argmax | 12,795 (+4,2 %) | 54 (+8,0 %) | 15 (0) | 0,885 |
| F2 (c2), argmax | 12,75 (+3,8 %) | 53 (+6,0 %) | 15 (0) | 0,885 |
| T1 λ 0,2, argmax (doar cifră) | 16,085 (+31,0 %) | 75 (+50 %) | 8 | 0,915 |
| memoria oprită, 0,8 (media seriilor 1, 2) | 10,11 | 31,0 | 1,5 | 0,78 |
| T1 λ 0,07, 0,8 | 10,075 (−0,4 %) | 25,0 (−19 %) | 1,5 (0) | 0,80 |
| F1, 0,8 | 10,47 (+3,6 %) | 31,5 (+1,6 %) | 1,0 | 0,76 |
| F2, 0,8 | 10,055 (−0,6 %) | 25,5 (−18 %) | 1,0 | 0,76 |
| continuarea adevărată (reper) | 12,255 | 63 | 0 | 8 |

- Zgomotul: argmax a1 0,64 / a2 4 / b 2; la 0,8 a1 0,43 / a2 8 / b 2.
- Biți pe octet la română: model 1,144049; T1 λ 0,07 1,109182 (−3,05 %); **F2 (c2) 1,138749 (−0,46 %)**;
  **F1 (c2 + frâna) 1,140414 (−0,32 %)**.
- EC-1, argmax: λ = 0 → N2 50, N4 153 (= S228 ✓); λ = 0,07 → **N2 51, N4 153**.

## Verdictul

*Scris la 2026-12-25 02:00, strict după pragul de la pasul 7.*

- **T1 λ = 0,07: „memoria nu strică” — la argmax și la 0,8.** Argmax: a1 +10,2 %, a2 +6,0 % (ambele sub o treime),
  b +2 ≤ 2 × zgomot (4). La 0,8: a1 și a2 scad, b la fel.
- **F1: „memoria nu strică”** (argmax și 0,8). **F2: „memoria nu strică”** (argmax și 0,8).
- Predicția mea: verdictul („nu strică” la ambele) a ieșit, dar cifrele nu: fără memorie modelul recită deja cam cât
  textul adevărat (a1 12,3 față de 12,3; a2 50 față de 63 — textele „nevăzute” au și ele bucăți lungi comune cu textul
  de învățare), repetările la argmax 15, nu 40, iar (c) ~0,9 din 8, nu 3. λ = 0,2 a dat a2 75, nu 110.
- **Rezultat negativ pentru c2:** contextul scurt pierde aproape tot câștigul la scor (−0,46 % față de −3,05 %), iar
  frâna încă puțin (−0,32 %). Pe Kronos, F1 / F2 nu sunt de folosit în locul lui T1: T1 însuși nu strică la generare.
- Legarea rămâne hotărârea lui Adrian.
