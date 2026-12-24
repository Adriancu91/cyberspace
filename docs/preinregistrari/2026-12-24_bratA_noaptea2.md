# Pre-înregistrare: S230 — brațul A, NOAPTEA 2 (12 × 768, datele V1, 304 min în OS), din modelul nopții 1, întâi pe ferestrele nevăzute

<!-- scrisa: 2026-12-24T08:31 -->
*Scrisă la 2026-12-24 08:31, înainte de orice cifră a pachetului nou (`S230_A2_v1_t304` nu există încă; nicio
fereastră n-a fost reordonată sau numărată). Pragurile de mai jos sunt cele scrise de supraveghetor în `plan/coada.md`
(S230 pasul 2, 24 dec 08:25), copiate neschimbat; acolo unde le-am strâns sau unde n-am putut pune un prag, scriu de ce.
După ce pachetul e făcut, textul de mai jos nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit”
(`unelte/preinregistrare.py --inchide bratA_noaptea2`) și „Verdictul”.*

## Întrebarea

**Mai aduce o a doua noapte de 304 min pe aceeași linie (brațul A, 12 × 768, datele V1), pornită din greutățile
nopții 1 și hrănită întâi cu ferestrele pe care noaptea 1 nu le-a văzut — sau stă în zgomot, ori strică româna sau
conversația?**

(Sarcina S230 din `plan/coada.md`, aprobată de supraveghetor în granițe: granița 1 — încă o rulare pe o linie care
există, aceleași date V1, altă ordine a ferestrelor; granița 3 — date deja pe disc; granița 5 — unealtă + teste.
Cererea și alegerea nopții: centrul, în locul lui Adrian, hub `DECIZII.md` 24 dec 07:22, `COMENZI.md` C-205 nota 07:44.
Datele: Varianta 1, Adrian 23 dec 19:54. `conversatie-2` NU intră.)

## Ce rulează

- **(a) Ce e:** brațul A, noaptea 2, pornit din greutățile nopții 1 — `model_513_pas_116964.kgr`, SHA-256
  `98c154eb041814773893ebdd42f81455b412cc83bbea0b3a847d3b2a899208a7` (copia din `lucru/os/S228_bratA/model.kgr`,
  verificată 08:30). **Doar greutățile:** AdamW gol, `t` de la 1, încălzire nouă (15,2 min), ca la noaptea 1. Aceeași
  rețetă ca noaptea 1 (`reteta.json` din S225: 12 × 768, context 512, lot 12 × adunare 2, rata 0,0006, K = 4 cu faza pe
  bucăți 121,6 min, răcire 76 min, buget 304 min), K1 reparat, același candidat OS ca la noaptea 1 dacă centrul nu scrie
  altfel. Antrenarea o pornește centrul în OS, la noapte; executantul face doar pachetul.
- **Pachetul:** `lucru/pachet_os/S230_A2_v1_t304`, din `S225_A_v1_t304` (`ferestre.bin` `8e516596…d3d80b5`,
  verificată 08:30). **Aceleași 4.080.000 de ferestre, la octet** (început + grupă), doar în altă ordine: întâi
  ferestrele 2.812.896 … 4.079.999 (1.267.104, în ordinea lor de acum), apoi ferestrele 0 … 2.812.895 amestecate cu
  `random.Random(2230)`. `index.json` = S225 (`fb5501ec…ef25`), `start_f32.kgr` = modelul nopții 1, copiat neschimbat.
- **De ce limita 2.812.896:** e cea din coadă (= 117.204 × 24, pașii K-C1, după hub `DRUMUL-NOPTII.md` F1). Noaptea 1
  a făcut 116.964 de pași × 24 = 2.807.136 de ferestre, deci a văzut cel mult ferestrele 0 … 2.807.135; limita din coadă
  e mai mare, deci sigură (cele 5.760 de ferestre dintre ele, nevăzute, ajung în partea amestecată). O păstrez pe cea din
  coadă.
- **Fereastra nu depinde de fază** (de verificat în cod înainte de pachet): `FORMAT.md` și `reteta.json` („faze.nota”:
  „începuturile ferestrelor sunt aceleași în ambele faze”) spun că o fereastră e doar un început + o grupă, lungimea o dă
  faza după ceas (516 = context + K în faza pe bucăți, 513 după), iar toate ferestrele încap întregi pe 516 (`verifica`
  S225: 0 peste o graniță). Dacă codul arată altfel: `oprit`, nimic făcut.

## Valabilitatea antrenării (c)

Oprită la buget, toate numerele finite, pașii în ±5 % din 116.964: **111.116 – 122.812**. Altfel: nevalidă, fără verdict.

## Verdictele

**(b) Regula A / B din S222 nu se schimbă.** Comparația mărit / nemărit se face cu notele **nopții 1** a brațului A (în
`docs/preinregistrari/2026-12-23_marire_16x768.md`, „Ce a ieșit — brațul A”). Noaptea 2 nu e brațul B și nu intră în
acea regulă.

**(d) Româna** (nota OS pe grupul celor 3 texte, confirmată apoi în Windows cu |W − OS| ≤ 0,001), față de noaptea 1
**1,144049** (Windows, S228), marja K1 de noapte 0,0062:

| română noaptea 2 | verdict |
|---|---|
| **≤ 1,1378** | **„a doua noapte aduce”** |
| 1,1378 < x ≤ 1,1502 | „în zgomot” |
| **> 1,1502** | **„a doua noapte strică”** |

Dacă |W − OS| > 0,001: „nota din OS neconfirmată”, fără verdict la română.

**(e) Martorii** (marjele K1 de noapte din `docs/preinregistrari/2026-12-10_k1_trepte_lungi.md`, peste notele nopții 1
din S228):
- cod: noaptea 1 0,884883 + 0,019 → **≤ 0,9039** (altfel „martorul cod strică”);
- numere: 0,482243 + 0,021 → **≤ 0,5032** (altfel „martorul numere strică”);
- **europarl: fără prag.** În `2026-12-10_k1_trepte_lungi.md` nu există o marjă pentru europarl (doar română,
  `examen_bpb`, cod, numere, fabule), iar o marjă nouă n-o inventez; îl scriu (noaptea 1: 0,777267), fără verdict.
- `examen_bpb` (noaptea 1: 1,509128) și fabule (0,844167): doar scrise, fără prag (sunt textele scoase la V1).

**(f) Paza conversației** (EC-1 în Windows, după, manifestul neschimbat): **N1 ≤ 0,2508, N2 ≥ 45, N4 ≥ 138** (noaptea 1:
0,2408 / 50 / 153). Dacă una nu trece: **„noaptea 2 strică conversația”**, oricare ar fi româna.

Pragurile nu le-am strâns (sunt deja marjele măsurate; nu am o măsură mai bună a zgomotului pentru o noapte pornită din
greutăți) și nu le-am slăbit.

## (g) Predicția mea (scrisă înainte)

- Română: **~1,132** (între 1,125 și 1,140) → cel mai probabil „a doua noapte aduce”, dar aproape de prag. Motivul:
  noaptea 1 pornită din K-C1 a coborât mult (1,2396 → 1,1440), dar o parte e mutarea pe V1; a doua noapte cu rata din nou
  la 0,0006 urcă întâi pierderea (AdamW gol), apoi o recuperează, iar jumătate din ce vede e text deja văzut.
- N1 **~0,236**, N2 **~50** (48–53), N4 **~150** (140–158) → paza trece.
- Martorii: cod ~0,880, numere ~0,480 (sub praguri); `examen_bpb` și fabule ușor mai sus decât la noaptea 1 (textele
  scoase se uită mai departe).

## Să nu uit

- Pachetul nu se folosește înainte ca toate sumele să fie scrise în coadă și copiile din `pentru-centru` verificate.
- Notele nopții 2 se iau în Windows ca la S228 (copie s228.py cu alt model / dosar / sumă), cu suma modelului scrisă de
  centru în coadă.
- Nu se compară noaptea 2 cu brațul B și nu se închide S222 cu ea.

## Adaos 24 dec 16:20 — oprirea NaN și reluarea (supraveghetor, înainte de cifrele reluării)

*Copiată neschimbat de executant (S236 pasul 0, 24 dec 2026 17:31) din `plan/coada.md`, S236 pasul 0, scrisă de
supraveghetor la 24 dec 16:20 (commitul 6fc2c8e din `plan/` e dovada orei), înainte de orice cifră a reluării.*

1. **Reluarea din punctul 88.000 se socotește aceeași noapte A2** (cu pragurile (c)–(f) neschimbate) doar dacă TOATE: (a) a reluat cu greutățile, m, v, pierderile, normele și ceasul punctului (10.332 s), pe aceleași loturi, fără `antrenare punct-nou` (raportul OS scrie că reia din pasul 88.000 și nu de la pasul 1); (b) s-a oprit la buget, cu toate numerele finite de la pasul 88.001 până la capăt; (c) pașii totali sunt în **111.116 – 122.812**; (d) rețeta e aceeași (S = 16.384, rata, loturile, K, răcirea), fără niciun pas sărit și fără nicio pază nouă. Motivul: un punct curat reluat cu toată starea e aceeași traiectorie; la NaN nu s-a scris niciun punct, deci nimic din antrenare nu s-a pierdut sau schimbat.
2. **NaN din nou** (la pasul 90.290 sau oriunde) → **A2 nevalidă, fără verdict**. Modelul de la pasul 88.000 nu se notează ca A2; dacă îl notează cineva, se scrie „informativ, nu A2”. Brațul B nu pornește până nu există o pază aprobată (punctul 4).
3. Dacă (b) și (c) sunt îndeplinite, dar (a) sau (d) nu → **„informativă”**: notele se scriu, fără verdictele (d)–(f).
4. **Pentru brațul B (aceeași regulă, cerută de centru):** o reluare din ultimul punct curat, cu toată starea și aceeași rețetă, se socotește aceeași rulare. Dacă pentru B se adaugă o pază care schimbă matematica pasului (pas sărit la un număr nefinit, scara S coborâtă): B e valabil față de A2 dacă paza **n-a lucrat deloc**; „valabil, cu mențiune” dacă a lucrat la cel mult **0,1 % din pași**; peste → B e doar informativ și regula „B față de A2” nu se aplică. Paza însăși e o schimbare de rețetă și trece întâi pe la Kronos (regula A / B din S222).
5. Rândul „toți cei 170000 pași ceruți au rulat” din raportul OS nu dovedește nimic la o oprire NaN (e greșit, `budget_513_line`); pașii se iau din rândul ultimului pas și din punctul final.

## Ce a ieșit

*Adăugat la 2026-12-24 17:32, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

**A2 nevalidă, fără verdict** (regula 16:20, punctul 2): NaN determinist la pasul 90.290, de două ori (15:27 și 16:24), din același punct 88.000 și cu aceleași loturi; modelul de la 88.000 nu se notează ca A2.

*Sursa cifrelor: supraveghetorul, `plan/coada.md` S236 „ADĂUGAT 17:20” (hub C-205 nota 16:26, fișierul OS `ciclu-auto-20261224-1624.txt` r. 1243: pierderea 2,7153902, norma NaN). Executantul nu citește hub-ul.*

## Verdictul

**Fără verdict: A2 nevalidă** (Adaosul 16:20, punctul 2 — NaN din nou la pasul 90.290). Pragurile (c)–(f) nu se judecă; predicția (g) rămâne neverificată. Brațul B nu pornește până nu există o pază aprobată (punctul 4). Lotul pasului 90.290 e descris în `docs/rapoarte/2026-12-24_1735_S236_caderea_A2.md`.
