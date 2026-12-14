# Notele lui Kronos în OS — pasul 1.5 din `PLAN-OS.md` (partea Kronos)

Scris de executant, 14 dec 2026 14:00 (S190). Doar citire: nimic schimbat în cod, date, examen sau unelte. Sumele se pot
reface oricând cu `lucru/cascada/S190_proba/sume.py` (rezultatul: `lucru/cascada/S190_proba/sume.json`).

Răspunde la cererea OS din hub (`stare/cyber-universe.md`, 13 dec 17:05) și la tabelul
`integrare/cyber-universe/C-198_1.5_note_kronos.md` (P6-450, `run kronos --note-kronos /usb/antrenare`).

## 1. Tabelul: fișierele întregi și bucățile

Bucata = textul pe care Kronos îl notează (biți ÷ octeții UTF-8 ai bucății). „= OS” compară cu cifrele OS-ului din
tabelul de mai sus și cu S155 (`docs/preinregistrari/2026-12-03_date_d1.md`).

| loc pe stick (`E:\antrenare\`) | sursa pe workstation | octeți fișier | SHA-256 fișier | bucata: cum e tăiată | bucata: caractere / octeți | SHA-256 bucată | = OS |
|---|---|---:|---|---|---:|---|---|
| `examen_bpb\validare.txt` | `date\tinystories_r2\validare.txt` | 2.013.211 | `fb1af2a208d120425a104d1fa76881b85ab906a633d93e9f24ce45c07693d491` | `read_text(encoding="utf-8")[:100000]`, netăiată (`module/examen_bpb.py` prin `DateBucati.text_validare()`) | 100.000 / 100.064 | `1f794ededc5b2e3186c9ea51dd632b27c9f867e69cb0c2d5df6c941bce595deb` | fișier **da**; bucata — OS-ul n-a scris încă suma ei (vezi ⚠ mai jos) |
| `martori\cod\validare.txt` | `date\ws\curat\cod_stack\validare.txt` | 6.867.734 | `760fa5c2b2f874b7fc0bc9bd2824724cdaec925fa9faf50797592559abb54ced` | `martori_date.felii()`: primele 100.000 de caractere, tăiate la text întreg | 94.171 / 94.174 | `69131593fb3d03f265aecf3bee71c23bf9ebbdd7f47b57c8ba1a0cbbbddcde53` | **da** (OS și S155: `69131593fb3d…`, 94.174 o) |
| `martori\fabule\validare.txt` | `date\ws\curat\fabule_ro\validare.txt` | 35.902.424 | `83368816c8bfdd2c13126a884c990976d4d87a59c79bdb7d37b846f415250d06` | la fel (`felii()`) | 98.510 / 107.999 | `3411f898cb8e072d5e006cfc5c62de03cb112a18cb1c675a981fbd5ce0d25905` | **da** (OS și S155: `3411f898cb8e…`, 107.999 o) |
| `martori\numere\validare.txt` | hub `integrare/cyber-universe/C-198_1.5_numere_s1.txt` (= `unelte/numere_ws.text_numere(300000, samanta=1)` tăiat ca `felii()`) | 101.051 | `b9c6fb6d382bd536b1a22091d0e3cf0c332966402518eae36a6a4dd475351198` | fișierul E bucata (`felii()` dă exact acest text) | 99.053 / 101.051 | `b9c6fb6d382bd536b1a22091d0e3cf0c332966402518eae36a6a4dd475351198` | **da** — fișierul din hub (citit prin API, doar GET; sha git `ecdff3d1…`) = bucata Kronos = S155, octet cu octet |

Informativ, a patra felie a martorilor (nu e pe stick, nu intră în notele OS): `europarl` 99.707 caractere / 102.332 o,
`55881874009f812dfd6b4fb737413c4759bcef84989169a08768007cee41888a` (= S155).

Cele 3 texte de validare ale românei (`validare\1..3\validare_curata.txt`) sunt deja pe stick (13 dec 15:50) și au
sumele din `docs/integrare_kronos/LISTA_CYBERDATE_S181.md` §3 (S186); nu le-am refăcut aici.

### ⚠ Capetele de rând la `examen_bpb` (de verificat de OS)

`date\tinystories_r2\validare.txt` are capete de rând **Windows („\r\n”)**: 13.043 în tot fișierul, niciun „\n” singur.
Celelalte trei (cod, fabule, europarl) au doar „\n”. Python-ul (`read_text`, `open(encoding=…)`) **transformă „\r\n” în „\n”**
la citire, pe orice sistem (nu doar pe Windows). Deci bucata pe care o notează Kronos e cea **fără „\r”**:

| bucata `examen_bpb` | octeți | SHA-256 |
|---|---:|---|
| cum o notează Kronos (`read_text()[:100000]`, „\r\n” → „\n”) | 100.064 | `1f794ededc5b2e3186c9ea51dd632b27c9f867e69cb0c2d5df6c941bce595deb` |
| greșit: primele 100.000 de caractere din octeții bruți (cu „\r”) | 100.064 | `242b8424af7babe9545703ea31403fd6029a92121b453148b869a23328f4119d` |

(Numărul de octeți iese întâmplător același; textul diferă.) Dacă `kronos.rs` citește fișierul ca octeți, trebuie să
facă la fel: „\r\n” → „\n” **înainte** de a lua primele 100.000 de caractere. Rândul `bucata SHA-256` al OS-ului pentru
`examen_bpb` trebuie să fie `1f794ede…95deb`; dacă e `242b8424…119d`, nota `examen_bpb` din OS nu se compară cu Kronos.
(Același lucru, informativ, dacă cineva salvează vreodată celelalte fișiere cu „\r\n”: azi nu au.)

## 2. Cum face Kronos dovada 1.5 când vine un `.kgr` din OS

Regula: același model, notat în OS (rândul `NOTE KRONOS: romana X; examen_bpb Y; cod Z; numere W; fabule V`) și în
Windows cu comenzile de mai jos → **fiecare din cele 5 note egală, diferența ≤ 0,001 → „1.5 dovedit”**. Altfel scriem
unde diferă: întâi sumele bucăților (dacă `bucata SHA-256` din OS ≠ tabelul de sus, e tăierea/fișierul, nu calculul);
dacă sumele sunt egale și nota diferă, e calculul.

Pașii (pe procesor, fără placă, toate verificate azi că pornesc — `--help` / import —, fără să rulez pe vreun model):

1. **`.kgr` → `model.pt`** (doar KGR1 **F32** cu cheile `kronos.setari`, `kronos.vocabular`, `kronos.ordine`, cum le scriu
   `kgr1_in_model_pt.py in-kgr1` și `pachet_os.py`; un fișier Q8_0 sau fără aceste chei e refuzat cu mesaj clar — atunci
   OS-ul trebuie să păstreze cheile la scriere):

   ```
   .venv/Scripts/python -X utf8 unelte/kgr1_in_model_pt.py in-model-pt --kgr lucru/os/<rulare>/model.kgr --iesire lucru/os/<rulare>/model.pt
   ```

2. **Martorii: cod, numere, fabule** (+ europarl, informativ) — unealta S155, neschimbată:

   ```
   .venv/Scripts/python -X utf8 unelte/martori_date.py --model lucru/os/<rulare>/model.pt --iesire lucru/os/<rulare>/martori.json
   ```

   Nota = `masurari.<model>.martori.<nume>.biti_pe_octet`; fișierul scrie și `sha256` al fiecărei bucăți (trebuie = tabelul).

3. **Româna și `examen_bpb`** — exact funcția laboratorului, `unelte/laborator_trepte.examene` (aceeași ca la S181–S189),
   dintr-un script mic în `lucru/os/<rulare>/` (nu o unealtă nouă):

   ```python
   import json, sys; sys.path.insert(0, ".")
   from unelte import laborator_trepte as lt
   from unelte.martori_date import incarca
   from module.date_bucati import DateBucati
   model = incarca("lucru/os/<rulare>/model.pt", "cpu")
   date = DateBucati(lt.BUCATI, lt.VALIDARE, lt.TOKENIZER)
   r = lt.examene(model, date, cu_r1=False)
   json.dump(r, open("lucru/os/<rulare>/examene.json", "w"), indent=1, default=str)
   ```

   Nota română = `r["romana"]["romana_bpb"]`; `examen_bpb` = `r["examen_bpb"]["val_bpb"]`. (Modelele laboratorului cu
   QK-norm se încarcă cu `laborator_date.ModelDate(qk_norm=True)` în loc de `incarca`; azi rețeta de bază nu-l folosește.)

4. Tabelul cu cele 5 note OS ↔ Windows și diferențele, în raportul sarcinii; „1.5 dovedit” doar dacă toate 5 ≤ 0,001.

## 3. Ce NU s-a făcut

Nimic copiat pe stick sau pe `CYBERDATE` (copierea o face centrul, după tabelul OS); nicio rulare de model; nimic scris
în hub (supraveghetorul copiază documentul în `integrare/kronos/`); nimic schimbat în `kronos/`, `module/`, `config/`,
examen, paznic, jurnal sau unelte; nimic descărcat (fișierul numere din hub e un text de-al nostru, citit prin API).
