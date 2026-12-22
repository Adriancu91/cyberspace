# Datele de conversație pentru antrenarea din OS (S217, C-205 pasul 2b)

Scris de executantul Kronos, 22 decembrie 2026, 14:45. Doar pe procesor; nimic descărcat, nimic șters, placa neatinsă.
Scriptul: `lucru/cascada/S217_proba/pas.py` (în `lucru/`, nu în Git); cifrele complete în
`lucru/conversatie_ec1_os/curatare.json`, licențele în `lucru/conversatie_ec1_os/info.json`.

## Sursa

- `lucru/conversatie_chat6/antrenare.jsonl` (setul S131, al lui #736, cu repetările lui): **166.475** înregistrări,
  SHA-256 `9c7fe679ec7d8885bd2dbba0ab8f0005b4a46d7f482b036332e8dafc54e47308` (același ca în manifestul EC-1). Neatins.

## Ce s-a scos (în ordinea verificării; o înregistrare se numără la primul motiv)

| motiv | rânduri scoase |
|---|---:|
| copie identică (același rând JSON) a uneia din cele 1.500 EC-1 | 7.354 |
| aceeași întrebare (prompt) și același răspuns ca una din cele 1.500, alt `id` | 484 |
| conține una din cele 1.500 ca bucată de text (în dialoguri sau paragrafe: 67 fapte + 25 sociale din cele 1.500 apăreau în 304 înregistrări unice) | 1.488 |
| bucată de 6 cuvinte comună cu `examen_chat.json` | 0 |
| bucată de 6 cuvinte comună cu `examen_calcule.json` | 0 |
| bucată de 6 cuvinte comună cu `examen_formulari.json` | 0 |
| bucată de 6 cuvinte comună cu întrebările R1 (`lucru/romana_raspunsuri/ascuns.jsonl`, 500) | 26.645 |
| sursa în `date/conversatie/surse_excluse.txt` (`traduceri.jsonl`: texte ≥ 20 de caractere căutate exact) | 0 |
| generată de Qwen (rândul pomenește „qwen”) | 0 |
| **total** | **35.971** |

Regula bucăților: `unelte/genereaza_conversatie.bucati(text, 6)` (cea din S127/S131): litere mici, fără diacritice și
semne, 6 cuvinte la rând; examenele: toate textele perechilor lor; R1: doar câmpul `intrebare`; la înregistrare:
`intrebare`, `raspuns`, `text`.

**De știut despre R1:** cele 26.645 nu sunt fapte din R1, ci **formulări de instrucțiuni** comune cu R1 (aceleași șabloane,
S109): „scrie doar anul în care a…”, „spune într-o propoziție ce este…”, „răspunde cu da sau nu: e adevărat că…”. Regula
scoate astfel categorii întregi: `instr_an` 5.943/5.943, `instr_propozitie` 5.997/5.997, `instr_nu_scrie` 6.066/6.066,
`instr_numar` 792/792, `instr_judet_tara` 639/639, `instr_da_nu` 3.918/5.931, `instr_nume` 1.947/2.256, plus 960
`chat_fapt`, 267 `text`, 80 `chat_dialog`, 51 `nu_scrie`. Informativ (nu e regulă): 9.300 din rândurile rămase au o bucată
de 6 cuvinte comună cu **paragrafele** R1 (aceleași articole Wikipedia).

## Ce a rămas

**130.504** înregistrări (32.978 unice): `chat_fapt` 60.145, `text` 28.740, `chat_calcul` 12.112, `nu_scrie` 7.443,
`instr_rezuma` 5.991, `da_nu` 5.046, `chat_social` 4.710, `chat_dialog` 3.470, `instr_da_nu` 2.013, `conversatie` 525,
`instr_nume` 309.

## Forma șirului

Fiecare înregistrare, în ordinea din fișier: câmpul `prompt` + `module.model_conversatie.raspunsul(raspuns)` =
`prompt + " " + raspuns.strip() + "\n<|endoftext|>\n"` (forma filei Chat, aceeași ca la EC-1), codificată cu
`date/ws/bpe_16384.json` (`2fcb9937…b546`); `<|endoftext|>` = simbolul **16383**, câte unul după fiecare înregistrare
(130.504). Atenție: șirul e text simplu; nu spune care simboluri sunt întrebare și care răspuns (la Windows, pierderea se
socotea doar pe răspunsuri). Felul în care OS-ul citește două șiruri și amestecul se stabilesc cu sesiunea OS.

## Șirul

| ce | valoare |
|---|---|
| simboluri | **8.913.851** (int16, little-endian) |
| SHA-256 al șirului | `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023` |
| cache | `lucru/cache/simboluri_conv_ec1_s217.pt`, 17.829.465 octeți, `5709b1fc894e2260d0b67f5326e53c2a8f643829ec9285bdafd3c32a21c82acd` |
| bucăți | `lucru/bucati/conv_ec1_be12/` (o bucată), scrise cu `unelte/date_bucati.py scrie`; `verifica` → ok |
| `bucata_00000.bin` | 17.827.702 octeți, `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023` |
| `index.json` | 762 octeți, `17f850cc84788aaaaa325be7fa333d7338887b4a93145a2c0c015863718cd648` |

## Verificări

- Căutarea pe text, înainte de codificare, în tot șirul: rând JSON identic cu cele 1.500 **0**, prompt + răspuns identic
  **0**, „prompt + răspuns” ca bucată de text **0** (la prima rulare erau 92, de aici motivul al treilea de mai sus).
- `date_bucati.py verifica`: `{"bucati": 1, "gresite": [], "ok": true}`.
- Amprentele celor 21 de fișiere păzite: 21/21 la fel ca la S211, înainte și după.

## Licențe

| categorie | de unde | licență |
|---|---|---|
| `chat_fapt` | fapte din wikipedia_ro în șabloane scrise de noi | CC BY-SA 4.0 (Wikipedia RO) |
| `chat_dialog` | replici scrise de noi + fapte din wikipedia_ro | CC BY-SA 4.0 (partea din Wikipedia) |
| `chat_social` | șabloane scrise de noi | ale noastre |
| `chat_calcul` | calcule generate | generate de noi |
| `text`, `nu_scrie`, `da_nu`, `conversatie`, `instr_*` | perechile „din text” ale lui #651 (S109): wikipedia_ro + `conversatie_simpla.json` | CC BY-SA 4.0 |

Din `lucru/romana_raspunsuri/info.json`: „wikipedia_ro (CC BY-SA 4.0) + docs/conversatie/conversatie_simpla.json”. Nicio
categorie fără sursă clară. Șirul întreg: CC BY-SA 4.0, cu atribuirea „Wikipedia în limba română”.
