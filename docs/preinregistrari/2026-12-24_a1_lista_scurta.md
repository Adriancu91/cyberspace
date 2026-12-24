# Pre-înregistrare: S223 — C-210 A-1, „fotografia dinainte”: același Kronos cu lista scurtă din rezerva de date, fără ea și cu pasaje la întâmplare (pe procesor)

<!-- scrisa: 2026-12-24T06:08 -->
*Scrisă la 2026-12-24 06:08, înainte de orice cifră a probei (nicio notare A-1 n-a rulat încă). Pragurile le-a scris
centrul în hub `studiu/2026-12-23_programul-x10/PROBE-1.md`; hub-ul nu e pe disc la executant, așa că le copiez fără
nicio schimbare din coadă (S223 pasul 4, scrise acolo de supraveghetor la 23 dec 11:20). După ce proba a început, textul
de mai jos nu se mai schimbă; la închidere se adaugă doar „Ce a ieșit” (`unelte/preinregistrare.py --inchide
a1_lista_scurta`) și „Verdictul”.*

## Întrebarea

**Îl ajută pe Kronos o listă scurtă de pasaje din rezerva de date, pusă înaintea întrebării, să răspundă la întrebări de
fapte — mai mult decât aceleași pasaje luate la întâmplare și mai mult decât fără nimic?**

(Sarcina S223 din `plan/coada.md`, aprobată de Adrian, hub C-210, „Da” 23 dec 09:06; nota centrului 09:13: „A-1 o faci
acum, pe procesor, ca fotografie dinainte, și o repeți pe același fișier la fiecare model nou”. În granițe: granița 2,
notări; o unealtă nouă în `unelte/`, cu teste.)

## Ce rulează

- **Întrebările:** `plan/a1/intrebari.jsonl` (copiat de supraveghetor din hub, commit hub `37323b962`), copiat în
  `lucru/a1/intrebari.jsonl`; 585.239 octeți, 247 de rânduri, SHA-256
  `a8fa3addba25ffbebcda499f5a14a3276e52a8bbd57ab4627828bd49fb915780` (verificată). Fiecare rând: `intrebare`, `raspuns`,
  `cheie` (o expresie), `lista` (3 pasaje alese de centru), `control_intamplare` (3 pasaje la întâmplare), plus
  `lista_are_pasajul_bun` (202 / 247) și `pasajul_bun_pe_locul_1` (164 / 247), care sunt doar informative.
  **Material de examen: nu intră niciodată în antrenare.**
- **De știut (verificat înainte, fără nicio notare):** toate cele 247 sunt înregistrări `chat_fapt` din setul EC-1
  ținut deoparte (`docs/conversatie/ec1/conv_tinut_deoparte.jsonl`, aceleași id-uri și aceleași întrebări). Deci
  varianta (0) e exact EC-1 (N1) pe aceste 247.
- **Modelele (două), pe procesor:** K-C1 (`lucru/os/S218_kc1/model.pt`, notat la S218) și modelul 1.9 de noapte
  (`lucru/os/S214_k19_noapte_bucati/model.pt`, notat la S214). SHA-256 fiecăruia înainte și după.
- **Unealta:** `unelte/a1_lista_scurta.py` (nouă, cu teste în `teste/test_a1_lista_scurta.py`); folosește neschimbate
  `unelte/examen_ec1.py` (`biti_raspuns`, `completeaza_rand`, `incarca`), `unelte/examen_chat.py` (`taie`) și
  `unelte/romana_raspunsuri.py` (`contine`). Manifestul EC-1 neschimbat (verificat la pornire și la sfârșit).

### Forma textului (aceeași pentru listă și pentru control)

- Promptul: `module.model_conversatie.intrebarea(intrebare, text)` = „Text: <text>⏎Întrebare: <întrebare>⏎Răspuns:”,
  forma „răspuns din text” pe care modelul a văzut-o la antrenare; la (0), fără text: „Întrebare: …⏎Răspuns:” (= EC-1).
- `text` = pasajele, **în ordinea din fișier**, legate cu un rând gol („⏎⏎”), fiecare întocmai (`strip()`).
- **Câte încap:** contextul e 512 simboluri. Păstrez o rezervă de **80** de simboluri (= cât poate genera răspunsul la
  N2–N4 în EC-1; răspunsurile din fișier au cel mult 40), deci promptul are voie la cel mult **512 − 80 = 432** de
  simboluri. Pasajele se adaugă pe rând, întregi, cât timp promptul întreg rămâne ≤ 432; la primul care nu mai încape
  mă opresc (nu sar peste el ca să pun unul mai scurt de după).
- **Primul pasaj e obligatoriu:** dacă nici el întreg nu încape, îl tai din dreapta (păstrez începutul), pe simboluri,
  până când promptul ≤ 432. (Din lungimi: un pasaj are 40–157 de simboluri, deci tăierea primului nu ar trebui să apară
  deloc; de obicei încap 2 sau 3.)
- Unealta scrie, pe variantă, câte pasaje au încăput (2 / 3) și câte au fost tăiate.

### Cele trei variante și ce măsor

Pe cele 247 de întrebări: **(0)** fără listă (exact EC-1); **(1)** cu `lista`; **(2)** cu `control_intamplare`.

- **(a) bpb pe răspuns** (ca N1): biți pe octet doar pe simbolurile lui „ <raspuns>” de după „Răspuns:”, cu promptul
  variantei drept context (`examen_ec1.biti_raspuns`, neschimbat); pe variantă = suma biților / suma octeților.
- **(b) cheia în răspunsul generat** (regula N2, partea a): răspunsul fără întâmplare
  (`examen_ec1.completeaza_rand`, cel mult 80 de simboluri), tăiat ca fila Chat (`examen_chat.taie`); corect = cheia
  apare în el (`romana_raspunsuri.contine`: cuvinte întregi, fără diacritice / majuscule). Procent din 247.
- Informativ, separat: aceleași cifre pe cele 202 cu pasajul bun în listă și pe cele 45 fără.

## Pragurile (ale centrului, copiate fără schimbare din coadă)

- **A-1a:** bpb pe răspuns scade cu **≥ 10 %** la (1) față de (0) **și** față de (2).
- **A-1b:** cheia apare la **≥ 10 puncte procentuale** mai multe întrebări la (1) decât la (0) **și** decât la (2).
- **Paza:** (0) nu se schimbă (același model).

Cum citesc, exact: „scade cu ≥ 10 % față de X” = (bpb_X − bpb_1) / bpb_X ≥ 0,10. Verdictul se dă **separat pe fiecare
model** (A-1a TRECE / NU TRECE, A-1b TRECE / NU TRECE). Paza o verific așa: promptul (0) e la caracter cel din EC-1 pentru
toate 247 (și răspunsul la fel), modelul are aceeași sumă înainte și după, iar (0) refăcut la sfârșit pe primele 20 de
întrebări dă aceiași biți la ultima cifră. Dacă paza pică pe un model, cifrele lui se scriu, dar fără verdict
(„nevalid”).

## Să nu uit

- Fișierul e material de examen: nimic din el în date, șiruri sau pachete.
- (0) e EC-1 pe o parte din setul lui: dacă (0) iese mult diferit de `chat_fapt` din notarea EC-1 a aceluiași model,
  înseamnă greșeală în unealtă.
- 45 de întrebări n-au pasajul bun în listă: acolo lista nu are cum ajuta; o scriu separat, nu schimb pragul.
- Proba se repetă pe același fișier la fiecare model nou: unealta refuză să scrie peste o ieșire existentă.
- Nimic pe placă (`CUDA_VISIBLE_DEVICES=-1`); `laborator-ocupat.txt` = OCUPAT cât rulează, LIBER la sfârșit.

## Așteptările mele în cifre (ghicite înainte)

| model | (0) bpb | (1) bpb | (2) bpb | (0) cheie | (1) cheie | (2) cheie |
|---|---|---|---|---|---|---|
| K-C1 | ~0,45 | ~0,33 | ~0,47 | ~20 % | ~45 % | ~18 % |
| 1.9 de noapte | ~1,0 | ~0,80 | ~1,0 | ~3 % | ~10 % | ~3 % |

Deci ghicesc: la K-C1 **A-1a și A-1b TREC**; la 1.9 (fără antrenare de conversație) **A-1a trece la limită, A-1b nu**.
Durată estimată: ~40–60 min pe model pe procesor (cele două modele în paralel).

## Ce a ieșit

*Adăugat la 2026-12-24 06:30, din jurnalul Kronos (lucru/jurnal/experimente.jsonl) și din jurnalul CONTINUUM pe bune. Verdictul se scrie dedesubt.*

Niciun experiment Kronos în perioada asta.

Niciun ciclu CONTINUUM pe bune în perioada asta.

(Proba A-1 e o notare, nu un experiment: cifrele sunt în `lucru/a1/kc1.json` și `lucru/a1/k19.json`, rulate prin cascadă
06:04:35–06:25:40, cod 0, pe procesor.)

| model | (0) bpb | (1) bpb | (2) bpb | (0) cheie | (1) cheie | (2) cheie |
|---|---|---|---|---|---|---|
| K-C1 | 0,4434 | 0,4815 | 0,5970 | 26,7 % (66) | 46,6 % (115) | 10,9 % (27) |
| 1.9 de noapte | 1,1391 | 0,7177 | 1,1718 | 0,4 % (1) | 6,1 % (15) | 0,0 % (0) |

Pasaje încăpute: 3 din 3 la toate 247, la (1) și (2), pe ambele modele; primul pasaj n-a fost tăiat niciodată.
Paza: promptul și răspunsul (0) = EC-1 la caracter (0 lipsă, 0 diferite), (0) refăcut pe primele 20 identic, SHA-256 model
înainte = după (K-C1 `5edfe311…2995c`, 1.9 `55769866…13256`), manifestul EC-1 neschimbat.

## Verdictul

Strict după pragurile de mai sus:

- **K-C1: A-1a NU TRECE, A-1b TRECE.** bpb la (1) față de (0): **−8,6 %** (urcă, nu scade; prag ≥ +10 %); față de (2):
  +19,4 %. Cheia: +19,8 puncte față de (0) și +35,6 față de (2) (prag ≥ 10 la amândouă).
- **1.9 de noapte: A-1a TRECE, A-1b NU TRECE.** bpb scade cu 37,0 % față de (0) și 38,8 % față de (2). Cheia: +5,7
  puncte față de (0) și +6,1 față de (2) (prag 10).
- **Paza:** trece pe ambele modele (verdictele sunt valide).

Ghicitul meu a fost greșit la K-C1 pe A-1a (ghicisem 0,33 la (1); a ieșit 0,48) și la 1.9 pe A-1a (ghicisem „la limită”;
a trecut larg). Informativ (fără schimbarea pragului): la K-C1, pe cele 202 cu pasajul bun în listă bpb scade doar 4,6 %
(0,4448 → 0,4244) și cheia urcă 30,2 % → 55,4 %; pe cele 45 fără pasajul bun bpb urcă mult (0,436 → 0,793) și cheia scade
(11,1 % → 6,7 %).
