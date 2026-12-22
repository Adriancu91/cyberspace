# C-205, pasul 2: inventarul pentru conversația în română antrenată în OS (S215, 22 dec 2026)

Scris de executant, doar din ce există deja pe disc și în repo. Nimic descărcat, șters, antrenat sau schimbat; placa
neatinsă. Nicio mărime aleasă: o propune supraveghetorul, hotărăște Adrian.

Cum am adunat: am citit fișierele din repo (`date/conversatie/`, `lucru/conversatie_chat*/`, `lucru/stocare/modele/`,
`lucru/export/`, `docs/integrare_kronos/`, `docs/rapoarte/`, `plan/coada.md`, `unelte/`, `module/`). Am numărat
înregistrările ca rânduri nevide (un rând JSONL = o înregistrare). Mărimile în octeți sunt din `ls -l`, sau din
rapoarte și `manifest.json` acolo unde scrie asta. Hub-ul (`integrare/cyber-gpu/C-205/`) nu l-am putut citi de pe
workstation, pentru că `gh api` cere aprobarea unui om. Cifra Cyber-GPU de mai jos e cea citată în nota supraveghetorului
din `plan/coada.md` (S215).

---

## 1. Datele de conversație în română deja pe disc

### 1a. `date/conversatie/` (octombrie, linia „conversație” veche)

| set | octeți | înregistrări | cum a fost făcut | licența, cum e notată |
|---|---:|---:|---|---|
| `toate.jsonl` | 15.663.272 | 26.798 | generat de profesorul Qwen (`Qwen/Qwen3-4B-Instruct-2507`); conține și rândurile scoase („română liberă de la Qwen, scoasă de Adrian, 15 oct”) | modelul Qwen: Apache 2.0 (`module/profesor_qwen.py:3`); datele: **licență nenotată** |
| `toate_inainte_20261015_104813.jsonl` / `_111755.jsonl` | 3.044.835 / 3.524.106 | 5.958 / 6.798 | copii mai vechi ale lui `toate.jsonl` | licență nenotată |
| `traduceri.jsonl` | 1.869.087 | 2.995 | tradus din engleză cu `Helsinki-NLP/opus-mt-en-ro`; **exclus** (`surse_excluse.txt`) | modelul: Apache 2.0 (`unelte/traduce_conversatie.py:4`); datele: licență nenotată |
| `nu_stiu_ro.jsonl` | 90.702 | 400 | răspunsuri „nu știu”, scrise de Claude Code din șabloane | licență nenotată |
| `wikipedia.jsonl` (+ `_v1_15oct`, `_v2_16oct`, `_v2a_16oct`) | 2.445.464 (+ 2.982.348 / 3.151.727 / 3.131.486) | 8.000 fiecare | întrebări și răspunsuri din Wikipedia RO | „wikipedia_ro (CC BY-SA 4.0)”, în înregistrări |
| `antrenare.jsonl` / `antrenare.txt` | 6.001.158 / 2.426.566 | 13.446 / 40.338 rânduri | amestecul din 18 oct (`info.json`: profesor_zi_en 3.731, wiki_ro 7.948, nu_stiu_ro 400 …) | mixt, ca mai sus |
| `antrenare_15oct.jsonl` / `.txt` | 2.720.443 / 872.106 | 4.798 / 14.394 rânduri | versiunea din 15 oct | mixt |
| `text/antrenare.jsonl` | — | 19.668 | perechi „din text” (Wikipedia RO), `unelte/conversatie_text.py` | CC BY-SA 4.0 (`info.json`) |
| `text_v2/` și `proba_v2_s11/antrenare.jsonl` | — | 24.149 fiecare | la fel | CC BY-SA 4.0 |
| `text_v3/antrenare.jsonl` (+ `tipuri_noi.jsonl`) | 13.043.348 (+ 1.623.157) | 27.468 (+ 3.319) | `conversatie_text.py`, 16.000 de articole (text 21.774, „nu scrie” 5.444, conversație 250) | „wikipedia_ro (CC BY-SA 4.0)” (`text_v3/info.json:124`) |
| `auto_v1/antrenare.jsonl` | — | 27.984 | întrebări generate automat din Wikipedia RO (generator + filtre) | CC BY-SA 4.0 (`auto_v1/info.json:9`) |
| `auto_v2/antrenare.jsonl` | 13.447.076 | 28.386 | text_v3 27.468 + 516 + 402 întrebări noi | CC BY-SA 4.0 (`auto_v2/info.json:15`) |
| `e2/f1`, `f2`, `f3`, `ruter_validare` | — | 20.564 / 4.083 / 2.821 / 2.770 | împărțirea lui text_v3 pe familii (S-urile E2) | derivat, CC BY-SA 4.0 |
| `cuvinte_ro.txt` | 7.988.797 | 615.020 rânduri | listă de cuvinte | licență nenotată |

„—” = mărimea n-am citit-o (folderul n-a fost listat în rularea asta); înregistrările sunt numărate.

### 1b. `lucru/conversatie_chat*/` (noiembrie, linia „chat” a lui #651 și 24zcj)

Niciun `*_info.json` de aici nu notează licența: **licență nenotată** (sursele de dedesubt sunt șabloane scrise de noi
plus perechi „din text” din Wikipedia RO, CC BY-SA 4.0).

| set | octeți | înregistrări | ce e |
|---|---:|---:|---|
| `conversatie_chat/perechi.jsonl` (S116) | 5.073.029 | 16.389 | chat_fapt 13.627, chat_dialog 1.362, chat_social 1.400 |
| `conversatie_chat/antrenare.jsonl` | 50.433.485 | 108.541 | setul de antrenare S116 (candidați: 35.456, 20.018.329 o) |
| `conversatie_chat2` … `chat5/antrenare.jsonl` | — | 124.536 / 122.536 / 114.457 / 141.070 | variantele intermediare |
| **`conversatie_chat6/antrenare.jsonl`** (linia 24zcj, S131) | **99.636.468** | **166.475** | chat 15.508 × 5, calcule 3.180 × 4, „din text” 25.405 × 3 (de la #651), `random.Random(1131)`; plus `perechi_sociale.jsonl` 1.400 (360.808 o) și `perechi_calcule.jsonl` 3.180 (891.769 o) |

**Unde au fost folosite:**
- `config/conv_w2_mare_24zcj.toml`: `conversatie = "lucru/conversatie_chat6/antrenare.jsonl"`, `fractie_conversatie = 0.45`.
  Pre-înregistrarea: `docs/preinregistrari/2026-11-21_w2_mare_24zcj.md`. **S131 n-a rulat** (pauza C-156 din 21 nov);
  nu există model 24zcj și nici raport S131.
- Linia #513 (`w2_romana_r1`): în lot 45 % conversație + 5 % hrană (`FISA_ANTRENARE.md` §2). **Antrenările din OS (1.6,
  1.7, S209, 1.9) au folosit doar textul W2** (`lucru/bucati/w2_amestec_be12`, 1.341.190.791 simboluri), fără conversație.
- Fișierele `module/limba_romana` (motorul de română) nu folosesc datele de conversație.

### 1c. Română generală, pe scurt (nu e conversație)

| sursă (`module/limba_romana/_surse/`) | octeți (`manifest.json`) | licența (`LICENTE.md`) |
|---|---:|---|
| Hunspell `ro_RO.dic` + `.aff` | 2.202.394 + 55.195 | GPL 2.0 / LGPL 2.1 / MPL 1.1 |
| UD RRT train / dev / test | 14.603.210 / 1.351.435 / 1.290.796 | CC BY-SA 4.0 |
| RoWN 3.0 | 43.863.547 | CC BY-SA 4.0 (antetul zice CC BY 4.0; repo-ul aplică varianta mai strictă) |
| kaikki / Wiktionary RO | 320.018.546 | CC BY-SA + GFDL |

Textul W2 (amestecul `date/ws/amestec/antrenare.txt`) e cel cu care se antrenează în OS. `date/ws/hrana_fineweb_rest/`,
cerut de configurarea 24zcj, nu l-am găsit pe disc.

**Pe scurt:** conversație „adevărată” (dialog pe mai multe replici) e foarte puțină: ~1.362 de dialoguri chat_dialog.
Restul sunt întrebare → un răspuns (fapte, „din text”, sociale, calcule). Cel mai mare set gata de folosit e `chat6`
(166.475 de înregistrări, ~100 MB, cu repetări).

---

## 2. Modelele de conversație existente

### 2a. Antrenate în Windows, cu conversație în lot

| ID | linia | arhitectura | parametri | fișiere (`ls -l`) | note | raportul |
|---|---|---|---:|---|---|---|
| **#651** (cel din chat, 8787) | `w2_mare_24zc` | 24 straturi, 12 capete, E 768, context 512, vocabular 16.384, cap legat | 183.086.592 | `lucru/stocare/modele/experiment_651.pt` 732.670.301 o; `lucru/export/kronos_651_q8_0.kgr` 206.898.464 o (SHA `2edf75ac…a0bf2`) | română curat **1,0878**; „din text” 228/320; R1 99,31; chat 25; calcule 1/200; formulări 20,5 %; neutru RO 1,0112; **20 de răspunsuri: 4/20** | `MODEL_651.md`, `docs/rapoarte/2026-11-21_0130_S129_formulari_d.md` |
| **#736** | `w2_mare_24zci` (4 h din #720) | ca #651 | 183.086.592 | `experiment_736.pt` 732.670.301 o; neexportat | română curat 1,0899; „din text” 217 (prag 218, deci rămâne #651); chat 51; calcule 90; formulări 54,0 %; **20 de răspunsuri: 7/20** (#720: 6) | S129 |
| #554 | 24 straturi | 24 × 768 | 183.086.592 | `experiment_554.pt` 732.670.301 o | „la fel” ca #513 (0,0016 mai bine pe texte nevăzute) | `2026-11-12_2000_S105_compara_554_513.md` |
| **#513** (baza din OS) | `w2_romana_r1` | 12 straturi, 12 capete, E 768, context 512, vocabular 16.384 | 98.032.128 | `experiment_513.pt` 392.400.973 o; `kronos_513_q8_0.kgr` 110.859.008 o (SHA `66f734b3…5c5859`) | română curat **1,2060**; R1 98,97; cod 0,7247; R2 0,4050 | `MODEL.md` |
| #477, #459 (rezerve) | `w2_reteta_A_cont3` / `_cont` | ca #513 | 98.032.128 | .pt 392.400.973 o; .kgr 110.859.040 o | română curat 1,2097 / 1,2162 | `MODEL.md` |

`examen_bpb` nu e notat pentru #459–#736 în rapoartele găsite.

### 2b. Antrenate în OS (rețeaua #513, doar text W2, fără conversație)

Atenție: aici „română” e `romana_bpb` (media pe Wikipedia, web, cărți), **altă scară decât „română curat”** de la 2a; nu se
compară direct.

| proba | fișierul | română | `examen_bpb` | raportul |
|---|---|---:|---:|---|
| 1.6, 2 h | `lucru/os/S200_k1_2h/model.kgr` 392.352.768 o (`model_513_pas_32990.kgr`) | 1,3311 | 0,4598 | `2026-12-19_0440_S200_nota_1_6_k1_2h.md` |
| 1.7, noapte | `lucru/os/S204_k1_noapte/` (`model_513_pas_66480.kgr`) | 1,2666 | 0,4307 | `2026-12-19_0450_S204_nota_1_7_k1_noapte.md` |
| S209, 2 h | `lucru/os/S209_k1_2h_cerut/model.kgr` 392.361.792 o (`model_513_pas_33085.kgr`) | 1,3309 | 0,4578 | `2026-12-21_0236_S209_antrenare_ceruta_din_os.md` |
| **1.9 pasul 2** | `model_513_pas_58099.kgr`, 392.361.792 o, SHA `e8277604…91e7d` | **1,3100** (nota din OS) | 0,4398 | coada S213; `plan/pentru_adrian.md` |
| **1.9 pasul 3** | `model_513_pas_117156.kgr`, f32, 374 MiB, 98.022.912 parametri, SHA `c014a83e…4c31e` | **1,2441** (nota din OS) | 0,4144 | coada S214; `plan/pentru_adrian.md` |

- Notele din Windows pentru 1.9 (S213, S214) **lipsesc încă**: fișierele sunt pe stick (`D:\kgr-din-os\`), dar nu în
  `C:\Kronos\cyber-test\kgr-din-os\`, unde le caută S213 / S214. Le aduce centrul.
- 98.022.912 (OS) față de 98.032.128 (#513): diferența e 9.216 = 12 × 768. Pare că OS-ul nu păstrează un vector de 768 pe
  fiecare strat (de exemplu o deplasare). N-am verificat; de lămurit înainte de un model nou.
- Pe stick (`D:\KRONOS\`) mai sunt `kronos_513_q8_0.kgr`, `kronos_651_q8_0.kgr` și `mic_q8_0.kgr` (vectorul de control).
  Pe disc nu există o copie separată `kronos/` de pe stick (singurul `kronos/` e codul din repo).
- Niciun model din OS n-a trecut prin examenele de conversație sau prin verificarea celor 20 de răspunsuri.

---

## 3. Examenul conversației

### Ce există

| examen | fișierul / setul | întrebări | cum se notează | fixat dinainte? |
|---|---|---:|---|---|
| conversația cu profesor | `unelte/examen_conversatie.py`, `date/conversatie/examen.json` | 80 (50 Wikipedia, 20 „nu știu”, 10 conversație); antetul uneltei spune încă „300” (setul vechi `examen_15oct.json`) | Qwen dă 1–10 față de referință, „corect” = ≥ 7; „nu știu” prin regulă de text | nu (fără amprentă) |
| chat | `unelte/examen_chat.py`, `docs/conversatie/examen_chat.json` (sămânța 127) | 200 (150 fapte + 50 sociale) | automat: cheia / cuvintele-cheie apar în răspuns | amprenta e doar în fișa datelor, nu se verifică la rulare |
| calcule | `unelte/examen_calcule.py`, `docs/conversatie/examen_calcule.json` (128) | 200 | automat: rezultatul exact | construit înaintea datelor; perechile interzise în antrenare |
| formulări | `unelte/examen_formulari.py`, `docs/conversatie/examen_formulari.json` (124) | 200 (120 calcule + 80 sociale) | automat | verificat la construcție: nicio bucată de 6 cuvinte comună cu antrenarea |
| „din text” | `docs/conversatie/examen_generalizare_401.json` / `_mare.json` / `examen_tipuri_noi.json` / `examen_scris_de_mana.json` | 60 / 80 / 180 / 30 | Qwen (≥ 7) sau `unelte/verificator_text.py` (acoperire ≥ 80 %) | doar `e3_examen.py` verifică amprenta setului său (100 de întrebări) |
| R1, răspunsuri în română | `unelte/romana_raspunsuri.py`, `lucru/romana_raspunsuri/ascuns.jsonl` | 500 | automat, fără alt AI: corect / în temă / limbă curată | **da**: `module/examen_romana.py` ține SHA-256 `3a333657…` și refuză alt set; partea R1 e oprită implicit și nu e în nicio configurare |
| cele 20 de răspunsuri | regula din `CLAUDE.md`; tabelul „e bine? (tu)” în rapoarte (ex. `2026-10-19_0930_verdict_w2_conv.md`, S129) | 20, la întâmplare | omul | nu e unealtă; răspunsurile omului nu se adună nicăieri |

`module/examen_bpb.py` (examenul oficial, păzit de paznic) nu are parte de conversație. `docs/conversatie_de_verificat.md`
are 30 de perechi de antrenare verificate de om (cel mult 3 greșite din 30).

### Ce ar lipsi pentru un examen de conversație scris dinainte (doar propunere, nu cod)

1. **Un singur set declarat „examenul de conversație”.** Acum sunt ~7 seturi, din momente diferite, cu scoruri diferite.
2. **Amprenta verificată la fiecare notare**, ca la R1 (refuză dacă setul s-a schimbat). Ideal păzit și de paznic, dar asta
   e schimbare în paznic și cere „da”-ul lui Adrian.
3. **Notare reproductibilă fără alt AI ca judecător:** cheie / cuvinte-cheie, potrivire de număr, „nu știu” prin regulă,
   plus o parte mică notată de om. Qwen rămâne doar ca notă informativă.
4. **Dialog pe mai multe replici.** Acum toate întrebările sunt „întrebare → un rând”. Ar trebui și 2–3 replici cu context
   (ținerea minte a ce s-a spus).
5. **Separarea de antrenare verificată la fiecare set de date nou**, nu doar la construcție. `unelte/scurgeri_examen.py`
   acoperă doar validările de text.
6. **Pragurile scrise în examen** (de exemplu „mai bun decât #651 cu cel puțin X”), nu doar în fiecare pre-înregistrare.
7. **Cele 20 de răspunsuri ca unealtă:** alegerea, tabelul și locul unde se adună „e bine? (tu)”. Așa se poate măsura cât de
   des greșește notarea automată.
8. **Să poată nota și modelele din OS** (fișiere `.kgr` f32 fără cheile `kronos.setari` / `kronos.vocabular`;
   `PACHET_OS.md` §342).

---

## 4. Mărimile care încap pe placa din OS (RTX 3070 Ti, sub 7.000 MB)

### Ce știu sigur

- 1.9 în OS: rețeaua #513, lot **6 × 128** (768 de simboluri pe pas), **~92,6 ms pe pas** în faza pe bucăți (cifra din
  coadă, S215).
- Cyber-GPU (după nota supraveghetorului din coadă; fișierul din hub nu l-am putut citi): azi încap **12 straturi × E 768,
  cu ~670 MiB liberi**; **16 straturi nu încap** fără cod nou în OS. N-am putut verifica dacă cei ~670 MiB sunt sub pragul
  de 7.000 MB sau sub cei 8.192 MiB ai plăcii.
- În Windows / PyTorch, la lot 12 × 512 bf16, #513 a ocupat 5.952 MB (`BANC_ANTRENARE.md`, S135). Nu se compară direct cu
  OS-ul (alt lot, alt mod de alocare).

### Cum am socotit

- **Parametrii** (verificat: dă exact 98.032.128 pentru #513): pe strat 12·E² + 13·E; plus intrarea V·E (cap legat),
  pozițiile 512·E și ultima normare 2·E.
- **Memoria stării** (greutăți f32 + gradiente + cele două momente AdamW) = **16 octeți pe parametru**.
- **Memoria activărilor** pe strat, la 6 × 128 în f32, cu socoteala obișnuită (~68·s·b·E + 10·capete·s²·b octeți):
  ~52 MB la E 768, ~65 MB la E 1024. E doar o estimare; OS-ul are alocatorul lui, iar Cyber-GPU spune că acolo e mai mult.
- **Memoria în plus față de #513** = starea în plus + activările în plus. O mărime „încape” doar dacă intră în cei ~670 MiB
  (~703 MB) liberi; cifra Cyber-GPU are întâietate față de estimarea mea.
- **ms pe pas** = 92,6 × (lucrul pe simbol al mărimii ÷ cel al lui #513). Lucrul pe simbol ∝ parametrii straturilor +
  capul (V·E) + atenția (2·straturi·128·E). Presupune că OS-ul crește liniar cu lucrul; la modelele mici placa nu e plină,
  deci viteza reală poate fi ceva mai bună.
- **Pași într-o noapte de ~5 h** = 18.000 s ÷ ms pe pas. E maximul la faza pe bucăți. 1.9 pasul 3 a făcut 117.156 de pași
  în bugetul lui, pentru că bugetul are și alte faze.

### Tabelul

| mărimea | parametri | × #513 | starea (16 o/param) | în plus față de #513 (stare + activări) | încape azi? | ms pe pas (est.) | pași în 5 h | simboluri în 5 h |
|---|---:|---:|---:|---:|---|---:|---:|---:|
| **A. #513 așa cum e** (12 × 768) | 98.032.128 | 1,00 | 1.569 MB | — | **da** (~670 MiB liberi, Cyber-GPU) | 92,6 (măsurat) | ~194.400 | ~149 mil. |
| **B. 16 × 768** | 126.383.616 | 1,29 | 2.022 MB | +454 + 208 = **~662 MB** (~631 MiB) | **nu**: la limită după estimarea mea; Cyber-GPU spune că nu încape fără cod nou | ~119,6 | ~150.500 | ~116 mil. |
| **C. 24 × 768** (= #651, ×2) | 183.086.592 | 1,87 | 2.929 MB | +1.361 + 624 = **~1.985 MB** | **nu** (de ~3 ori marja) | ~173,6 | ~103.700 | ~80 mil. |
| **D. 32 × 1024** (×4) | 420.382.720 | 4,29 | 6.726 MB | +5.158 + 1.456 = **~6.614 MB** | **nu** (doar starea e aproape de 7.000 MB) | ~396,6 | ~45.400 | ~35 mil. |

Încă o variantă, doar ca reper: **12 × 1024** are 168.458.240 de parametri (×1,72). Starea în plus e ~1.600 MB, deci nu
încape azi. Pas estimat ~158 ms, ~113.600 de pași în 5 h.

### Ce reiese (fără să aleg)

- **Azi încape doar A (#513).** Pentru orice mărime mai mare, OS-ul are nevoie întâi de cod nou care să micșoreze memoria.
  Exemple: momentele AdamW în bf16 sau pe 8 biți (16 → 12 sau ~10 o/param), recalcularea activărilor, lot mai mic cu
  adunare de gradiente. Asta e treaba OS-ului / Cyber-GPU și a „da”-ului lui Adrian.
- Cu momentele AdamW în bf16 (12 o/param), starea lui B ar fi 1.517 MB, adică sub cea de azi a lui #513 (1.569 MB).
  Cu recalcularea activărilor, B ar încăpea în marja de azi. Starea lui C ar fi 2.197 MB (+628 MB), deci la limita
  marjei de ~703 MB. D nu încape nici așa (5.045 MB doar starea). Estimare, nemăsurată.
- Un model de mărimea lui #651 (C) ar face într-o noapte ~53 % din pașii lui #513. Pentru același număr de simboluri văzute
  i-ar trebui ~2 nopți.
- **Partea care lipsește pentru C-205 nu e mărimea, ci datele:** antrenările din OS n-au avut încă deloc conversație în lot.
  Pachetele OS (`lucru/bucati/w2_amestec_be12`) sunt doar text. Pentru conversație ar trebui un pachet nou cu, de exemplu,
  `chat6` în proporția de la #513 (45 %).
