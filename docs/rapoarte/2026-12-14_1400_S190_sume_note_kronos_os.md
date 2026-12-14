# S190 — sumele textelor pentru `run kronos --note-kronos` din OS + cum se face dovada 1.5 (14 dec 2026, 14:00)

Executantul, rulare pornită de cascadă (fără om). C-198, `PLAN-OS.md` pasul 1.5, partea Kronos. Doar citire + un document.

## Pe scurt

- **Toate sumele cerute de OS se potrivesc.** `examen_bpb` (fișierul întreg), cod, fabule, numere — aceleași cu cifrele
  OS-ului și cu S155. Fișierul cu numere din hub este, octet cu octet, bucata pe care o notează Kronos.
- **Sumele întregi cerute de OS** (le avea doar pe ale bucăților): `cod_stack` 6.867.734 o, `760fa5c2…54ced`;
  `fabule_ro` 35.902.424 o, `83368816…50d06`.
- **⚠ Un lucru de verificat de OS:** fișierul pentru `examen_bpb` (`tinystories_r2/validare.txt`) are capete de rând
  Windows („\r\n”, 13.043). Kronos (Python) le face „\n” când citește. Bucata notată de Kronos are suma
  `1f794ede…95deb`; dacă OS-ul ia octeții bruți, iese `242b8424…119d` și nota `examen_bpb` nu se mai compară.
- Documentul: `docs/integrare_kronos/NOTE_KRONOS_OS_1_5.md` (tabelul + comenzile dovezii 1.5).

## Ce am făcut

1. `git pull`, `cascada.py stare`: fereastra „zi”, placa liberă (610 MB, 31 °C), niciun proces greu, nimic `in_lucru`.
   Prima sarcină `aprobat` potrivită: S190 (condiția „după ce S188 e raportată” îndeplinită). `in_lucru` urcat (24663a8).
2. Sumele (scriptul `lucru/cascada/S190_proba/sume.py` → `sume.json`, doar citire cu `hashlib`):

| text | octeți fișier | SHA-256 fișier | bucata (caractere / octeți) | SHA-256 bucată | = OS / S155 |
|---|---:|---|---:|---|---|
| `examen_bpb` — `date/tinystories_r2/validare.txt` | 2.013.211 | `fb1af2a208d120425a104d1fa76881b85ab906a633d93e9f24ce45c07693d491` | 100.000 / 100.064 | `1f794ededc5b2e3186c9ea51dd632b27c9f867e69cb0c2d5df6c941bce595deb` | fișier **da** (= OS); bucata: OS-ul nu are încă suma ei |
| cod — `date/ws/curat/cod_stack/validare.txt` | 6.867.734 | `760fa5c2b2f874b7fc0bc9bd2824724cdaec925fa9faf50797592559abb54ced` | 94.171 / 94.174 | `69131593fb3d03f265aecf3bee71c23bf9ebbdd7f47b57c8ba1a0cbbbddcde53` | **da** |
| fabule — `date/ws/curat/fabule_ro/validare.txt` | 35.902.424 | `83368816c8bfdd2c13126a884c990976d4d87a59c79bdb7d37b846f415250d06` | 98.510 / 107.999 | `3411f898cb8e072d5e006cfc5c62de03cb112a18cb1c675a981fbd5ce0d25905` | **da** |
| numere — `text_numere(samanta=1)` / hub `C-198_1.5_numere_s1.txt` | 101.051 | `b9c6fb6d382bd536b1a22091d0e3cf0c332966402518eae36a6a4dd475351198` | 99.053 / 101.051 | același | **da** (fișierul hub = bucata Kronos = S155) |
| europarl (informativ, nu e pe stick) | — | — | 99.707 / 102.332 | `55881874009f812dfd6b4fb737413c4759bcef84989169a08768007cee41888a` | = S155 |

   Fișierul cu numere și tabelul OS (`C-198_1.5_note_kronos.md`) le-am citit din hub prin API-ul GitHub, doar GET (sha git
   al fișierului numere `ecdff3d1…`); nimic scris în hub.

3. Capetele de rând (`crlf.py`): doar `tinystories_r2/validare.txt` are „\r\n” (toate rândurile); cod, fabule, europarl au
   doar „\n”. Bucata `examen_bpb` fără conversie are aceeași lungime în octeți (100.064, întâmplător), dar altă sumă
   (`242b8424af7babe9545703ea31403fd6029a92121b453148b869a23328f4119d`). Testul OS din tabel („bucata = Python
   `read_text()[:N]`”) e corect doar dacă `kronos.rs` face și el „\r\n” → „\n”; dacă testul QEMU a folosit un text fără
   „\r”, nu prinde asta. **Nu am reparat nimic** (nu e codul nostru); îl duce supraveghetorul în hub.
4. Comenzile dovezii 1.5 verificate că pornesc: `kgr1_in_model_pt.py --help` și `in-model-pt --help`, `martori_date.py
   --help`, importul `laborator_trepte.examene` / `martori_date.incarca` / `DateBucati` (`import_proba.py`). Nicio rulare
   pe vreun model. Atenție scrisă în document: `in-model-pt` primește doar KGR1 F32 cu cheile `kronos.*` — un `.kgr` din
   OS fără ele e refuzat clar (atunci OS-ul trebuie să le păstreze).
5. Documentul `docs/integrare_kronos/NOTE_KRONOS_OS_1_5.md` (tabel, ⚠ „\r\n”, cei 4 pași ai dovezii, regula ≤ 0,001).

## Teste

Cod neschimbat (doar un document și scripturi de citire în `lucru/`, care nu e în git) → nu am rulat pytest; cel verde e
de la sfârșitul S189: **1730 trec / 1 sărit** (543 s, 14 dec 13:29).

## Ce NU am făcut

Nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nicio unealtă nouă sau schimbată; nimic copiat pe stick
sau `CYBERDATE`; nicio rulare de model; nicio descărcare; nimic șters; nimic scris în hub.

## Ce urmează / ce aștept

- Supraveghetorul: copiază documentul în hub (`integrare/kronos/`) și duce întrebarea „\r\n” la OS.
- Executantul: S191 (oprirea de urgență din hub, partea Windows) — `aprobat`, procesor, la următoarea trecere.
- De la Adrian: nimic acum.
