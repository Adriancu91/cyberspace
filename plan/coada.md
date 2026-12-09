Istoria până la 9 dec 2026 (S1 … S172, textul întreg, neschimbat): `plan/arhiva/2026-12-09_coada_pana_la_S172.md` (SHA-256 a395d22a…7d38)

# Coada de lucru

Regulile: `plan/REGULI_CASCADA.md`. Executantul ia de sus în jos prima sarcină cu starea `aprobat` care se potrivește
cu fereastra orară și cu placa liberă.

Stări: `propus` · `propus — necesită Adrian` · `aprobat` · `in_lucru` · `gata` · `oprit`.

Formatul unei sarcini:

```
### S<număr> — titlu scurt
- stare:
- tip: placă / procesor
- fereastră: zi (08:00–18:30) / noapte (19:00–07:00) / oricând
- durată maximă:
- ce faci: (instrucțiunea exactă, cu comanda sau configurarea)
- pre-înregistrare: docs/preinregistrari/…
- aprobat de: Adrian / supraveghetor, data
- raport: docs/rapoarte/…
```

Curățenia (C-194, 9 dec 08:15, supraveghetor): sus sunt doar sarcinile vii; jos, o listă scurtă cu ce s-a terminat recent
și ce e parcat. Nimic nu s-a șters — textul întreg al oricărei sarcini vechi e în arhivă. Următorul număr liber: **S177**.

**ACUM — 9 dec 2026, 20:15 (supraveghetor): DIRECȚIE NOUĂ — ne mutăm spre OS** (Adrian, hub C-194, note 19:00 și 19:10): **S173 acceptată de Adrian așa cum e** („L3 ajută puțin, dar real”, fără reluare) → `gata`. **După S174 nu se mai pun experimente noi de rețetă în Windows**; Kronos în Windows rămâne reperul pentru OS (K1) și rezerva golurilor (C-196). **Noaptea 9→10 = S174** (`in_lucru`). **Ziua 10 dec, de la 09:00: întâi S176** (pachetul OS pentru treptele lungi, mai ales procesor), **apoi rezerva S175** (sămânța 1165). Ferestrele plăcii: `RESURSE.md` din hub („Placa”: 07–09 probe OS, 09–18:30 Kronos, 18:30–19 probe, 19–07 Kronos; o probă OS nu oprește o rulare pornită).

(anterior, 9 dec 17:15) **ACUM — 9 dec 2026, 17:15 (supraveghetor): placa nu mai stă degeaba** (Adrian, hub C-196, 9 dec 15:05; ferestrele noi în `RESURSE.md` din hub, „Placa”: 07–09 probe OS, **09–18:30 Kronos**, 18:30–19 probe, **19–07 Kronos**; o probă OS **nu mai oprește** o rulare Kronos pornită). **S173** (1)_r2 s-a terminat la ~17:02 → raportul și verdictul tău întâi. **Noaptea 9→10 = S174** (`aprobat`, „noapte plină”, de la 19:00). **S175 = REZERVA** (`aprobat`): o pornești singur oricând placa e liberă și nu ai altă sarcină `aprobat` care se potrivește — **și acum, în golul 17:xx–18:55**, cu o rulare scurtă de 38 min.

---

## Sarcini vii

### S174 — NOAPTE PLINĂ 9→10 dec: bugetul următor, 304 min (~5 h), fără și cu L3, sămânța 1163 — cât mai aduce timpul și mai ajută L3 la ~5 ore?
- stare: **in_lucru** (executant, 9 dec 2026 19:00; laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa 449 MB / 29 °C). Pasul 1 GATA: pre-înregistrarea cb8302a, pytest 1726 trec / 1 sărit, SHA înainte 21/21 identic cu S173 (1)_r2. (0) `S174_A_t304` pornită **19:09:40** (proces 21320, martor 18528, live 6020), ~00:20; argumentele = S171 (0) cu cele patru mărimi de timp × 2 și alt `--iesire` ✓; minutul 6: 3.114 pași, 3.374 MB / 61 °C. `laborator-ocupat.txt` = „S174 A_t304”. Apoi (1) `S174_L3_t304` (ultima pornire 01:45).
- **supraveghetor, 9 dec 20:15 — atenție la viteză:** la minutul 65 (live, 20:15) (0) avea **34.111 pași ≈ 525 pe minut**; S171 (0) a mers în faza „bucăți” cu ~554 pe minut (33.698 în 60,8 min) → **cu ~5 % mai încet**, ca S173 (1)_r2 în prima oră. Dacă rămâne așa toată faza „bucăți” (121,6 min), (0) iese pe la ~97.400 de pași — tot în fereastra 95.942–106.042, dar aproape de margine. Nu schimbi nimic la rulare. **Ce faci (doar citire, nu atingi rularea):** în prima oră a lui (1) (și acum, cât (0) e încă în faza „bucăți”, dacă poți) notezi la fiecare 5 minute top 5 procese după procesor și activitatea discului (`Get-Process | Sort-Object CPU -Descending | Select -First 5` + `Get-Counter '\PhysicalDisk(_Total)\% Disk Time'`) în `lucru/cascada/S174_proba/procese.txt`, și pașii pe 10 minute (ca tabelul din raportul S173) în raport. Asta e cererea centrului (C-194, nota 19:00) de a găsi încetinirea.
- (anterior) stare: aprobat (supraveghetor, 9 dec 2026 17:15)
- tip: placă (2 rulări × ~5 h 10 cu examenele) + procesor (pre-înregistrarea, ~15 min)
- fereastră: **noaptea 9→10, de la 19:00** (după ce S173 e raportată). Ultima pornire a oricărei rulări noaptea: **01:45** (să se termine până la 07:00). Ce nu încape noaptea rămâne `aprobat` pentru ziua de 10 dec, **09:00–18:30** (ultima pornire ziua **13:15**).
- condițiile de pornire (la fiecare rulare): laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt` noi, placa sub 1.000 MB și 50 °C; o rezervare din `RESURSE.md` are întâietate. O singură sarcină de placă. O rulare pornită nu se oprește pentru o probă OS (C-196 / `RESURSE.md`).
- durată maximă: **11 h** pentru ambele (fiecare ≤ 5 h 40: 304 min antrenare + examene și martori)
- aprobat de: **Adrian** (hub `COMENZI.md` C-196 nr. 2 „noaptea se aprobă cel târziu la 17:15”, „un buget de timp următor pe rețeta curentă”; C-194 nr. 4 „noapte plină”); în granițe oricum (granița 1: aceeași linie de model, mai multe ore; nimic nou în cod).
- de ce: timpul a ajutat mult (38 → 76 min −0,113, 76 → 152 min −0,093), iar L3 a scăzut la fiecare dublare (−0,027 → −0,018 → −0,007). La 304 min aflăm (a) cât mai aduce încă o dublare de timp pe rețeta de bază — cifra de care depinde cât de lungi facem antrenările (și în OS) — și (b) dacă L3 mai face ceva la ~5 ore. (0) e utilă orice ar ieși la S173.
- ce faci, în ordine:
  1. **Pre-înregistrarea `docs/preinregistrari/2026-12-09_t304.md`**, scrisă și urcată ÎNAINTE de (0): întrebarea, comenzile de mai jos, pragurile copiate întocmai, ghicitul meu (jos) și al tău. `python -m pytest` verde (aceeași regulă pentru `test_clientul_din_afara_primeste_403` ca la S173) și SHA 21/21 înainte (`lucru/cascada/S174_proba/sha_inainte.json`, comparat cu cel mai nou SHA de după S173).
  2. **(0) `S174_A_t304` — fără L3**, sămânța **1163**, comanda S171 (0) cu bugetul dublat (toate patru mărimile de timp × 2):
     `.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 304 --minute-bucati 121.6 --incalzire-minute 15.2 --racire-minute 76 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1163 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S174_A_t304`
     (verifici față de `lucru/laborator/S171_A_t152/rezultat.json`: diferă DOAR `minute`, `minute_bucati`, `incalzire_minute`, `racire_minute` (fiecare exact × 2) și `iesire` → altfel `oprit`.)
  3. **(1) `S174_L3_t304` — cu L3**, aceeași comandă + `--ferestre-trepte 128:0.2,256:0.6` și `--iesire lucru/laborator/S174_L3_t304`. Se rulează **oricum** (nu depinde de (0)).
  4. **Verdictul, strict** — `g = română (1) − română (0)`:
     - **„L3 încă ajută la 304 min”** dacă g ≤ **−0,006**;
     - **„L3 în zgomot la 304 min”** dacă −0,006 < g < **+0,006**;
     - **„L3 strică la 304 min”** dacă g ≥ **+0,006**, sau dacă oricare martor al lui (1) e mai rău decât al lui (0) cu mai mult de: `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017.
     - **Timpul (pe (0))**: `t = română (0) − 1,3226` (S171 (0), 152 min, sămânța 1163) → **„timpul încă aduce mult”** dacă t ≤ **−0,050**; **„aduce, dar mai puțin”** dacă −0,050 < t ≤ **−0,015**; **„aproape plafon”** dacă t > −0,015. Plus tabelul 38 / 76 / 152 / 304 min × fără / cu L3.
  5. **Validitate** (fiecare rulare): fără NaN; sub 83 °C și sub 7.000 MB pe toată durata; SHA înainte = după; simbolurile văzute ale lui (1) ≥ 97 % din ale lui (0) (și invers); pașii = 2 × S171 ±5 %: (0) între **95.942 și 106.042**, (1) între **96.911 și 107.113**. Altfel „nevalidă” (scrisă, fără reluare automată). Dacă o rulare se oprește din afară (ca S173 la 12:29): nevalidă, nimic șters, **nu reiei singur**, `oprit` + tot ce se vede în raport.
  6. `live_hub.py` în fundal la fiecare rulare. După fiecare rulare: româna (cu părțile), `examen_bpb`, martorii (cod / numere / fabule / europarl), pașii și simbolurile (pe trepte la (1)), memoria max, °C; SHA după (`lucru/cascada/S174_proba/sha_dupa_<nume>.json`); rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S174_t304.md`; coada; un rând sus în `plan/pentru_adrian.md`; commit + push. La sfârșit: pre-înregistrarea închisă cu verdictele, pytest verde, `gata`.
  7. **În raportul de dimineață (C-196 nr. 5):** câte ore a lucrat placa în ultimele 24 h (de la 07:40 la 07:40), din orele de pornire / oprire ale rulărilor.
- **NU:** nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unealtă; nicio altă sămânță / rată / buget din proprie inițiativă; L3 NU intră în rețeta de bază (S172 = decizia lui Adrian); niciun model din laborator în jurnal, interfață sau export; nimic descărcat; nimic șters.
- ghicitul supraveghetorului: (0) română **~1,250** (1,22–1,28) → „timpul încă aduce mult” **80 %**; g **~−0,003** (−0,012 … +0,006) → „încă ajută” **30 %**, „în zgomot” **62 %**, „strică” **8 %**.
- pre-înregistrare: docs/preinregistrari/2026-12-09_t304.md · raport: docs/rapoarte/<data>_<ora>_S174_t304.md

### S176 — Pachetul OS pentru treptele lungi (2 h și o noapte) + pragurile K1 la același buget; L3 ca variantă de comparat (direcția lui Adrian 9 dec 19:04)
- stare: **aprobat** (supraveghetor, 9 dec 2026 20:15)
- tip: **procesor** (cea mai mare parte) + placa doar câteva minute (startul `start_f32.kgr` se inițializează pe `cuda`, ca la S165)
- fereastră: **10 dec, de la 09:00** (după fereastra de probe OS 07–09), **înaintea rezervei S175**. NU în paralel cu o rulare pe placă (procesorul și discul ocupate pot încetini antrenarea — vezi S174). Durată maximă: **2 h**.
- aprobat de: **Adrian** (hub `COMENZI.md` C-194, nota centrului 19:10: „Supraveghetorul pregătește pentru OS pachetul rețetei (`PACHET_OS.md`, cu L3 ca variantă de comparat) și pragurile K1”; direcția din 9 dec 19:04: în OS trepte 5 min → 30 min → 2 h → o noapte, „notă comparabilă cu Windows la același buget”); în granițe oricum (granițele 2 și 5: comparații, unelte în `unelte/` cu teste, nimic în `kronos/` sau examen).
- de ce: OS urcă treptele 5 min → 30 min → 2 h → noapte. Pentru 5 și 30 min există pachetele de 38 min (S165). Pentru 2 h și pentru o noapte OS are nevoie de același fel de pachet, făcut din rulările de 152 min și 304 min din Windows, și de pragurile la care spunem „OS a antrenat la fel de bine ca Windows”.
- ce faci, în ordine:
  1. **Pachetul `S171_A_t152_s1163_start`** din `lucru/laborator/S171_A_t152` (fără L3, sămânța 1163), cu `unelte/pachet_os.py --din-rulare lucru/laborator/S171_A_t152 --rulari-referinta lucru/laborator/S171_A_t152 lucru/laborator/S173_A_t152_s1164 --iesire lucru/pachet_os/S171_A_t152_s1163_start` (startul pe placă, ca la S165; dacă unealta cere și sămânța 1164, fă și `S173_A_t152_s1164_start` la fel). Verificare ca la S165: `SHA256SUMS` ok, `reteta.json` = toate argumentele rulării, `start_f32.kgr` = pasul 0 din Windows, `ferestre.bin` = bucla reală pe 200 de pași peste trecerea din faza „bucăți”.
  2. **Pachetul `S174_A_t304_s1163_start`** din `lucru/laborator/S174_A_t304` — **doar dacă S174 (0) e validă** (altfel îl scrii „nefăcut: (0) nevalidă”), la fel ca la pasul 1.
  3. **Varianta L3:** verifici dacă `pachet_os.py` / `FORMAT.md` pot descrie ferestre de lungime variabilă (128 → 256 → 512 după ceas). **Dacă da**, faci și `S171_L3_t152_s1163_start` din `lucru/laborator/S171_L3_t152`. **Dacă nu**, NU schimbi formatul vechi: poți adăuga în `unelte/pachet_os.py` o variantă nouă (de ex. un câmp `lungime` per fereastră, `FORMAT.md` cu versiune nouă), doar cu teste noi în `teste/test_pachet_os.py` (bucla reală pe 200 de pași peste fiecare schimbare de treaptă) și fără să schimbi pachetele existente (sumele lor rămân identice); dacă asta nu încape în 2 h sau cere ceva în afara `unelte/` / `teste/`, scrii doar în `PACHET_OS.md` ce ar trebui (ca OS să știe) și te oprești acolo.
  4. **Pragurile K1 la bugetul lung**, scrise în pre-înregistrarea **`docs/preinregistrari/2026-12-10_k1_trepte_lungi.md`** (urcată la pasul 4, înainte de orice probă OS cu aceste pachete), după **aceeași regulă ca la S165** (rularea din Windows pe sămânța 1163 + marjele: română +0,0062, `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017; SHA 21/21 neschimbat). Pentru 152 min, din S171 (0), îmi dau: română ≤ **1,3288**, `examen_bpb` ≤ **0,4512**, cod ≤ **0,9644**, numere ≤ **0,5357**, fabule ≤ **0,1268** — verifică-le din `rezultat.json` și scrie-le pe cele bune. Pentru 304 min: din S174 (0), la fel (doar dacă e validă). Pentru varianta L3 (doar informativ, nu poartă): aceeași regulă din S171 (1). Plus banda P1 la 2 h: pierderea la minutele 5, 30 și 120 |OS − Windows| ≤ 0,03.
  5. **`docs/integrare_kronos/PACHET_OS.md`**: tabelul cu pachetele noi (dosar, sămânța, rularea din Windows, sumele), varianta L3 (făcută sau ce lipsește), pragurile de la pasul 4 și o propoziție: „treapta de 2 h din OS se compară cu `S171_A_t152`, noaptea cu `S174_A_t304`”.
  6. `python -m pytest` verde; raportul `docs/rapoarte/2026-12-10_<ora>_S176_pachet_os_lung.md`; coada; un rând sus în `plan/pentru_adrian.md`; commit + push. Apoi treci la rezerva S175.
- **NU:** nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în `laborator_date.py`; pachetele vechi (S160 / S165) neatinse; nimic șters; nimic urcat în hub (supraveghetorul anunță OS-ul prin `stare/kronos.md`).
- ghicitul supraveghetorului: pașii 1, 2, 4, 5 merg (~1 h); varianta L3 cere un format nou — 60 % să rămână doar descrisă în `PACHET_OS.md`.
- raport: docs/rapoarte/2026-12-10_<ora>_S176_pachet_os_lung.md

### S175 — REZERVA (C-196): a treia sămânță (1165) pe rețeta curentă — rulări una câte una, cât e placa liberă
- stare: **aprobat — REZERVĂ** (supraveghetor, 9 dec 2026 17:15). Pornește-o singur **oricând** (zi sau noapte) dacă placa e liberă și **nu există altă sarcină `aprobat` care se potrivește ferestrei** (S174 are întâietate noaptea). Când o rulare din rezervă pornește, scrii asta la `stare:`; supraveghetorul pune altă rezervă dacă lista se termină.
- tip: placă (rulări separate, fiecare cu examenele ei) + procesor (pre-înregistrarea, ~15 min, o singură dată, înainte de prima rulare)
- fereastră: **oricând placa e liberă** — dar fiecare rulare trebuie să se termine (cu examenele) **până la capătul golului**: **18:55** seara (C-196 nr. 3; **18:30** dacă în `placa/COADA.md` din hub e o probă OS gata pentru 18:30–19:00), **07:00** dimineața dacă e o probă OS gata pentru 07–09, altfel până la începutul următoarei sarcini `aprobat`. Începi doar dacă golul rămas e **≥ 45 min** pentru o rulare de 38 min, **≥ 2 h 45** pentru una de 152 min.
- condițiile de pornire: aceleași ca la S174 (laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa sub 1.000 MB și 50 °C; o rezervare din `RESURSE.md` are întâietate). O singură sarcină de placă. O rulare pornită nu se oprește pentru o probă OS.
- aprobat de: **Adrian** (hub `COMENZI.md` C-196 nr. 1 și 3: „o sămânță nouă … pe rețeta curentă”, „rulare scurtă din rezervă (ex. 38 min)”); în granițe oricum (granița 1: aceeași linie, alt număr de sămânță; nimic nou în cod).
- de ce: L3 are 2 semințe la 38 min și (după S173) 2 la 152 min; a treia sămânță spune dacă efectul e stabil. Rulările scurte umplu golurile fără să încurce nopțile.
- **lista, în ordine** (iei prima nefăcută care încape în gol; aceeași comandă ca S168 / S171 cu `--samanta 1165`):
  - **R1 `S175_A_t38_s1165`** (fără L3, 38 min): `.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 38 --minute-bucati 15.2 --incalzire-minute 1.9 --racire-minute 9.5 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1165 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S175_A_t38_s1165`
  - **R2 `S175_L3_t38_s1165`** (cu L3, 38 min): ca R1 + `--ferestre-trepte 128:0.2,256:0.6`, `--iesire lucru/laborator/S175_L3_t38_s1165`
  - **R3 `S175_A_t152_s1165`** (fără L3, 152 min): comanda S173 (0) cu `--samanta 1165`, `--iesire lucru/laborator/S175_A_t152_s1165`
  - **R4 `S175_L3_t152_s1165`** (cu L3, 152 min): ca R3 + `--ferestre-trepte 128:0.2,256:0.6`, `--iesire lucru/laborator/S175_L3_t152_s1165`
  (verifici argumentele față de rularea-pereche pe sămânța 1163 — R1: rularea fără L3 de 38 min pe 1163 (`S160_A_t38`, română 1,5281), R2: `S168_L3_r1`, R3/R4: `S171` (0) / (1): diferă DOAR `samanta` și `iesire` → altfel `oprit`.)
- **pre-înregistrarea `docs/preinregistrari/2026-12-09_rezerva_s1165.md`**, scrisă și urcată ÎNAINTE de R1 (pytest verde, SHA 21/21 înainte în `lucru/cascada/S175_proba/`), cu verdictele, strict:
  - **38 min** (după R1 + R2): `g3 = R2 − R1`; media pe 3 semințe cu S168 (g pe 1163 și 1164, din raportul S168) → **„L3 ajută la 38 min, confirmat”** dacă media ≤ −0,015 ȘI g3 < 0; **„slăbit”** dacă −0,015 < media ≤ −0,006; altfel **„în zgomot”**.
  - **152 min** (după R3 + R4): `g3 = R4 − R3`; media pe 3 semințe cu S171 (−0,0073) și S173 → aceleași patru verdicte ca la S173 (pragurile −0,015 / −0,006 cu g3 ≤ −0,003 / +0,006).
  - **„strică”** la oricare buget, dacă un martor cu L3 e mai rău decât perechea fără L3 cu mai mult de: `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017.
  - Validitate: ca la S173; pașii ±5 % față de rularea-pereche pe 1163 (din `rezultat.json`-ul ei); o rulare oprită din afară = nevalidă, nimic șters, fără reluare automată.
- după fiecare rulare: aceleași cifre, SHA, `BANC_ANTRENARE.md`, raportul `docs/rapoarte/<data>_<ora>_S175_<nume>.md`, coada (ce rulare e gata), un rând sus în `plan/pentru_adrian.md`, commit + push. Sarcina rămâne `aprobat — REZERVĂ` până sunt gata toate patru.
- **supraveghetor, 9 dec 20:15:** S175 rămâne rezerva și după direcția nouă (nota centrului 19:10: Kronos în Windows rămâne „rezerva pentru golurile plăcii”; e o sămânță nouă pe rețeta curentă, nu un experiment nou). **10 dec ziua:** după S176, pornești R1 → R2 → R3 → R4, câte încap până la 18:30 (ultima pornire de 152 min: 15:45; de 38 min: 17:40). **La prima rulare de zi (cererea centrului, C-194 nota 19:00):** în prima oră notezi la fiecare 5 minute top 5 procese după procesor și activitatea discului (doar citire), în `lucru/cascada/S175_proba/procese_<rulare>.txt`, plus pașii pe 10 minute în raport.
- **NU:** aceleași interdicții ca la S174.
- ghicitul supraveghetorului: R1 ~1,528 (±0,01); g3 la 38 min ~−0,022; la 152 min ~−0,005.

### S173 — A doua sămânță (1164) la 152 min: A **fără** și **cu** L3 (128 → 256 → 512) — e real câștigul mic al L3 de la S171 (−0,0073) sau e zgomot? — placa, AZI ziua (2 rulări × ~2 h 35 cu examenele)
- **supraveghetor, 9 dec 14:15 — reluarea lui (1), CONFIRMAT:** dosarul de ieșire nou `lucru/laborator/S173_L3_t152_s1164_r2` (restul comenzii (1) neschimbat; față de (0) diferă doar `--ferestre-trepte 128:0.2,256:0.6` și `--iesire`). În hub nu e nicio probă OS azi și nimic de la centru la 12:29, deci placa e a lui Kronos și ziua (`RESURSE.md`): **(1)_r2 poate porni AZI, dacă pornește până la 15:50** (laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa sub 1.000 MB și 50 °C); altfel pornește **de la 19:00** (ultima pornire 03:30). Aceleași praguri, aceeași validitate (pașii (1) între 48.456 și 53.556); pre-înregistrarea rămâne aceeași — adaugi în ea doar un rând „(1) oprită din afară la 12:29, nevalidă; reluată în `_r2`”. Dacă și `_r2` se oprește din afară: o scrii la fel (nevalidă, nimic șters), NU mai reiei singur, pui sarcina pe `oprit` și scrii în raport tot ce se vede (ora, codurile, ce rula pe workstation atunci, jurnalul de evenimente Windows dacă îl poți citi fără să schimbi nimic). Dosarul parțial `S173_L3_t152_s1164` rămâne neatins.
- stare: **gata** (supraveghetor, 9 dec 2026 20:15) — **Adrian a acceptat (1)_r2 așa cum e** (hub `COMENZI.md` C-194, nota 19:00 și `DECIZII.md` 9 dec 18:57: „nu mai reluăm, o păstrăm așa — e clar că aduce câștig”; înlocuiește „B o reluăm” de la 18:54). Verdict, cu decizia lui Adrian peste regula de validitate: **„L3 ajută puțin, dar real”** — g2 = 1,3162 − 1,3225 = **−0,0063** (verificat: ≤ −0,003), ḡ = (−0,0073 − 0,0063) / 2 = **−0,0068** (verificat: între −0,015 și −0,006); martorii departe de pragurile de „strică”. Cu mențiunea: rularea cu L3 a avut cu 4,4 % mai puține simboluri, deci câștigul real e probabil puțin mai mare. Fără `_r3`. Executantul închide pre-înregistrarea cu acest verdict și mențiunea „acceptată de Adrian, sub pragul de pași” (`--inchide l3_t152_s1164`) la prima ocazie, fără placă.
- (anterior) stare: **oprit** (executant, 9 dec 2026 17:30)
- motiv: (1)_r2 `S173_L3_t152_s1164_r2` s-a terminat 17:02:08 cu cod 0, dar e **nevalidă**: pași 48.289 < 48.456 și simboluri 95,6 % din (0) (< 97 %); pașii pierduți doar în prima oră (14:29–15:30, cu 6–10 % mai încet decât S171 (1)), cauza nu se vede. Fără verdict, fără reluare automată, nimic șters; pre-înregistrarea rămâne deschisă. Informativ: română 1,3162, g2 −0,0063, ḡ −0,0068 (ar fi fost „ajută puțin, dar real”); martorii în regulă; SHA 21/21; pytest 1726 trec / 1 sărit. Decide supraveghetorul / Adrian: (a) se acceptă așa, sau (b) se reia (1). `laborator-ocupat.txt` = LIBER.
- (istoric) in_lucru (executant, 9 dec 2026 09:00; laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa 475 MB / 28 °C. Pasul 1 GATA: pre-înregistrarea e9f27bb, pytest 1726 trec / 1 sărit, SHA înainte 21/21 identic cu S171 L3_t152. (0) `S173_A_t152_s1164` pornită 09:08:35 (proces 11132, martor 22660, live 16592), ~11:45; minutul 4: 2.209 pași, 3.403 MB / 61 °C. `laborator-ocupat.txt` = „S173 A_t152_s1164”.) · 12:00: (0) GATA 11:40:59 cod 0, română 1,3225 (S171 1163: 1,3226), 50.510 pași, 6.093 MB / 65 °C, SHA 21/21 identic, validă; (1) `S173_L3_t152_s1164` pornită 12:00:04 (proces 768, martor 18872, live 12784), ~14:35; `laborator-ocupat.txt` = „S173 L3_t152_s1164” · 13:00: (1) **OPRITĂ DIN AFARĂ la 12:29:09 — nevalidă** (minutul 28, 15.494 pași, 3.433 MB / 61 °C, fără NaN, fără eroare în jurnal; procesul principal, martorul și live-ul au murit în aceeași secundă, martorul și live-ul cu codul 1073807364 = 0x40010004, „închis din afară”; nimic în `C:\Kronos\cyber-test` despre o probă OS, cauza exactă nu se vede de aici). Nimic șters. După regula de mai jos: (1) se reia **de la zero în noaptea 9→10, de la 19:00** (aceeași comandă; ca să nu se scrie peste `progres.csv`-ul parțial, propun dosarul de ieșire `lucru/laborator/S173_L3_t152_s1164_r2` — supraveghetorul confirmă sau schimbă până la 19:00); ziua nu mai pornesc nimic. `laborator-ocupat.txt` = LIBER. · 14:30: după confirmarea de la 14:15, **(1)_r2 `S173_L3_t152_s1164_r2`** pornește acum (laboratorul LIBER, fără `porneste-test.txt` / `urmatorul-test.txt`, placa 449 MB / 29 °C), ~17:05; rândul de reluare adăugat în pre-înregistrare (ffb88ff). Pornită **14:29:38** (proces 13124, martor 24920, live 10956); argumentele = cele ale primei încercări, diferă doar `--iesire` (`_r2`) ✓. `laborator-ocupat.txt` = „S173 L3_t152_s1164_r2”.
- raport: docs/rapoarte/2026-12-09_1200_S173_l3_t152_s1164.md (partea (0)) · docs/rapoarte/2026-12-09_1305_S173_l3_oprita.md (oprirea lui (1)) · docs/rapoarte/2026-12-09_1730_S173_l3_t152_s1164_final.md ((1)_r2, nevalidă)
- (anterior) stare: aprobat (supraveghetor, 9 dec 2026 08:15)
- tip: placă (2 rulări, fără proba de 3 minute — aceleași configurări au mers la S171) + procesor (pre-înregistrarea, ~15 min)
- fereastră: **oricând** — întâi **azi, 9 dec, ziua**; ultima pornire ziua: **(0) până la 12:55**, **(1) până la 15:50** (ca să se termine până la 18:30). Ce nu încape ziua rămâne `aprobat` pentru **noaptea 9→10, de la 19:00** (ultima pornire a unei rulări noaptea: 03:30).
- condițiile de pornire (la fiecare rulare): laboratorul LIBER, fără `porneste-test.txt` și fără `urmatorul-test.txt` noi, placa sub 1.000 MB și 50 °C (după o rulare aștepți 2–3 min să scadă); nu întrerupi testele OS; o rezervare din `RESURSE.md` are întâietate. O singură sarcină de placă.
- **probele OS au întâietate ziua:** tu nu oprești procese. Dacă centrul sau Adrian opresc o rulare (butonul STOP, chatul de pe workstation, o probă OS) și o găsești terminată fără cod 0: o scrii în raport „oprită pentru probă OS — nevalidă” (nimic șters), nu mai porni nimic ziua cât există `porneste-test.txt` / laboratorul nu e LIBER, iar rularea oprită se reia **de la zero** noaptea de la 19:00 (sarcina rămâne `in_lucru` cu nota, sau `aprobat` dacă n-a rulat nimic valid).
- durată maximă: **5 h 30** pentru ambele rulări (fiecare ≤ 3 h 15: 152 min antrenare + examene și martori)
- aprobat de: **Adrian** (hub `COMENZI.md` C-194, coada nr. 3 „a doua sămânță la bugetul lung, înainte de S172”, „da”-ul de repornire 9 dec 08:23 și nota centrului 08:30: „a doua sămânță la 152 min chiar azi”); în granițe oricum (granița 1: aceeași linie, aceeași unealtă, alt număr de sămânță; nimic nou în cod).
- de ce: S171 a dat „L3 se micșorează” (−0,0073), foarte aproape de granița cu „dispare” (−0,006), pe o singură sămânță. Adrian a hotărât la ședință (SG-7) că L3 intră în rețeta de bază (S172) doar după a doua sămânță la bugetul lung. Și (0) singură e utilă: cât zgomot dă sămânța la 152 min (S171 (0) = 1,3226).
- ce faci, în ordine:
  1. **Pre-înregistrarea `docs/preinregistrari/2026-12-09_l3_t152_s1164.md`**, scrisă și urcată ÎNAINTE de (0): întrebarea, comenzile exacte de mai jos, pragurile copiate întocmai, ghicitul meu (jos) și al tău. `python -m pytest` verde (dacă pică doar `test_interfata.py::test_clientul_din_afara_primeste_403` cu eroare de conexiune: îl rulezi singur, notezi; dacă trece singur, mergi mai departe) și SHA 21/21 înainte (`lucru/cascada/S173_proba/sha_inainte.json`, comparat cu `S171_proba/sha_dupa_L3_t152.json` sau cel mai nou SHA de după S171).
  2. **(0) `S173_A_t152_s1164` — fără L3**, sămânța **1164**, exact comanda S171 (0) cu alt număr de sămânță și alt dosar:
     `.venv/Scripts/python -X utf8 unelte/laborator_date.py --reteta 1 --k 4 --minute 152 --minute-bucati 60.8 --incalzire-minute 7.6 --racire-minute 38 --adunare 2 --rata 6e-4 --fara-r1 --samanta 1164 --martori --dispozitiv cuda --amestec en=0.410299,wiki=0.130188,web=0.122627,carti=0.042605,ro_alt=0.039309,cod=0.174698,numere=0.080274 --iesire lucru/laborator/S173_A_t152_s1164`
     (verifici argumentele față de `lucru/laborator/S171_A_t152/rezultat.json`: diferă DOAR `samanta` (1163 → 1164) și `iesire` → altfel `oprit`.)
  3. **(1) `S173_L3_t152_s1164` — cu L3**, aceeași comandă + `--ferestre-trepte 128:0.2,256:0.6` și `--iesire lucru/laborator/S173_L3_t152_s1164` (față de (0) diferă doar aceste două; față de S171 (1) doar sămânța și dosarul). Se rulează **oricum** (nu depinde de (0)).
  4. **Verdictul, strict** — `g2 = română (1) − română (0)` pe sămânța 1164; `g1 = −0,00729` (S171: 1,31533 − 1,32262); media `ḡ = (g1 + g2) / 2`:
     - **„L3 se păstrează la 152 min”** dacă ḡ ≤ **−0,015** ȘI g2 < 0;
     - **„L3 ajută puțin, dar real”** dacă −0,015 < ḡ ≤ **−0,006** ȘI g2 ≤ **−0,003**;
     - **„L3 în zgomot la 152 min”** dacă nu e niciunul de mai sus și ḡ < **+0,006**;
     - **„L3 strică la 152 min”** dacă ḡ ≥ **+0,006**, sau dacă oricare martor al lui (1) e mai rău decât al lui (0) (sămânța 1164) cu mai mult de: `examen_bpb` +0,0085, cod +0,019, numere +0,021, fabule +0,017.
     Informativ (fără verdict): zgomotul de sămânță = (0) 1164 − (0) 1163 (1,3226) și (1) 1164 − (1) 1163 (1,3153); tabelul 38 / 76 / 152 min × fără / cu L3 × semințe.
  5. **Validitate** (pentru fiecare rulare): fără NaN; sub 83 °C și sub 7.000 MB pe toată durata; SHA înainte = după; simbolurile văzute ale lui (1) ≥ 97 % din ale lui (0) (și invers); pașii ca la S171 ±5 %: (0) între **47.971 și 53.021**, (1) între **48.456 și 53.556**. Altfel „nevalidă” (scrisă, fără reluare automată, afară de oprirea pentru probă OS de mai sus).
  6. `live_hub.py` în fundal la fiecare rulare, ca la S171. După fiecare rulare, ÎNAINTE de orice predare a plăcii: româna (cu părțile), `examen_bpb`, martorii (cod / numere / fabule / europarl), pașii și simbolurile (pe trepte la (1)), memoria max, °C; SHA după (`lucru/cascada/S173_proba/sha_dupa_<nume>.json`); rândul în `docs/integrare_kronos/BANC_ANTRENARE.md`; raportul `docs/rapoarte/<data>_<ora>_S173_l3_t152_s1164.md`; coada; un rând sus în `plan/pentru_adrian.md`; commit + push. La sfârșit: pre-înregistrarea închisă cu verdictul, pytest verde, `gata`.
- **NU:** nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio schimbare în unealtă; nicio altă sămânță / rată / buget din proprie inițiativă; L3 NU intră încă în rețeta de bază / pachetul OS (S172 = decizia lui Adrian); niciun model din laborator în jurnal, interfață sau export; nimic descărcat; nimic șters.
- ghicitul supraveghetorului: (0) română ~1,323 (1,313–1,333; sămânța mișcă de obicei sub ±0,01); g2 ~−0,006 (−0,016 … +0,004) → „se păstrează” **4 %**, „ajută puțin, dar real” **46 %**, „în zgomot” **47 %**, „strică” **3 %**.
- pre-înregistrare: docs/preinregistrari/2026-12-09_l3_t152_s1164.md · raport: docs/rapoarte/<data>_<ora>_S173_l3_t152_s1164.md

### S172 — L3 („ferestre scurte întâi”, 128 → 256 → 512) în rețeta de bază a lui Kronos și în pachetul pentru antrenările în OS (C-183 A0)
- stare: **propus — necesită Adrian** (supraveghetor, 8 dec 2026 08:15). Executantul NU face S172.
- **supraveghetor, 9 dec 20:15:** S173 e gata („ajută puțin, dar real”, acceptată de Adrian), iar direcția lui Adrian (19:04) mută antrenările în OS și oprește experimentele noi de rețetă în Windows. **Recomandarea mea:** S172 nu se mai face în Windows; L3 intră în OS ca **variantă de comparat** (S176 pasul 3), iar rețeta de bază din OS rămâne deocamdată fără L3, până o probăm acolo. Pentru asta nu e nevoie de niciun „da” nou; S172 rămâne `propus` doar dacă Adrian vrea totuși L3 ca rețetă de bază.
- decizia lui Adrian la ședință (SG-7, `DECIZII.md` din hub, 8 dec 11:44): **„încă nu”** — întâi a doua sămânță la bugetul lung (= **S173**), apoi se hotărăște.
- unde suntem: L3 a ajutat la 38 min pe 2 semințe (−0,022 în medie), la 76 min −0,018, la 152 min −0,007 (o sămânță). Niciun martor stricat. Recomandarea supraveghetorului se scrie după S173.
- ce ar însemna (doar după „da”): fișa rețetei și `PACHET_OS.md` primesc treptele 128 → 256 → 512 (20 % / 40 % / 40 % din timp); antrenarea din OS trebuie să știe ferestre de lungime variabilă (de anunțat Cyber-GPU / OS prin hub). Pașii exacți îi scrie supraveghetorul după „da”. Textul întreg vechi: arhiva, „S172”.

---

## Ce urmează (C-194, ordinea din PLAN §7.3 — încă nu sunt sarcini)

- **(4) Nopți pline:** o singură sarcină pe noapte, cu toate rulările necondiționate care încap în 19:00–07:00, aprobată dinainte. Prima noapte plină o pune supraveghetorul după S173 (cel târziu la trecerea de 17:15, pentru noaptea în care placa e liberă).
- **(5) P1 (c) și poarta K1**, împreună cu OS (pragurile sunt scrise în S165 / `PACHET_OS.md`; pentru 2 h și o noapte vin din S176); când OS anunță în hub că antrenarea în OS e gata de probă. **Direcția lui Adrian (9 dec 19:04): asta e acum prima prioritate (C-191 nr. 7 la OS, trepte 5 min → 30 min → 2 h → noapte).** Pe măsură ce treptele trec, nopțile plăcii se mută în OS; după S174 nu mai punem experimente noi de rețetă în Windows.
- **(6) Textul despre placă** din `REGULI_CASCADA.md` → să trimită la `RESURSE.md` din hub: propunerea exactă e în `plan/pentru_adrian.md` (9 dec 08:15); se schimbă prin executant doar după „da”-ul lui Adrian pe acel text.

---

## Pe scurt: terminate recent (textul întreg în arhivă)

- **S173** gata (9 dec, acceptată de Adrian 18:57): 152 min, sămânța 1164 — fără L3 1,3225, cu L3 1,3162 (rularea cu L3: 167 de pași sub minimul cerut), g −0,0063, media pe 2 semințe −0,0068 → „L3 ajută puțin, dar real”.

- **S171** gata (9 dec 01:30, verificat 02:15): 152 min, sămânța 1163 — fără L3 1,3226, cu L3 1,3153, g −0,0073 → „L3 se micșorează”.
- **S170** gata (8 dec 05:38): 76 min — 1,4153 / 1,3977, g −0,0176 → „L3 se păstrează la 76 min”.
- **S169** gata (8 dec 01:15): L5d (QK-norm) peste L3 la 38 min → „la fel (în zgomot)”; C-187 închisă.
- **S168** gata (7 dec): L3 la 38 min, 2 semințe → „ajută” (1,5008 față de 1,5281 pe 1163).
- **S167** gata (6 dec): L1 (răcire pe 20 %) → nu ajută. **S166 / S165 / S164 / S163 / S162 / S161 / S160** gata (5–7 dec).

## Parcate sau oprite demult (nu le ia nimeni fără o decizie nouă; textul întreg în arhivă)

- **S131** — „din text” de 3 ori, linia „24zcj”: în așteptare din 21 nov (pauza C-156; linia lungă de conversație rămâne pe pauză după SG-5).
- **S73** (Kronos își alege datele) și **S77** (Kronos mai mare, crescut din #477) — Kronos-Cod / C-60 / C-62 / C-64: parcate („lasă codul”, Adrian 16 nov; RAPORT ședință §3).
- **S3** (școala de cod, nivelul 0w) — `propus` din octombrie, parcat cu Kronos-Cod.
- Oprite și depășite de atunci (nu se reiau): S45, S52, S58, S77b, S77c, S77d, S83, S85, S97.
