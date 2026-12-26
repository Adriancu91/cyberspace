# R4 pe workstation — pasul pentru executantul Kronos (scris de `examene`, 25 dec 2026 ~20:20)

**Temeiul:** Adrian, 25 dec 16:30 (`DECIZII.md`: azi centrul hotărăște cererile) → nota centrului la C-209, 16:30 (b):
**R4 pe workstation: DA**, cu condițiile din 23 dec: **un singur site** (`subiecte.edu.ro`), **o cerere la 2 secunde**,
**viteză mică**, **fișierele rămân pe workstation**, **doar ca examen** (niciodată ca text de învățare), **nimic din
texte în hub**. Programele: `examene/r4/program/` **1.11** (sumele în `examene/r4/EXAMEN/SHA256SUMS_PROGRAME`).
Kronos are deja sarcina ca **S245** (`stare/kronos.md`); pașii de mai jos o fac precisă. Doar procesor, fără placă.

## Ce e nou față de `EXAMEN/README.md` (de ce l-am scris)
1. **`pdftotext` probabil lipsește pe workstation** (Windows; nu se instalează nimic). Fără el, `construieste.py` nu poate
   face paza celor doi cititori și ar lăsa 87 de grupuri în loc de 65 → altă sumă. De aceea 1.10 are
   `--grupuri-scoase`: scoate **exact** cele 22 de grupuri scoase de paza de pe TUF (lista din
   `examene/r4/EXAMEN/raport_construire.json`, doar nume de grupuri și numere).
2. **Nu tot `SHA256SUMS` iese la fel:** `MANIFEST_R4_SURSE.json` și `MANIFEST.json` au data descărcării. Trebuie să iasă la
   fel **fiecare PDF** (pasul 4) și **`itemi_r4.jsonl`** (pasul 5). Scris și în `PREINREGISTRARE.md` §6 (adaosul 25 dec).

3. **1.11 (26 dec, după oprirea S245 la pasul 0, 25 dec 22:20):** pe Windows ieșirea programelor pe țeavă era în cp1252
   și „ț” / „ș” le opreau (11 teste picate, `UnicodeEncodeError`). Acum fiecare program își scrie singur ieșirea în
   UTF-8 (`comun.iesire_utf8`), oricare ar fi consola; nu mai trebuie `PYTHONUTF8` sau `-X utf8`. Tăierea, aducerea și
   pazele sunt **neschimbate**: suma `itemi_r4.jsonl` rămâne `9fb6a110…66f5`.

4. **1.12 (26 dec, după oprirea S245 la pasul 4, 26 dec 06:32):** pe Windows certificatul `subiecte.edu.ro` nu se
   verifica (`unable to get local issuer certificate`; pe TUF, cu Linux, se verifica). Verificarea **rămâne pornită**:
   `aduce.py` primește în plus lista publică de autorități a Mozilla (aceeași ca pe Linux), din
   `EXAMEN\certificate\` (`README.md` acolo: sursa, licența MPL-2.0, suma), cu `--ca-fisier` + `--ca-sha256`.
   Nu se instalează nimic, magazinul Windows nu se schimbă. Pașii noi 4a / 4b: o singură strângere de mână TLS, nicio
   cerere HTTP, nimic adus. **Dosarul `EXAMEN\certificate\` trebuie copiat lângă `program\`** (ca restul `EXAMEN\`).

## Pașii (dosarul de lucru `DEST`, de ex. `D:\kronos\examene_r4`, în afara hub-ului și a datelor de antrenare)
| pas | comanda (din `examene/r4/program/`) | trebuie să iasă | altfel |
|---|---|---|---|
| 0 | `python -c "import hashlib,sys;[print(hashlib.sha256(open(f,'rb').read()).hexdigest(),f) for f in sys.argv[1:]]" aduce.py comun.py construieste.py noteaza.py pdftext.py scurgeri.py test_r4.py` | aceleași sume ca `..\EXAMEN\SHA256SUMS_PROGRAME` (7 / 7) | stop |
| 0b | `python -m unittest test_r4` | `Ran 66 tests` … `OK` (pot fi „skipped” 1 dacă lipsește `qpdf` și încă 4 dacă lipsește `openssl`; ~2,7 min) | stop; în hub doar numele testelor picate și prima linie a erorii |
| 4a | `python aduce.py --dest DEST\lant_a --lant` (fără listă; doar ca să se vadă cauza) | **așteptat cod 1**, `TLS subiecte.edu.ro:443: NU — certificatul nu se verifică: unable to get local issuer certificate (cod 20)` | merge mai departe oricum; în hub vine `LANT_R4.json` (fără texte: versiuni, câte autorități, eroarea) |
| 4b | `python aduce.py --dest DEST\lant_b --lant --ca-fisier ..\EXAMEN\certificate\cacert_mozilla_certifi_2026.10.19.pem --ca-sha256 50f79f98dac192b20dbf73f35c56f0b0c557ab267ff5199d1117cc1180b70785` | cod 0, `TLS subiecte.edu.ro:443: VERIFICAT` | stop; în hub `DEST\lant_b\LANT_R4.json` |
| 4 | `python aduce.py --dest DEST --compara ..\EXAMEN\MANIFEST_R4_SURSE.json --viteza-max-kb 250 --ca-fisier ..\EXAMEN\certificate\cacert_mozilla_certifi_2026.10.19.pem --ca-sha256 50f79f98dac192b20dbf73f35c56f0b0c557ab267ff5199d1117cc1180b70785` (pauza implicită = 2 s; nu se micșorează) | `COMPARARE …: 69 la fel, 0 diferite sau lipsă`, cod 0; ~37 MB, câteva minute | stop: site-ul s-a schimbat; se scrie doar lista adreselor diferite |
| 5 | `python construieste.py --dest DEST --grupuri-scoase ..\EXAMEN\raport_construire.json` (dacă `pdftotext` există, merge și `--al-doilea pdftotext`) | `rămân: 65 (acolo 65)`, fără „ATENȚIE”; în `DEST\SHA256SUMS` rândul `itemi_r4.jsonl` = `9fb6a1105fe6b7179ccb67ac1d7d4c6d4294acdbc9a9df644818ea909b4666f5` | stop, fără notare; nimic scos sau pus de mână |
| 6 | `python scurgeri.py --dest DEST --antrenare <W2 antrenare.txt> <conversația .jsonl> <hrana> … --iesire DEST\scurgeri_r4.json` (toate textele văzute de Kronos) | „potriviri rămase: 0” | stop |

Pașii 7–8 (biții, nota) rămân ai supraveghetorului, după ce el fixează sumele (`PREINREGISTRARE.md` §6) și copiază
pre-înregistrarea în repo — **înaintea martorului**.

## Ce vine în hub (prin supraveghetor) — doar numere
Pasul 4: rândul `COMPARARE` (numere). Pasul 5: `itemi_pe_parte`, rândul „rămân …”, suma `itemi_r4.jsonl`. Pasul 6:
`pe_parte`, `ani_scosi`, `motive`, `potriviri_ramase_in_ce_se_noteaza` și câte grupuri R4-EN rămân (pragul 40).
**Niciodată** PDF-urile, `text\`, `itemi_r4.jsonl`, `previzualizare.txt` sau vreun rând de examen.

## Ce poate ieși prost (și ce faci)
- Pasul 4 dă diferențe: ministerul a schimbat fișierele sau adresele (pornirea trimite deja spre `/2027/`). Nu cauți în
  altă parte; scrii în stare numărul și adresele diferite.
- Pasul 5 dă altă sumă: cititorul propriu a dat alt text pe Windows (n-ar trebui: doar Python standard). Scrii versiunea
  de Python și `itemi_pe_parte`; agentul `examene` caută cauza din numere.
- Pasul 6 scoate un an întreg (un singur an, 2026; regula „≥ 2 itemi găsiți → anul iese”): R4-EN poate coborî sub 40 →
  R4 doar se scrie (`PREINREGISTRARE.md` §5). Nu se schimbă regula.
