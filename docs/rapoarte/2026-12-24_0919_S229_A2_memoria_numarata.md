# S229 — A-2 „memoria numărată la ieșire” pe modelul nopții 1 a brațului A — raport (24 dec 2026, 09:19)

**Pe scurt:** un tabel simplu care numără „ce simbol urmează după ultimele 1–4 simboluri”, numărat din exact textul pe
care l-a citit modelul, amestecat la ieșire cu modelul (7 % tabel, 93 % model), **scade nota la română cu 3,05 %**
(1,144049 → 1,109182) și **îmbunătățește și conversația** (N1 0,2408 → 0,2174). După pragurile centrului, scrise
dinainte: **„merită legat”** (A2-1), **merge și fără** (A2-2), **nu strică conversația** (A2-3). Legarea în Kronos / OS
rămâne hotărârea ta, separată.

## Ce s-a făcut

1. `stare: in_lucru` (4aa1400, 08:59). `laborator-ocupat.txt` = OCUPAT.
2. Unealta nouă `unelte/a2_memoria_numarata.py` + `teste/test_a2_memoria_numarata.py` (9 teste: numărările = cele
   numărate de mână pe un șir mic, pe una și pe trei bucăți; text mic cu numărări cunoscute; tabelul dă o distribuție
   întreagă — suma 1 pe tot vocabularul; λ = 0 = modelul la bit; T2 numără doar textul neatins; fel de simbol; refuză a
   doua rulare).
3. Pre-înregistrarea `docs/preinregistrari/2026-12-24_a2_memoria_numarata.md`, urcată la **09:07:45** (8a92a46),
   **înainte de orice notare** (proba a pornit la 09:09:20). *Antetul ei zice 09:10 — o estimare greșită cu ~2 minute;
   commitul arată ora reală.*
4. Proba de fum (doar timpul unei bucăți a șirului, cu cereri false, fără model): 54 s / bucată.
5. Rularea, prin cascadă: `lucru/cascada/S229_proba/s229.py` (suma `model.kgr` ✓, apoi `a2_memoria_numarata.py ruleaza
   --t2`), 09:09:20 – 09:16:27, **cod 0**, doar procesor (placa neatinsă). Ieșirea `lucru/a2/s229.json`.

## Ce s-a măsurat

- **Modelul:** `lucru/os/S228_bratA/` — `model.kgr` SHA-256 `98c154eb…899208a7` ✓; nota pe `model.pt`
  (`b10f71f0…b901`, aceeași înainte și după). Nimic antrenat, nimic schimbat.
- **Tabelul T1:** din primele 2.807.136 ferestre ale pachetului `S225_A_v1_t304` (cât a văzut noaptea 1), fiecare de
  516 simboluri din șirul `w2conv_kc1_be12`; fiecare pereche numărată de câte ori a văzut-o modelul. Tot șirul trecut
  (1,35 mld. poziții), 1,448 mld. „vederi”. Filtrele pachetului V1 (fără TinyStories / fabule / cod_instruct, fără
  EC-1 ținut deoparte, fără validări / examene). *De știut:* în faza a doua ferestrele au 513, nu 516 simboluri —
  numărăm cel mult 3 în plus pe fereastră (sub 0,6 %).
- **T2:** T1 + 20.270.178 simboluri scrise de oameni (wikipedia_ro, fineweb2_ro, wikisource_ro) pe care nicio
  fereastră văzută nu le-a atins. Nu textele scoase la V1, nimic descărcat.
- **Reglajul** (α, λ alese doar aici): textul de după bucata examenului din cele trei validări curate ale românei, ~50.000
  litere din fiecare (sumele în pre-înregistrare). Ales: **α = 1, λ = 0,07** (și pentru T1, și pentru T2). *α = 1 e
  marginea de jos a grilei.*

| | fără tabel | cu T1 | cu T2 |
|---|---|---|---|
| **româna** (3 texte) | **1,144049** | **1,109182 (−3,048 %)** | 1,107549 (−3,190 %) |
| — wikipedia | 0,940105 | 0,889088 | 0,887781 |
| — web | 1,241846 | 1,231710 | 1,231482 |
| — cărți | 1,287157 | 1,242799 | 1,239019 |
| zgomotul (jumătăți pare / impare) | | 3,089 / 3,006 % → **0,083** | 3,197 / 3,185 % → 0,012 |
| **N1** (EC-1) | **0,2408** | **0,2174 (−0,0234)** | 0,2172 |
| reglajul | 1,252090 | 1,233497 | 1,233086 |
| simboluri văzute (12 înainte în învățare, 3.767) | | −13,8 % | −13,8 % |
| simboluri nevăzute (80.498) | | **−2,74 %** | −2,89 % |
| continuare de cuvânt (26.735) | | −8,33 % | −8,51 % |
| început de cuvânt (36.273) | | −1,92 % | −2,08 % |
| nume (4.124) | | −4,46 % | −4,54 % |
| cifre (2.562) | | **+0,18 % (puțin mai rău)** | +0,19 % |
| semne (14.604) | | −0,41 % | −0,48 % |

- **λ = 0:** româna 1,1440494 (S228: 1,1440495) și N1 0,24078 — aceleași la ultima cifră scrisă.
- **Costul:** tabelul ținut 0,018 GB (doar contextele textelor notate); numărarea 5,5 min pe 6 procese; căutarea
  simbol cu simbol 0,061 ms. **Un tabel întreg** (ca să meargă și la generare liberă) nu l-am făcut: estimez ~15–65 GB
  în RAM (nemăsurat).
- **Verificare făcută după rezultat, doar informativă:** la N1, 55 % din simbolurile notate au contextul de 12 simboluri
  prezent în bucata de conversație din învățare (`chat_dialog` 98 %, `chat_social` 89 %, `chat_fapt` 25 %); 860 din
  1.500 de răspunsuri scurte apar întocmai acolo (formule ca „Cu plăcere!”), nu ca înregistrări copiate (acelea au fost
  scoase la S217). Deci câștigul la N1 vine mai ales din formulele repetate. Nu schimbă pragurile.

## Verdictul (strict după pragurile scrise dinainte, pe T1)

- **A2-2 — merge și fără: TRECE.**
- **A2-1 — ajută: „MERITĂ LEGAT”** (3,048 % ≥ 2 % și > 2 × 0,083).
- **A2-3 — nu strică conversația: TRECE** (N1 chiar mai bun cu 0,0234; pragul: cel mult 0,002 mai slab).
- **Predicțiile:** a mea (~1,2 %, „mic, se reține”) a fost **greșită**; a centrului la română (−1 … −3 %) e atinsă la
  margine (3,05 %), iar „pe nevăzut < 1 %” e **infirmată** (−2,74 % pe nevăzut).
- **Limitele:** α la marginea grilei (poate și mai bine cu α < 1 — neîncercat, grila nu se lărgește după cifre);
  tabelul e doar pentru textele notate; la cifre ajută deloc (+0,18 %).
- T2 (cu textul nevăzut în plus) aduce încă ~0,14 puncte — puțin.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest`: **1796 trec, 1 sărit** (8 min 49 s; înainte 1787 + cele 9 noi).
`laborator-ocupat.txt` = LIBER.

## Ce aștept de la tine (Adrian)

- Nimic urgent. Dacă vrei să mergem mai departe: **legarea tabelului în Kronos / OS e hotărâre separată** (cere și un
  tabel întreg, ~15–65 GB în RAM, sau unul tăiat). Eu nu leg nimic singur.

## Fișierele

- `unelte/a2_memoria_numarata.py`, `teste/test_a2_memoria_numarata.py`
- `docs/preinregistrari/2026-12-24_a2_memoria_numarata.md` (închisă, cu „Ce a ieșit” și „Verdictul”)
- `lucru/a2/s229.json` (toate cifrele, grila întreagă), `lucru/cascada/S229.log`, `lucru/cascada/S229_proba/`
  (`s229.py`, `fum.py`, `cifre.py`, `scurgere_n1.py` → `scurgere_n1.json`)
