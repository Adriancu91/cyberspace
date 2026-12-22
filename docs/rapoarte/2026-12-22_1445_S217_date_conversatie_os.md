# S217 — datele de conversație curate pentru antrenarea din OS (C-205, pasul 2b)

Scris de executant, 22 decembrie 2026, 14:45. Doar pe procesor; placa neatinsă; nimic descărcat, nimic șters, nimic copiat
pe stick sau pe `CYBERDATE`. Sarcina a pornit la 14:30 (`in_lucru`, commit `0439e0c`).

## Pe scurt

**„Date gata”.** Toate verificările trec. Șirul de conversație `lucru/bucati/conv_ec1_be12` are **8.913.851 de simboluri**
(130.504 conversații), SHA-256 `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023`. Niciuna din cele 1.500
conversații ale examenului EC-1 nu e în el. Testele: 1752 trec.

**De citit:** regula „6 cuvinte comune cu întrebările R1” a scos **26.645** de rânduri. Nu sunt fapte din examenul R1, ci
formulări de instrucțiuni comune cu el („scrie doar anul în care a…”, „spune într-o propoziție ce este…”). Așa au ieșit
de tot cinci feluri de instrucțiuni. Am aplicat regula exact cum e scrisă. Dacă supraveghetorul vrea să le păstreze, e
nevoie de o regulă nouă (vezi „Ce urmează”).

## Ce a rulat

| pas | ce | cât | rezultat |
|---|---|---|---|
| amprentele celor 21 de fișiere păzite, înainte | `lucru/cascada/S217_proba/pas.py amprente` | câteva secunde | 21/21 la fel ca la S211 |
| 1–2, 4a, 3: curățarea, căutarea pe text, codificarea | `pas.py curata` | 51 s | cod 0 (prima rulare: cod 1, vezi mai jos) |
| 3: bucățile | `unelte/date_bucati.py scrie --sursa lucru/cache/simboluri_conv_ec1_s217.pt --iesire lucru/bucati/conv_ec1_be12 --tokenizer date/ws/bpe_16384.json` | 3 s, RAM 607 MB | o bucată |
| 4: verificarea bucăților | `date_bucati.py verifica --dosar lucru/bucati/conv_ec1_be12` | câteva secunde | `{"bucati": 1, "gresite": [], "ok": true}` |
| amprentele, după | `pas.py amprente` | câteva secunde | 21/21 neschimbate |
| pytest | `CUDA_VISIBLE_DEVICES=-1 … -m pytest -o addopts="" -q` | 526 s | **1752 trec, 1 sărit, 0 picate** |

**Prima rulare a curățării a picat la verificare, cum trebuia:** căutarea pe text a găsit **92** din cele 1.500 (67 de
fapte, 25 de replici sociale) *în interiorul* altor înregistrări: 304 înregistrări unice (338 de dialoguri, 21 de texte,
3 sociale, numărate pe potriviri), adică 1.488 de rânduri cu repetări. Pasul 1 cere „toate copiile celor 1.500”, așa că le-am
scos și pe acestea, ca motiv separat (rândul 3 din tabelul de mai jos). La a doua rulare căutarea dă 0. Nu s-a scris nimic
la prima rulare (scriptul se oprește înainte de codificare).

## 1. Ce s-a scos

Sursa: `lucru/conversatie_chat6/antrenare.jsonl`, 166.475 de înregistrări, SHA `9c7fe679…7308` (același ca în manifestul
EC-1). O înregistrare se numără la primul motiv găsit.

| motiv | rânduri |
|---|---:|
| copie identică a uneia din cele 1.500 | 7.354 |
| același prompt și același răspuns ca una din cele 1.500 (alt `id`) | 484 |
| conține una din cele 1.500 ca bucată de text | 1.488 |
| 6 cuvinte comune cu `examen_chat.json` | 0 |
| 6 cuvinte comune cu `examen_calcule.json` | 0 |
| 6 cuvinte comune cu `examen_formulari.json` | 0 |
| 6 cuvinte comune cu întrebările R1 | **26.645** |
| sursa în `surse_excluse.txt` (`traduceri.jsonl`) | 0 |
| generată de Qwen | 0 |
| **total scoase** | **35.971** |
| **rămase** | **130.504** (32.978 unice) |

Regula celor 6 cuvinte e cea din `unelte/genereaza_conversatie.bucati` (folosită la S127/S131): litere mici, fără diacritice
și semne, 6 cuvinte la rând. La examene am folosit toate textele perechilor, la R1 doar câmpul `intrebare`, iar la fiecare
înregistrare câmpurile `intrebare`, `raspuns` și `text`. 0 la cele trei examene e cum scria deja în verificarea S131.
`traduceri.jsonl`: am căutat exact textele lui de cel puțin 20 de caractere; nicio potrivire, și niciun rând nu pomenește
Qwen.

**Ce a scos regula R1, pe feluri:** `instr_an` 5.943/5.943, `instr_propozitie` 5.997/5.997, `instr_nu_scrie` 6.066/6.066,
`instr_numar` 792/792, `instr_judet_tara` 639/639, `instr_da_nu` 3.918/5.931, `instr_nume` 1.947/2.256, `chat_fapt`
960/61.105, `text` 267/29.070, `chat_dialog` 80/4.935, `nu_scrie` 51/7.494. Cele mai dese bucăți comune: „scrie doar anul în
care a” (5.307), „spune într-o propoziție ce este” (4.446), „răspunde cu da sau nu e” (2.022). **Informativ**, nu e regulă:
9.300 din rândurile rămase au 6 cuvinte comune cu *paragrafele* R1 (aceleași articole Wikipedia). Pentru N5 (R1) nu e prag
la S218, dar de ținut minte când citim nota R1.

Rămase pe feluri: `chat_fapt` 60.145, `text` 28.740, `chat_calcul` 12.112, `nu_scrie` 7.443, `instr_rezuma` 5.991,
`da_nu` 5.046, `chat_social` 4.710, `chat_dialog` 3.470, `instr_da_nu` 2.013, `conversatie` 525, `instr_nume` 309.

## 2. Licențe

În `lucru/conversatie_ec1_os/info.json`: `chat_fapt` (fapte din wikipedia_ro în șabloanele noastre) și `chat_dialog`:
CC BY-SA 4.0. `chat_social`: șabloanele noastre. `chat_calcul`: calcule generate de noi. `text`, `nu_scrie`, `da_nu`,
`conversatie`, `instr_*`: perechile „din text” ale lui #651 (S109), wikipedia_ro + `conversatie_simpla.json`, CC BY-SA 4.0.
Am luat licența din `lucru/romana_raspunsuri/info.json`: „wikipedia_ro (CC BY-SA 4.0)”. **Nicio categorie fără sursă clară**,
deci nu s-a scos nimic din acest motiv.

## 3. Șirul

- Forma: `prompt` + `module.model_conversatie.raspunsul(raspuns)` = `prompt + " " + raspuns.strip() + "\n<|endoftext|>\n"`,
  forma filei Chat, aceeași ca la EC-1. Înregistrările sunt în ordinea din fișier, cu repetările lui. `<|endoftext|>` =
  simbolul 16383, de 130.504 ori. Tokenizer `date/ws/bpe_16384.json` (`2fcb9937…b546`).
- **8.913.851 de simboluri**, int16 little-endian. SHA-256 al șirului: `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023`
  (același în `index.json` → `sha256_tot`, calculat separat de mine și de `date_bucati.py`).
- Cache: `lucru/cache/simboluri_conv_ec1_s217.pt`, 17.829.465 de octeți, `5709b1fc…2acd`.
- Bucăți: `bucata_00000.bin` 17.827.702 octeți (`6ff1b2c7…1023`), `index.json` 762 octeți (`17f850cc…d648`).
- De știut pentru OS: șirul e text simplu, fără semn care spune ce e întrebare și ce e răspuns (în Windows pierderea se
  socotea doar pe răspunsuri). De hotărât împreună cu sesiunea OS, la S218.

## 4. Verificările (verdictul)

| verificare | rezultat |
|---|---|
| niciun rând din cele 1.500 în șir (căutare pe text, înainte de codificare: rând identic / prompt + răspuns identic / ca bucată de text) | 0 / 0 / 0 ✓ |
| `date_bucati.py verifica` | ok ✓ |
| SHA 21/21 | neschimbat, înainte și după ✓ |

**Verdict: „date gata”.**

## 5. Fișierele scrise

- `docs/integrare_kronos/DATE_CONVERSATIE_OS.md`: sursa, ce s-a scos, simbolurile, SHA-urile, octeții, licențele.
- `docs/integrare_kronos/LISTA_CYBERDATE_S217.md`: cele două fișiere pentru stick, cu octeți și SHA-256.
- În `lucru/` (nu în Git): `lucru/conversatie_ec1_os/{curatare.json, info.json}`, `lucru/bucati/conv_ec1_be12/`,
  `lucru/cache/simboluri_conv_ec1_s217.pt`, `lucru/cascada/S217_proba/` (scripturile, jurnalele, amprentele, pytest).
- Ce n-am făcut, cum scrie în sarcină: `ferestre.bin` / `reteta.json`, copierea pe stick. N-am atins `kronos/`, `module/`,
  `config/`, uneltele, examenul, paznicul sau jurnalul. Setul chat6 a rămas neatins.

## Ce urmează / ce aștept

- **De la Adrian: nimic de hotărât.**
- Pentru supraveghetor: (1) S218 (pre-înregistrarea K-C1) poate trece la `aprobat` după răspunsul OS despre amestec;
  (2) dacă vrei înapoi instrucțiunile scoase de regula R1 (~26.600 de rânduri, cinci feluri întregi), ar trebui o regulă nouă,
  de exemplu bucăți de 6 cuvinte comune cu *răspunsurile și subiectele* R1, nu cu formulările. Ar fi o sarcină nouă; eu n-am
  schimbat regula; (3) S199 așteaptă încă fișierul ei.
