**Pre-înregistrarea liniei noi 16 × 768 (de la zero).** Copie neschimbată a `plan/ciorna_preinregistrare_linia_noua.md` (SHA-256 `d7d79882…8e1e`, commit `abeeb54`, 31 dec 2026 12:31), făcută de executant la cererea supraveghetorului (coada S266, 31 dec 14:15), înaintea oricărui pas de antrenare al liniei noi. **Intră în vigoare la „da”-ul de pornire al lui Adrian** (hub `DECIZII.md`); fără acel „da” nu e în vigoare. Alegerile lui Adrian de la §6 sunt cele din §12.1 (Adrian 30 dec 15:27). Pragul pazei române (§16.1) = cifra S265 (`docs/rapoarte/2026-12-31_*_S265_prag_paza.md`), scrisă înaintea primei note a liniei noi. Nimic din text nu se schimbă după vreo cifră.

# CIORNĂ v0 — pre-înregistrarea LINIEI NOI (Kronos de la zero, pe textul lui Adrian)

*Scrisă de supraveghetor la 28 dec 2026, 08:20 (`centru/PLAN-5-IANUARIE.md` B1 + B5), **înaintea oricărei cifre a liniei noi**
(pe linia nouă nu s-a antrenat nimic). **NU e în vigoare.** Devine pre-înregistrare doar după „da”-ul lui Adrian la pornire
(~3 ian, prin centru); atunci executantul o copiază neschimbată în `docs/preinregistrari/2027-01-0X_linia_noua.md`, cu
alegerile lui Adrian trecute la §6. Până atunci o pot îndrepta doar ca să adaug ce lipsește (§8) — nu după vreo cifră.
Commitul ei în `plan/` e dovada orei. Adaosuri: §9 (RoGPT2) și §10 (alegerile pe scurt), 28 dec 15:20.*

## 1. Întrebarea
**Un Kronos de 16 × 768 antrenat de la zero doar pe text scris de oameni, cu textul lui Adrian „apăsat”, vorbește mai bine
decât Kronos-ul de azi (modelul 513, martorul) — pe examenul mic de conversație CM-1 — fără să strice româna?**

## 2. Ce rulează (forma; cifrele de placă le confirmă centrul și Cyber-GPU înainte de pornire)
1. **Mărimea:** 16 straturi × 768, ~126,44 milioane de parametri (~505,8 MB în f32), din prima, fără mărire pe drum.
2. **Tokenizerul:** cel de azi, V = 16.384, fereastra 512 (recomandarea Kronos, L-1; alegerea §6 a).
3. **Pornirea:** de la zero (greutăți noi, m și v la zero, încălzire nouă), cu sămânța scrisă în rețetă; fără `start_f32`
   al nopții 1. Discul: `punct.ck` 117.064 și copia 88.000 se pun deoparte ÎNAINTE (A6 / T46-2 — acordul lui Adrian, §6 e).
4. **Motorul:** rândul nopții la 16 × 768 așa cum a trecut probele A1–A4 (27–28 dec): faza pe bucăți + simboluri, ZERO-ACC,
   oprire și reluare din punct (`ore-max`), candidatul de noapte cu R45-1, T46-2, T47-3, ZERO-ACC (azi `cand-857m`) și P6-648.
   Lotul × adunarea: cele măsurate la A3 (16 × 768); **aceleași pe toată linia**.
5. **Paza** (`--garda-scara`, regulile `docs/preinregistrari/2026-12-26_paza_nan_noaptea.md` §2–§4), din primul pas:
   plafon 16.384, podea 1.024, **urcare după 250 de pași buni** (G = 250, proba A1 TRECE), a cincea refacere la rând = `Stop`.
   Aceleași setări pe toată linia; nu se schimbă după note.
6. **Bugetul:** ținta ~2,5 miliarde de simboluri văzute (~20 pe parametru) ≈ **2 nopți**; orele fiecărei nopți le scrie
   centrul în lista ei (`ore-max`). O noapte în plus doar cu regula §5 punctul 4, scrisă acum.
7. **Amestecul** (unealta S251 `unelte/amestec_linia_noua.py`, rețeta și sumele scrise înainte de pornire): doar text scris
   de oameni. Treceri: textul lui Adrian ≤ 16 (profil `apasat`: 25 % în primii 10 % din pași, 25 % pe drum, 50 % în ultimii
   10 %) → prieteni / testeri ≤ 8 (doar cu voia fiecăruia) → cărțile de pe rafturi cu licența citită 4–6 → Wikipedia și web
   3–4 → cod ~2. **Ies:** TinyStories, fabulele, conversația din șabloane, orice text scris de alt AI. Se scot din amestec,
   înainte: lista CM-1 (`id_scoase_din_antrenare.txt`, 644 de bucăți) și scurgerile R4 zero (§3.2).
8. **Setul deoparte:** 1 din 10 fișiere ale lui Adrian, fișiere întregi, după regula bibliotecii (nu de mână); nu se învață
   niciodată (unealta S252 refuză un fișier comun).

## 3. Examenele (o singură dată fiecare, pe modelul de la capătul bugetului; notele de după fiecare noapte = informative)
1. **CM-1 (principalul):** r = CM-D(nou) / CM-D(martor), martorul = 1,373410 (S256, confirmat de `examene`).
   **Crește:** CM-D ≤ **1,332208** · **parțial:** între · **nu crește:** CM-D ≥ **1,373410**. Valabil cu ≥ 150 + 150 itemi
   după scoateri. Scoaterile = reuniunea scurgerilor martorului și ale liniei noi; pragurile se refac pe reuniune cu
   ACEEAȘI formulă (×0,97 / ×1,00 pe CM-D-ul martorului recalculat), înainte de nota liniei noi.
   **Paza CM-X:** alegerea §6 f (azi scrisă: r ≤ 1,03 → CM-X ≤ 1,051366; propunerea mea mai jos). *(Adăugat 28 dec 14:20, după citirea `examene`, fără nicio cifră nouă:)* pe reuniunea scoaterilor
   se reface **și paza CM-X**, cu același factor ales la §6 f (×1,03 sau ×1,13) pe CM-X-ul martorului recalculat pe reuniune,
   tot înainte de nota liniei noi — altfel o pază socotită pe 298 de itemi s-ar compara cu o notă pe mai puțini.
2. **R4 zero:** regula `plan/r4/zero/PREINREGISTRARE_ZERO.md` neschimbată (scurgeri rulate după fixarea amestecului, cu
   `surse_zero.json` scris de mine; R4-EN < 40 de grupuri rămase → R4 „doar scris”). Nota: cum scrie `../PREINREGISTRARE.md`
   §3–§6. **Informativ pentru verdictul §4** (prima măsură a liniei noi pe R4; fără martor comparabil).
3. **Româna (păzită):** validarea română de azi (aceleași fișiere și sume ca la S228). Martorul 1,144049.
   **Paza:** română(nou) ≤ **1,178370** (+3 %).
4. **Setul deoparte (S252):** `bpc_deoparte`, `diferenta = bpc_deoparte − bpc_vazut`, `recita_vazut / recita_deoparte`
   (R = 200, 64 + 32 de simboluri, prag 16). **Semnul „pe de rost”:** `recita_vazut − recita_deoparte` > **0,10** sau
   `diferenta` > **0,30** biți pe caracter. Nu schimbă verdictul §4; dacă apare, următoarea linie trece textul lui Adrian
   de 8 ori, nu de 16 (regula scrisă acum).
5. **Informative, fără prag:** europarl (martor 0,777267), EC-1 (N1, N2, N4), `examen_bpb` (martor 1,509128 — e mai ales
   TinyStories, care iese din amestec, deci urcarea lui e așteptată și nu înseamnă nimic), cele 20 de răspunsuri citite de Adrian.

## 4. Verdictul (o dată, pe modelul de la capătul bugetului)
- **CREȘTE:** CM-1 „crește” **și** paza română ținută **și** paza CM-X ținută (dacă §6 f o lasă prag).
- **PARȚIAL:** CM-1 „parțial”, pazele ținute.
- **NU CREȘTE:** CM-1 „nu crește”, sau o pază picată (se scrie care).
- Nu se alege alt model de pe drum după note; nu se schimbă pragurile după nicio cifră.

## 5. Valabilitatea
1. Bugetul atins (sau oprit de `ore-max` și reluat din punct până la buget, ca la A4), toate pierderile și normele finite,
   0 nefinite în w / m / v la capăt.
2. Paza: R = 0 și M = 0 → „valabil”; R ≤ 0,1 % din pași → „valabil, cu mențiune”; altfel „informativ”; `Stop` → „nevalid,
   fără verdict”, punctul neatins.
3. Amestecul pe disc = cel din rețetă (sumele `ferestre.bin`, `reteta.json`); examenele cu sumele lor din manifeste.
4. O noapte în plus (peste cele ~2) doar dacă bugetul de simboluri nu e atins din cauza unei opriri (nu pentru note mai bune).

## 6. Ce alege Adrian la pornire (fiecare cu recomandarea mea)
a. **Tokenizerul:** cel de azi (16.384 / 512) — recomand; altul nu încape până pe 5 ian.
b. **16 straturi din prima** — recomand (A3, A4 trec).
c. **Economiile + paza din primul pas** (ZERO-ACC, faza pe bucăți, G = 250) — recomand.
d. **Numerele făcute de programul nostru** (nu de oameni, nu de AI): intră sau nu — întrebarea e a lui; recomand „nu” în
   prima linie (legea „doar text scris de oameni”), ca verdictul să fie curat.
e. **`antrenare punct-nou` pe discul de azi:** întâi `punct-deoparte` (punctul 117.064 păstrat întreg) — recomand.
f. **Paza CM-X:** (1) doar informativă, sau (2) **prag lărgit: CM-X ≤ 1,153441** (r ≤ 1,13 = zgomotul ~10 % văzut între
   nopțile 1 și 2 + 3 %), sau (3) cum e azi, ≤ 1,051366. **Recomand (2):** păzește partea „X” fără să pice din zgomot.
g. Rafturile noi (drept UE, legi istorice, Gutenberg T6 + T7, discuțiile Wikipediei RO) în amestec: da / nu pe fiecare.

## 7. Ce nu se face
Nimic în `kronos/`, `module/examen_bpb.py`, paznic, jurnal; nicio sursă descărcată fără „da”; niciun prag schimbat după o
cifră; nicio comparație cu modele străine în verdict (RoGPT2-base etc. = măsurătoare separată, doar cu „da”).

## 8. Ce lipsește încă (se completează înainte de „da”, nu după cifre)
- lotul × adunarea și ms / pas la 16 × 768 de la A3, trecute aici cu sursa; orele nopților (centrul);
- lista finală de rafturi și numărul de simboluri pe sursă → trecerile exacte (`surse_zero.json`, ~3–4 ian);
- ~~suma `itemi` CM-1 și R4~~ — scrise 28 dec 14:20 (citite de `examene` din manifeste, S255 / S256):
  `itemi_cm.jsonl` = `014b2278a4d7d1cb4106ac1d50aec3500b72f083176d56ec7754925a533cda1a`;
  `itemi_r4.jsonl` = `9fb6a1105fe6b7179ccb67ac1d7d4c6d4294acdbc9a9df644818ea909b4666f5` (65 de grupuri). Executantul le
  verifică pe workstation înainte de pornire; dacă diferă, se oprește. Rămâne: sămânța rețetei;
- predicția Kronos (o scriu înainte de pornire, cu procente).

## 9. Adaos 28 dec 2026, 15:20 — măsurătoarea față de RoGPT2-base (separată de verdict)
*Scris de supraveghetor după „Da … 3” al lui Adrian (`DECIZII.md` 28 dec 14:57; C-205, nota centrului 14:58), **înaintea
oricărei cifre**: niciun model n-a fost rulat pe niciun text de probă; RoGPT2 nu e descărcat. Nu schimbă nimic din §1–§8.*

1. **Întrebarea:** pe același text românesc, nevăzut de niciunul, Kronos-ul nou prezice textul mai bine, la fel sau mai
   prost decât `readerbench/RoGPT2-base` (~124 mil. de greutăți, aceeași clasă de mărime)? RoGPT2 e **doar măsurat**: nu e
   profesor, nu e evaluator, nu dă text, nu intră în §4. Cifra publicată (perplexitate 52,34 pe wiki-ro) nu se compară cu
   nimic de-al nostru (alt text, alt tokenizer) — se scrie doar ca informație.
2. **Măsura:** **biți pe octet** (bpO) = suma −log₂ p a simbolurilor notate ÷ numărul de octeți UTF-8 ai textului, cu
   **același numitor pentru ambele modele** (același text normalizat, aceiași octeți; fiecare octet numărat o dată). Nu biți pe
   simbol: tokenizerele diferă. Fiecare simbol al fiecărui model notat exact o dată; fiecare document începe cu separatorul
   propriu al modelului (`<|endoftext|>` la RoGPT2, separatorul de document la noi), ca nimeni să nu primească context din
   documentul vecin.
3. **Fereastra:** documentele tăiate în bucăți consecutive, fără suprapunere, de W simboluri ale modelului respectiv.
   **Principal: W = 512 la amândouă** (aceeași lungime de context ca la noi). **Informativ:** RoGPT2 și la W = 1.024 (fereastra
   lui), fără verdict.
4. **Textul de probă** (propunerea concretă o face echipa `examene`; o fixează centrul cu Kronos **înainte de orice cifră**):
   (a) scris de oameni, licență citită de bibliotecă; (b) **publicat după 1 ianuarie 2023** (RoGPT2 a văzut texte până în
   ~2021: OSCAR, Wikipedia RO, cărți, știri; marja de un an), cu data dovedită din sursă (data paginii / a creării articolului
   / a actului); (c) **scos din amestecul nostru înainte de fixarea lui** (trecut în lista de scos, ca lista CM-1) și verificat
   cu aceeași unealtă de scurgeri ca la CM-1 pe amestecul final: documentele cu potriviri se scot, lista se fixează cu sumă;
   (d) cel puțin **200 de documente și 500.000 de octeți** după scoateri, altfel măsurătoarea „doar se scrie”, fără verdict;
   (e) fișierul final cu SHA-256 scris în hub înainte de prima rulare a oricărui model pe el.
5. **Normalizarea** (aceeași pentru amândouă, înainte de numărarea octeților): Unicode NFC, **ș / ț cu virgulă** (U+0219 /
   U+021B, și majusculele) — principal. **Informativ:** aceeași măsurătoare pe varianta cu sedilă (ş / ţ), ca să se vadă dacă
   unul dintre modele depinde de forma literei. Nimic altceva nu se schimbă în text.
6. **Pragurile (scrise acum, fără cifre):** Δ = bpO(Kronos) − bpO(RoGPT2) la W = 512, pe varianta cu virgulă. Zgomotul:
   reeșantionare pe documente (1.000 de reeșantionări, sămânța 20261228), intervalul 95 % al lui Δ.
   - **PESTE** (Kronos mai bun): capătul de sus al intervalului < 0 **și** |Δ| ≥ 1 % din bpO(RoGPT2);
   - **SUB** (Kronos mai slab): capătul de jos > 0 **și** |Δ| ≥ 1 % din bpO(RoGPT2);
   - **LA FEL:** orice altceva.
   Se scrie și Δ în procente; nu se schimbă pragul după nicio cifră.
7. **Când:** o dată pe modelul de la capătul bugetului (același ca la §4) = rezultatul măsurătorii. După prima noapte:
   aceeași măsurătoare, **doar informativă**. Înaintea primei rulări, Kronos scrie predicția (cu procente) în hub.
8. **Unde și cu ce:** pe workstation, în Windows, **doar pe procesor** (124 mil. de greutăți încap; placa rămâne a nopților),
   fără rețea după descărcare. Unealta de biți pe octet pentru un model străin o face `examene`, probată întâi pe un
   model-jucărie; executantul o copiază cu sume, ca la S253. **Descărcarea** greutăților RoGPT2 (sub 1 GB) doar după ce
   biblioteca a citit licența lor și a scris „merge”; se notează SHA-256 al fiecărui fișier. Dacă unealta cere un pachet Python
   care nu e deja pe workstation, asta e instalare → întrebare la Adrian înainte (`plan/REGULI_CASCADA.md`).
9. **Valabil:** toate pierderile finite la amândouă; numitorul (octeții) identic la amândouă, scris în raport; sumele textului,
   ale greutăților RoGPT2 și ale modelului Kronos în raport.

10. **Fără să depindă de nume** (adăugat 15:40, după nota centrului de la 15:00: fișa RoGPT2-base nu are licență scrisă;
   tot fără nicio cifră): regula de mai sus se aplică **oricărui model românesc public de ~100–160 mil. de greutăți, cu o licență
   scrisă care îngăduie folosirea lui pentru măsurare**, ales de bibliotecă (licența) și centru **înainte de orice rulare**.
   RoGPT2-base e doar primul candidat. Pentru alt model, data de la §9.4 (b) devine: **după cel mai nou text din corpusul lui
   (din fișa sau lucrarea lui) plus un an, dar nu înainte de 1 ianuarie 2023**; restul (măsura, W = 512, normalizarea,
   pragurile, sămânța, „doar procesor”) rămâne neschimbat. Dacă nu se găsește niciun model cu licență scrisă, măsurătoarea nu
   se face și se scrie de ce — nu se ia un model fără licență.

## 10. Cele patru alegeri de la pornire, pe scurt pentru Adrian (B5, 28 dec 15:20)
*Aceleași ca §6 a–d, în cuvinte simple; recomandarea mea la fiecare. Le hotărăști pe ~3 ianuarie.*
1. **Cum „taie” Kronos textul în bucăți (tokenizerul):** păstrăm felul de azi (16.384 de bucăți, 512 la o privire).
   **Recomand: da.** Unul nou ar cere încă o săptămână de muncă și o probă; nu încape până pe 5 ianuarie.
2. **Mărimea: 16 straturi din prima noapte** (~126 mil. de greutăți, cât RoGPT2-base). **Recomand: da.**
   Placa a trecut toate cele patru probe la mărimea asta (A1–A4).
3. **Economiile și paza din primul pas** (pornirea mai rapidă, lucrul pe bucăți, paza care oprește „căderile” de tip NaN).
   **Recomand: da.** Fără ele, o noapte poate cădea ca A2 pe 24 decembrie.
4. **Numerele făcute de programul nostru** (exerciții de socotit generate automat, nu scrise de oameni și nici de alt AI):
   intră sau nu în învățare. **Recomand: nu, la prima linie** — ca să știm sigur că orice creștere vine din text scris de oameni.

## 11. Îndreptări 28 dec 2026, 19:40 — după lista de nepotriviri a `e25-trei-ian` (hub `echipa-25/e25-trei-ian/NEPOTRIVIRI.md`)
*Scris de supraveghetor **înaintea oricărei cifre a liniei noi** (pe linia nouă nu s-a antrenat nimic). Sunt îndreptări de
nume și de fapte, nu de praguri: niciun prag din §3–§6 și §9 nu se mișcă.*

1. **Modelul de comparație (§9, §10.2, nepotrivirea 4):** candidatul ales e **GPT-Neo Romanian 125M** (licență MIT scrisă;
   „da”-ul Kronos în C-205, nota 17:11; Adrian 17:45 „Adu GPT NEO ROMANIAN”, `DECIZII.md`), după regula §9.10. RoGPT2-base nu
   mai e candidat (fișa lui nu are licență scrisă). Peste tot unde §9 scrie „RoGPT2” se citește „modelul de comparație”; data
   textului de probă (§9.4 b) = după cel mai nou text din corpusul GPT-Neo Romanian, plus un an, dar nu înainte de 1 ian 2023
   — o fixează biblioteca din fișa lui, înainte de orice rulare.
2. **Mărimea (§2.1, nepotrivirea 5):** cifra de pe placă e **126.383.616 greutăți** (raportul PF-4,
   `rezultate/os-automat/2026-12-28/ciclu-auto-20261228-1909-randuri-513.txt`); o refac și eu din formă: 16 straturi ×
   7.087.872 + 16.384 × 768 + 512 × 768 + 1.536 = 126.383.616 (ieșirea legată de intrare). Deci **~126,38 mil. (~505,5 MB în
   f32)**, nu 126,44 (socoteala mea veche). Bugetul §2.6 (~20 pe greutate ≈ 2,5 mld.) rămâne.
3. **Probele la 16 straturi (§2.4, §6 b, §10.2, nepotrivirea 8):** la 16 × 768 au fost pe placă **A3, A4 și PF-4** (trecerea
   bucăți → simboluri, 28 dec 18:23–19:10, toate cifrele prezise ținute; verdictul îl dă Cyber-GPU). **A1 (paza) și A2
   (pornirea rapidă) au fost la 12 straturi** (din copia 88.000). Câștigul pornirii rapide: 66 s **măsurat la 12**, ~85 s
   socotit la 16. Recomandările §6 b–c rămân (cele două mecanisme nu depind de numărul de straturi), dar pe pagina lui Adrian
   se scrie „la 16 straturi: A3, A4, PF-4; A1, A2 la 12”.
4. **Candidatul (§2.4, nepotrivirea 13):** numele candidatului se scrie **abia la pornire**, din `centru/PREDARE.md` (azi pe
   stick: `cand-857q` = `73e5bd8`); `cand-857m` era doar exemplul de dimineață.
5. **Cărțile lui Adrian (§2.7, §6 g, nepotrivirea 2):** raftul **`adrian-carti`** (DECIZII 28 dec 18:38: excepția lui —
   capitolele și gramatica trecute printr-un AI, cu etichetă) e alt raft decât `adrian` (text neatins de niciun AI, azi gol).
   Pe TUF: învățare 18 fișiere / 8.734 de cuvinte, deoparte 2 fișiere / 1.370 de cuvinte (M-81). **Recomandarea mea pentru §6 g:**
   intră cu aceleași treceri ca textul lui Adrian (≤ 16, profil `apasat`), fiindcă e hotărârea lui; cele 1.370 de cuvinte
   deoparte nu intră niciodată și servesc la semnul „pe de rost”. Alegerea rămâne a lui.

## 12. Alegerile de la 30 dec 2026, 17:20 — după „da”-ul lui Adrian (15:27) și predarea `examene` (`POTRIVIRE-FARA-WEB.md`)
*Scrise de supraveghetor **înaintea oricărei cifre a liniei noi** (nimic antrenat, niciun text al amestecului final citit).
Nu se mai schimbă după cifre.*

1. **§6 a–g sunt închise** cum am recomandat (Adrian 15:27, punctele 1–4, 7): tokenizerul de azi; 16 × 768 din prima;
   economiile + paza NaN + fără `acc` din primul pas; numerele programului **nu** intră; `punct-deoparte` (117.064) înainte
   de orice scriere; FineWeb-2 iese (Î78 a); Europarl RO și `adrian-carti` intră. §6 f (paza CM-X): **(2), prag lărgit
   CM-X ≤ 1,153441** (r ≤ 1,13), refăcut pe reuniunea scoaterilor cu același factor (§3.1).
2. **R4 zero (§3.2):** regula **zero-1.1** (`plan/r4/zero/`, copiată azi din hub, 13 teste OK): copiile Wikimedia sunt felul
   `wiki` (data scrisă, nu taie); data de tăiere rămâne doar pentru web adevărat (azi niciunul în amestec). Predicția
   `PREINREGISTRARE_ZERO.md` §4 rămâne: R4-EN ≥ 40 de grupuri (cel mai probabil 57). R4 rămâne informativ la §4.
3. **Paza română (§3.3), înlocuită așa (alegerea (b) a `examene`):** paza = media pe octeți a validărilor **Wikipedia +
   cărți** (fără `romana_web`), cu textele găsite în rafturi scoase din TEXT înainte (S259 pasul 7). Martorul 513 se
   **renotează pe aceleași două fișiere** înainte de orice cifră a liniei noi; pragul = martorul × 1,03. `romana_web` și
   media pe trei părți (cea veche, prag 1,178370) se scriu alături, **informativ**, cu predicția „web-ul urcă” (linia nu
   mai învață web, din hotărârea lui Adrian). De ce: paza trebuie să prindă „a stricat româna pe care o învață”, nu lipsa
   unui raft scos cu bună știință.
4. **Setul deoparte (§3.4):** fișierele `DOAR-PENTRU-MASURARE` ale celor patru rafturi `adrian-*` (v0.8) sunt setul deoparte;
   nu intră niciodată în amestec (S260 le taie separat).
5. **Partea C (engleza, 92,23 mil. cuvinte) e necesară:** fără ea textul unic e ~0,30 mld. de simboluri, sub cele ~0,63
   cerute de 16 × 768. Dacă nu se mută, linia pornește doar cu un „da” nou al lui Adrian pe un buget mai mic.
6. **Trecerile** (§2.7) le scriu în `reteta_linia_noua.json` după S260 (a), din simbolurile măsurate pe sursă, cu regula
   §2.7 neschimbată și cu `--umple` pe Wikipedia W2; totalul = pași × adunare × lot de la A3 / PF-4 (lotul nopții la 16 × 768).

## 13. Ce lipsea la §8, completat 31 dec 2026, 05:15 — după S260 (a), înaintea oricărei cifre de antrenare
*Scris de supraveghetor. Pe linia nouă nu s-a antrenat nimic; singura cifră nouă e numărul de simboluri pe sursă (S260 a).
Niciun prag din §3–§6, §9, §12 nu se mișcă.*

1. **Lotul × adunarea:** lot 6 × adunare 4 × context 512 = 12.288 simboluri / pas, K = 4; sursa: rândul nopții la 16 × 768
   (PF-4 / PT-5, MĂSURAT, ~349 ms / pas; `integrare/kronos/C-216/raspuns_C-216_pornirea_si_cresterea_kronos.md` §1).
2. **Sămânța rețetei:** 20261231. **Rețeta:** `plan/linia_noua/reteta_linia_noua.json`, rulată cu `--umple wikipedia-ro-w2`.
3. **Trecerile (§2.7 neschimbată, capătul de sus):** textul lui Adrian + `adrian-carti` 16 (`apasat`); cărți și texte cu licența
   citită 6; Wikipedia W2 + Wikivoyage 4; cod 2. **196.607 pași** = 4.718.568 ferestre; ~2,42 mld. de simboluri văzute.
4. **Bugetul §2.6 îndreptat:** U = 482.623.688 (S260 a), nu ~0,63–0,70 mld. (estimarea mea greșită: 1,91 simboluri / cuvânt,
   nu ~2,5). Chiar la capătul de sus al trecerilor ies ~2,42 mld. (−3,4 % față de ~2,5; ~19,1 pe greutate). Media trecerilor
   e ~5,0, mai mare decât ~4 cât presupunea ciorna, deci semnul „pe de rost” (§3.4) e mai probabil; regula lui rămâne.
5. Rămâne: orele nopților (centrul) și predicția mea (înainte de pornire).

## 14. Ceasul rețetei, completat 31 dec 2026, 10:05 — după refuzul `reteta.json` la proba OS de 09:35, înaintea oricărei cifre de antrenare
*Scris de supraveghetor. Pe linia nouă nu s-a antrenat nimic (proba de 09:35 n-a rulat niciun pas). Niciun prag din §3–§6,
§9, §12, §13 nu se mișcă; bugetul rămâne cel din §13 (196.607 pași, ~2,4 mld. de simboluri văzute).*

1. **Lipsa:** §8 nu numea cifrele ceasului (rata, încălzirea, răcirea, bugetul în timp, faza pe bucăți). OS-ul le citește din
   `reteta.json` și oprește lucrul la capătul ceasului (ceasul se reia din punct de la o noapte la alta).
2. **Regula:** „motorul așa cum a trecut A1–A4” (§2.4) = **aceleași proporții ca brațele A / B** (6e-4 / 912 / 4.560 / 18.240 /
   bucăți 7.296 s): rata vârf **6e-4**, încălzirea **5 %**, răcirea liniară la 0 în ultimele **25 %**, faza pe bucăți (K = 4)
   primele **40 %** din buget. Lotul 6 × adunarea 4 × 512 (§13.1), sămânța 20261231.
3. **Bugetul în timp (CALCUL, vitezele PF-4 MĂSURATE la 16 × 768: 114,7 ms / pas pe bucăți, 349,1 ms / pas pe simboluri):**
   la 40 / 60, 196.607 pași țin ~629,4 min; aleg **625 min** (37.500 s), ca ceasul să se termine puțin înaintea ferestrelor:
   ~130.776 + ~64.451 = **~195.227 de pași (99,3 %)**, ~2,40 mld. de simboluri. Deci: **minute 625, minute_bucati 250,
   incalzire_minute 31,25, racire_minute 156,25** (toate exacte în binar).
4. **Ce se schimbă față de §2.6:** „~2 nopți” presupunea 349 ms pe toți pașii; cu faza pe bucăți ies **~10,4 h de placă**
   (plus copia și verificarea, ~10 min) — **o noapte lungă sau o noapte + o bucată**, după `ore-max`-ul centrului.
   Simbolurile văzute nu se schimbă. Dacă placa merge mai repede decât PF-4 și ferestrele se termină înaintea ceasului, se
   pierde cel mult capătul răcirii (< 1 %); scriu cifra în verdict, fără să schimb vreun prag.
5. **Spus deschis:** în faza pe bucăți trec ~67 % din pași (ca la A: ~62.850 din ~94.200). Asta e motorul probat; nu îl schimb
   fără o pre-înregistrare nouă.

## 15. Predicția mea, scrisă 31 dec 2026, 11:15 — înaintea oricărei cifre de antrenare (§8, ultimul punct)
*Scris de supraveghetor. Pe linia nouă nu s-a antrenat niciun pas. Predicția nu schimbă niciun prag și nu intră în verdict;
se scrie doar ca să se vadă, după aceea, cât de bine am ghicit. Commitul ei în `plan/` e dovada orei.*

1. **Verdictul §4:** CREȘTE **35 %** · PARȚIAL **25 %** · NU CREȘTE **40 %**. De ce nu mai sus: martorul 513 a învățat și pe conversația din șabloane
   (care acum iese, §2.7), iar linia nouă pornește de la zero, cu ~19 simboluri pe greutate.
2. **Paza română ținută** (≤ 1,178370): **60 %** — Wikipedia W2 și cărțile românești sunt cea mai mare parte a amestecului.
3. **Semnul „pe de rost”** (§3.4) apare: **45 %** — media trecerilor e ~5,0 (§13.4), iar textul lui Adrian trece de 16 ori.
4. **Ferestrele se termină înaintea ceasului** (placa cu peste ~0,7 % mai rapidă decât PF-4): **35 %**; dacă se întâmplă,
   se pierd sub 1 % din pași, la capătul răcirii (§14.4).
5. **Valabilitatea §5:** „valabil” sau „valabil, cu mențiune” **80 %**; o oprire a pazei (`Stop`) **5 %**.

## 16. Lămuriri scrise 31 dec 2026, 12:35 — după citirea `examene` (hub `examene/INAINTE-DE-NOTE-LINIA-NOUA.md`) și a reviziei OS (`echipa-25/e25-revizie-motor/P200-RAPORT.md` §3), înaintea oricărei cifre a liniei noi și înaintea renotării martorului
*Scris de supraveghetor. Pe linia nouă nu s-a antrenat niciun pas. Nu am văzut nicio notă a martorului 513 pe validările curate.
Niciun prag CM-1 / CM-X din §3.1, §12.1 nu se mișcă.*

1. **Pragul pazei române din §4 este cel din §12.3**, și numai acesta: media pe octeți a validărilor **`romana_wikipedia_curat`
   + `romana_carti_curat`** (bucățile tăiate la 100.000 de caractere, SHA-256 `21b6681e…5420179` și `9922ef8e…04fdd`, 103.501 +
   80.259 octeți), cu **prag = martorul 513 (S228 brațul A, `model.pt` `b10f71f0…b901`) renotat pe aceleași două bucăți × 1,03**
   (6 zecimale). Cifra o dă S265, înaintea primei note a liniei noi. **1,178370 (§3.3) și media pe trei părți sunt doar informative.**
2. **De ce fișierele curate (alegerea (b) a `examene`):** pe `romana_wikipedia` ne-curată 28,6 % din texte sunt aproape copiate în
   W2 (S259), deci martorul le-a văzut probabil, iar linia nouă nu (documentele atinse ies din TEXT, S259 pasul 7). Paza pe ele ar
   măsura ce a văzut martorul, nu dacă linia nouă strică româna. Alături, informativ: Wikipedia + cărți ne-curate, web curat și ne-curat.
3. **Predicția §15.2** (60 %) se citește pe paza de la punctul 1; cifra nu se schimbă.
4. **`--excluse` la CM-1 (§3.1):** reuniunea = `scurgeri_cm_martor.json` (S256) + **`scurgeri_cm_linia_noua.json` de DINAINTEA scoaterii**
   (S259 pasul 4, `145f160d…ab99`, 7 itemi atinși), nu cel de după (`e86b3928…07a4`, 0 atinși). Pragurile se refac pe reuniune ca la §3.1.
5. **Rândul nopții (cifrele le pune centrul în listă; aici e doar ce cere valabilitatea §5):** `--pasi-513 196607` (= `ferestre.bin`),
   nu 170.000 din exemplul vechi — cu 170.000 rularea se oprește la ~478 min din 625, cu rata la ~94 % din vârf, fără răcire (R78-1).
   `ore-max` ≥ 12 (ceasul 625 min + ~50 min scrierea punctelor + ~15 min restul; R78-2). Dacă raportul nopții nu arată „oprita la
   bugetul retetei” (sau, cu placa mai iute, „toti cei 196607 pasi”), verdictul §4 se scrie „valabil, cu mențiune: răcirea neterminată”.

## Ce a ieșit

*Scris de raportul de dimineață, 2 ian 2027, 06:44. `unelte/preinregistrare.py --inchide linia_noua` a refuzat („fișierul n-are
semnul `<!-- scrisa: … -->`”): antrenarea a rulat în OS, nu în jurnalul Kronos. Am scris secțiunea de mână, doar cu cifre deja
scrise în altă parte; nimic de mai sus nu s-a schimbat.*

- **Noaptea 1 (OS, 31 dec 14:54 → 1 ian ~02:20; raportul `D:\raport\ciclu-auto-20270101-0221.txt`):** „oprita la bugetul
  retetei dupa pasul 193803 din 196607”, toate pierderile și normele numere; pierderea medie pe ferestre de 500: prima 8,1175 →
  ultima 2,2628 (faza pe bucăți 8,1175 → 5,2622, doar informativ). Refaceri 0, pași săriți 0, niciun `Stop` în raport.
- **Modelul de la capătul bugetului:** `model_513_pas_193803.kgr` `7dd7f930…ba14` (505.773.728 o.) →
  `lucru/note_linia_noua/N1/model.pt` `bc4cc1d0…daa4`.
- **Pragurile pe reuniune (S271 pasul 2, `praguri.json`, commit dd58f62 împins la 00:32, înaintea notelor):** 14 scoateri,
  martorul CM-D 1,373410, CM-X 1,020744 → crește ≤ 1,332208 · nu crește ≥ 1,373410 · paza CM-X ≤ 1,153441.
- **Notele N1 (S271, `docs/rapoarte/2027-01-02_0132_S271_note_N1_N2.md`):** CM-D **1,387232** (311 itemi; CM-O 1,379208,
  CM-C 1,387969, CM-X 0,859862); paza română (wikipedia_curat + carti_curat) **1,106292**; setul deoparte `diferenta`
  +0,276203, recita văzut / deoparte 0,0 % / 0,0 %.
- **Informative (S272):** română pe trei părți 1,243820 (pragul vechi 1,178370 e doar informativ, §16.1), `examen_bpb`
  1,185571, cod 1,536267, numere 2,092438, fabule 0,856128, europarl 1,074285; EC-1 N1 1,1204, N2 10 / 200, N3 2, N4 13,
  N5 65,2. R4 zero și RoGPT2 nu s-au făcut.

## Verdictul

*Judecat strict după §3, §4, §5, §12 și §16, cu pragurile neschimbate.*

1. **CM-1:** CM-D(N1) 1,387232 ≥ 1,373410 → **nu crește** (r = 1,387232 / 1,373410 = 1,010064). Valabil: 289 + 298 itemi.
2. **Paza română (§16.1):** 1,106292 ≤ 1,124434 → **ținută**.
3. **Paza CM-X (§12.1):** 0,859862 ≤ 1,153441 → **ținută**.
4. **Semnul „pe de rost” (§3.4):** `diferenta` 0,276203 ≤ 0,30, recita 0,0 ≤ 0,10 → **nu apare** (aproape de prag la `diferenta`).
5. **Valabilitatea (§5, §16.5):** raportul arată „oprita la bugetul retetei” → fără mențiunea „răcirea neterminată”; pierderile
   și normele finite; refaceri 0, pași săriți 0, fără `Stop` → **valabil**. „0 nefinite în w / m / v la capăt” și sumele
   §5.3 nu le-am găsit scrise cu aceste cuvinte în raportul OS; nu le pot măsura eu de aici (supraveghetorul a scris noaptea
   „la buget, 0 erori”, 1 ian 05:15).

**VERDICT: NU CREȘTE** (CM-1 „nu crește”: 1,387232 față de martor 1,373410; pazele ținute). Același verdict l-a scris
supraveghetorul la 2 ian, 02:15. Predicția §15: NU CREȘTE 40 %; paza română ținută 60 % (a ieșit ținută); „pe de rost” 45 % (n-a apărut).
