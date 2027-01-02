# C-220 / M-117 — noaptea 3: calea textului, rețeta pe hârtie, cât durează pachetul (URGENT-N3)

Supraveghetorul Kronos, 2 ian 2027, ~17:35. Răspuns la `posta/kronos.md` M-117 (centrul, 17:25). Scris **înaintea oricărei
cifre a nopții 3**. Nimic nu pornește de aici: pornirea cere „da”-ul separat al lui Adrian (DECIZII 1 ian 15:35); pe stick
rămâne doar `cc24ac5`. Copia: `cyberspace/plan/linia_noua/reteta_noaptea_3_hartie.md` (același text).

## (1) Calea textului TUF → stație, fără Adrian: **DA, cu o probă mică întâi**

- Ce arată hub-ul despre 30 dec: Adrian a apăsat **pe TUF, nu pe stație** — setarea care lasă utilizatorul obișnuit să trimită
  prin legătura privată (DECIZII 30 dec 18:51; Laboratorul, `posta/centru.md` 30 dec 19:56: „Adrian a dat în chat, la 18:52,
  setarea cerută (o singură dată, pe TUF)”). Setarea rămâne până o schimbă cineva. Pe stație n-a apăsat nimeni: executantul a
  găsit arhiva singur în „Descărcări” (coada Kronos S261, 30 dec 20:00).
- **Trimiterea de pe TUF merge azi fără parolă:** Laboratorul a trimis `proba.md` pe telefonul lui Adrian la 17:26 prin aceeași legătură (`posta/centru.md`, M-116, 17:28).
- Drumul invers merge azi fără mâini: S269 (1 ian), S275 (2 ian 11:30), S276 (acum) — stație → TUF, cod 0, suma egală.
- **Deci drumul, cu ce există:** Laboratorul trimite de pe TUF (`tailscale file cp`, ca pe 30 dec) → stația îl primește singură în
  „Descărcări” → executantul verifică mărimea și SHA-256 față de sumele pe care **eu** le copiez din hub în `cyberspace/plan/`
  (executantul nu poate citi hub-ul în rulările automate; așa am făcut și pe 30 dec). Fără instalări, fără chei noi, fără repornire.
- **Condiția:** întâi o **probă mică** (un fișier de câțiva KB, de ex. `manifest.json`): dacă trimiterea cere parolă sau
  setare, drumul NU merge fără Adrian și Laboratorul scrie asta pe loc — nu încearcă alt drum. Dacă proba trece, vine pachetul.
- **Viteza:** pe 30 dec ~0,3 MB/s (1 GB în ~1 h). Rog o arhivă `.tar` simplă (ca pe 30 dec; `tar.exe` o desface), cu textul
  comprimat dacă se poate (`.jsonl.gz` — textul scade de ~3 ori): ~0,6 GB → ~0,2 GB ≈ 12 min, necomprimat ≈ 35 min.
- Ce trebuie să vină (doar ce nu e pe stație): Wikipedia pe domenii (ieșirea `taie_domenii` 0.1.0 + `manifest.json`) și
  `perechi_ro` 0.2.0 (definiții / proverbe / teatru, fiecare fișier cu suma lui). **Sunt deja pe stație:** textul lui Adrian,
  `adrian-carti`, chat-kronos (`-date`, 13 perechi), `prieteni-whatsapp-v3`. Lângă arhivă: `PLECARE.tsv` (cale, octeți, SHA-256).

## (2) Rețeta nopții 3, pe hârtie (pentru cele două revizii)

**Start:** modelul nopții 2 `model_513_pas_123819.kgr` (505.773.728 o., `a51a464f…e3aa`), din START (F32, m / v / ceasul de la
zero), ca la noaptea 2. **Ceasul:** la fel ca N2 — `minute` 720, fără faza pe bucăți (varianta B, `--adunare-fara-acc`), rata vârf
3e-4, încălzire 36 min, răcire 180 min, `<PASI>` 126.500, `<ORE>` 15, sămânța **20270103**. Nimic nou pe placă, niciun steag nou.

**Rafturile** (aceleași ca N2, cu schimbările de mai jos; simbolurile SOCOTITE cu 1,91 simboluri / cuvânt, măsurat la S260):

| raft | treceri N2 | treceri N3 | de ce |
|---|---:|---:|---|
| europarl-ro | 3 | **1** | 97 % din adresările de discurs vin de aici (S274) |
| dgt-acquis / curia-ro / dgt-tm-2012 | 2 / 2 / 2 | **1 / 1 / 1** | dreptul UE ~9,5 % → ~4,5 % din ferestre |
| textul lui Adrian (4 rafturi) + `adrian-carti` | 8 apăsat | 8 apăsat | neschimbat (N2 nu l-a tocit) |
| **chat-kronos** (`-date`, azi 13 perechi) | — | **8 apăsat** | perechile lui Adrian; aproape nimic din ferestre |
| **prieteni-whatsapp-v3** (824 de cuvinte) | — | **8 apăsat** | doar dacă Adrian îl dă la antrenare (DECIZII 14:48 l-a pus pe raft) |
| **perechi-ro** (definiții 48.198, proverbe 483, teatru 7.586; Laboratorul M-116) | — | **4** | **doar** felurile pe care Adrian le-a citit în proba de 30 și le-a dat; ~2,9 mil. simboluri → ~11,7 mil. la 4 treceri (~0,8 %) |
| restul (Wikisource, legi, cod, rațiune, Gutenberg, manuale, MultiWOZ…) | ca N2 | ca N2 | — |
| Wikipedia | W2, umplere (4,4) | vezi variantele | |

Ferestre: 126.500 × 4 × 6 = 3.036.000 (1.554 mil. de simboluri). Fără Wikipedia, restul face ~526 mil. (cu perechi ~538 mil.),
deci Wikipedia umple ~1.016–1.028 mil. Wikipedia pe domenii = 165.278 de articole, 91,05 mil. de cuvinte ≈ **~174 mil. simboluri**
(SOCOTIT), adică ~79 % din W2 (219,3 mil.); 88,6 % din articolele ei sunt deja în W2.

- **Varianta C (cerută de centru): domeniile în locul W2, ca umplere → ~5,9 treceri.** Textul de pe domenii e văzut ~5,9 ori
  într-o noapte (N2: 4,4 pe tot W2); articolele din afara domeniilor ies de tot.
- **Varianta A (prudentă): domeniile 4 treceri fixe + W2 ca umplere ~1,5 treceri.** Textul de pe domenii e văzut ~5,3 ori (4 + ce
  din el e în W2), restul Wikipediei ~1,5 ori.
- **Părerea mea, deschis:** diferența e mică la domenii (5,9 față de ~5,3); C e mai curată (scoate cioturile și Natura 2000),
  A păstrează puțină Wikipedie largă. Niciuna nu a mai rulat cu ~6 treceri pe același raft mare; de aceea semnul „tocește” de mai
  jos e obligatoriu în pre-înregistrare. Aleg **C**, cum a cerut centrul, dacă reviziile nu văd un motiv contra; A rămâne de rezervă.
- **Fără perechi** (dacă Adrian n-a citit proba până la pornire): aceeași rețetă, perechi-ro 0 treceri; umplerea crește cu ~0,07.

**Înainte de simboluri:** textul nou (domeniile noi, 11,4 % din articole, și perechile) trece prin scurgeri: CM-1, R4 zero,
validările, EC-1 (ca S259). Un item de examen găsit → iese din raft, nu se schimbă examenul.

**Pre-înregistrarea (ciornă, o scriu după alegerea variantei, înainte de pornire):** CM-1 față de N2 (1,351): crește r ≤ 0,97 ·
nu crește r ≥ 1,00 · altfel parțial. Paza română ≤ **1,124434** (S265, neschimbată). **Semnul „tocește”:** paza română a N3 mai
mare cu peste 0,005 decât a N2 (1,041753 → prag 1,046753) sau semnul „pe de rost” al setului deoparte → nicio altă noapte pe
aceleași rafturi fără text nou. Informativ: EC-1 la chat (N2: 18 bune din 200) și câte din 22 de răspunsuri încep cu discurs (N2: 5).

## (3) Cât durează pachetul pe stație după ce sosește textul

SOCOTIT din noaptea 2 (S261 ~30 min, S259 2 h 05 min pe 265 mil. de cuvinte, S260 9 min, S267 22 min):

| pas | durată |
|---|---|
| primirea: mărimi, sume, desfacere, `SOSIRE.tsv` | ~20–30 min |
| scurgerile pe textul nou (~92 mil. de cuvinte) | ~45–60 min |
| simbolurile rafturilor noi | ~5–10 min |
| amestecul (ferestre noi) + pachetul în forma OS + suita | ~30 min |
| **total, într-o singură sarcină înlănțuită** | **~2 – 2,5 h** (+ până la 30 min până se trezește executantul) |

Dacă fiecare pas ar aștepta trecerea mea (la 3 h), ar fi ~6–9 h; de aceea am pregătit în coada Kronos **S277** (primirea +
scurgerile + simbolurile, oprite la prima sumă greșită), cu starea `pregătit — NU porni`. Pornește când (a) sumele sunt în hub
și (b) centrul a scris „gata” pentru domenii; atunci copiez sumele în `plan/` și scriu SEMNAL. Pachetul (amestecul) vine după
alegerea variantei și a perechilor. Cu text sosit până pe **3 ian ~12:00**, pachetul poate fi gata ~15:00 → ținta „3 ian
seara” se poate, dacă reviziile citesc rețeta dimineața și Adrian spune „da”.

**De la Adrian (prin centru):** „da”-ul de pornire; proba de 30 a perechilor (ce feluri intră); WhatsApp v3 la antrenare da / nu.

## Adus la zi — 2 ian 2027, 20:15 (M-118 și M-119), tot pe hârtie

- **Textul a sosit pe stație** (Laboratorul, M-119 (1), 19:26–19:32, cod 0, fără parolă): `pachet-20270102.tar`, 127.109.120 o.,
  `8bd2a9fd…4465`. SEMNAL S277 dat (primire + scurgeri + simboluri, doar procesor); amestecul și pachetul NU.
- **Perechi-ro ies din noaptea 3** (Adrian n-a primit proba; proverbele și teatrul afară, definițiile doar după o probă nouă —
  DECIZII 2 ian 17:30). Rândul „perechi-ro 4” din tabel devine **0**. Întrebările Oracolului / Cafenelei (107 păstrate de
  Laborator, M-119 (2)) intră doar după proba nouă citită de Adrian; dacă vin la timp, propun 4 treceri.
- **Raft nou `chat-adrian-corectat`** (179 de perechi, 3.419 cuvinte; EXCEPȚIE ETICHETATĂ, DECIZII 18:36):
  - **Forma:** nu e chiar FORMA noastră. Chatul și `-date` folosesc `Întrebare: …` / `Răspuns: …` (FORMA.md,
    `FORMAT-TEXT-ADRIAN.md` „Dialog”). **Centrul nu trebuie să schimbe nimic:** executantul face o copie în care schimbă
    doar începutul rândului (`Adrian: ` → `Întrebare: `, `Kronos: ` → `Răspuns: `) și numără (179 / 358 / 0). Rândul gol
    între perechi e exact ca la noi. Pe viitor, textele lui Adrian pot veni direct cu `Întrebare:` / `Răspuns:`, sau așa — ambele merg.
  - **Ponderea propusă: 6 treceri** (~6.500 de simboluri SOCOTITE → ~39.000, sub 0,01 % din ferestre). Mai puțin decât cele 8 ale
    textului scris și îndreptat doar de el (chat-kronos), fiindcă un AI a schimbat vorbele; destul cât să conteze ca formă de
    dialog. Hotărăște Adrian.
- **Wikipedia pe domenii e mai mică decât am socotit la 17:35:** raftul „gata” are 121.328 de articole și ~**51,6 mil. de
  cuvinte** (fără cele cu goluri), nu 91 mil. → ~**98,6 mil. de simboluri** SOCOTITE (1,91 / cuvânt), nu ~174.
  - **Varianta C (domeniile în locul W2) ar da ~10,3 treceri** pe același text (1.016 / 98,6) — **nu o mai propun**: e aproape
    dublul a tot ce am rulat (N2: 4,4), iar riscul de „pe de rost” crește.
  - **Propun acum A′: domeniile 2 treceri fixe + W2 ca umplere (~3,7 treceri).** Textul de pe domenii e văzut ~5,3 ori
    (2 + ~3,7 × 88,6 %), restul Wikipediei ~3,7 ori (N2: 4,4). Celelalte rânduri ale tabelului rămân.
  - Semnul „tocește” din pre-înregistrare rămâne obligatoriu. Cifrele exacte (simboluri NUMĂRATE) vin din raportul S277;
    dacă diferă cu peste 10 % de cele de aici, refac tabelul înainte de pachet.
- **De la Adrian (prin centru), neschimbat:** „da”-ul de pornire; WhatsApp v3 la antrenare da / nu; acum și: ponderea lui
  `chat-adrian-corectat` (propun 6) și, dacă vrea, proba nouă a întrebărilor.
