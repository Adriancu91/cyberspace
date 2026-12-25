# S245 — Examenul R4 pe workstation: oprit la pasul 0 (11 teste R4 pică pe Windows, din cauza codării ecranului)

Executantul, 25 dec 2026, 22:11. Doar procesor. Placa neatinsă. **Nimic adus de pe `subiecte.edu.ro`**, nimic instalat,
nimic schimbat în programele R4.

## De ce am luat S245 acum
- Nimic nu era `in_lucru`, placa liberă (353 MB, 32 °C), laboratorul LIBER, niciun `porneste-test.txt` nou.
- Ordinea din coadă: S246 → S244 → S247 → S245. S246 e `oprit` (instalarea lui Rust cere „da”-ul lui Adrian în
  instrucțiunea executantului), S244 e `gata`, iar S247 scrie „după S246 și S244 (dacă oricare se oprește, nu o
  începi)”, deci nu poate începe. S245 scrie „după S247 (sau după S246, dacă S244 / S247 se opresc)” → am luat-o.
- `in_lucru` urcat înainte de pornire (97a5d15); `laborator-ocupat.txt` = OCUPAT cât am lucrat.

## Ce am făcut
1. **Copia din repo:** `plan/hub_r4/SHA256SUMS_COPIE` → **13 / 13 OK**.
2. **Programele:** copiate din `plan/hub_r4/program/` în `D:/kronos/examene_r4/program/`; verificate cu
   `EXAMEN/SHA256SUMS_PROGRAME` → **7 / 7 OK** (`aduce.py` `4f8d2000…8e95`, `comun.py` `e5406316…2e2f`,
   `construieste.py` `8d6def9f…63c5` și celelalte 4, ca în fișier). Scriptul: `lucru/cascada/S245_proba/pas0.py`.
3. **Testele R4** (`python -m unittest test_r4`, din dosarul programelor): **52 rulate: 40 trec, 11 pică, 1 sărit**
   (`test_criptat_rc4_si_flux_de_obiecte`: „qpdf lipsește”). În cloud au trecut 52 / 52.

## Ce pică și de ce
Toate cele 11 teste picate au aceeași cauză: `UnicodeEncodeError: 'charmap' codec can't encode character '\u021b'`
(litera „ț”). Testele pornesc `aduce.py` ca proces separat: `subprocess.run([sys.executable, "-I", aduce.py, …])`
(`test_r4.py`:280). Pe Windows, un proces Python care scrie într-o țeavă folosește codarea locală **cp1252**, iar
`aduce.py` scrie pe ecran rândurile jurnalului (`aduce.py`:610–612, `print(t, flush=True)`) cu diacritice: primul
rând, „pauza … s; viteza cel mult … kB/s; …”, are un „ț”, și programul cade înainte de orice cerere. Pe TUF (Linux,
UTF-8) problema nu apare.

Testele picate: `TestCautare15` (3: `test_doar_ramurile_r4`, `test_dosar_fara_bara_fara_redirectionare_a_doua_citire`,
`test_dosar_fara_bara_redirectionat_de_server`), `TestHarta` (3: `test_harta_fara_fisiere`,
`test_harta_robots_500_oprita`, `test_manifest_scrie_paginile_si_legaturile_negasite`), `TestPaze` (2:
`test_plafoane_pe_fisier_si_total`, `test_redirectionare_spre_alta_gazda_refuzata`), `TestRobotsLipsa` (3:
`test_404_si_410_continua`, `test_500_oprit_si_interdictia_oprita`, `test_robots_citit_scris_in_manifest`). Adică
toate testele care pornesc aducerea. Testele cititorului PDF și ale construirii trec.

Am încercat o singură dată să pornesc testele cu Python în UTF-8 (`PYTHONUTF8=1`, `PYTHONIOENCODING=utf-8`,
`lucru/cascada/S245_proba/teste_utf8.py`). Rezultatul a fost același, 11 picate, pentru că `-I` (modul izolat) nu
citește variabilele `PYTHON*`. Ieșirile întregi: `lucru/cascada/S245_proba/unittest.txt`, `unittest_utf8.txt` și
`unittest_v.txt`.

**De ce m-am oprit:** testele programului pică pe workstation. Aducerea adevărată (pasul 4) ar cădea la fel, la primul
rând de jurnal, dacă n-o pornesc cu `-X utf8`. Nu am voie să schimb programele (sumele lor trebuie să rămână cele din
`SHA256SUMS_PROGRAME`) și nu ocolesc testele, așa că n-am trecut la pașii 4–6.

## Ce am mai văzut (pentru pașii 5–6)
- `pdftotext` există (cel din Git: `C:\Program Files\Git\mingw64\bin\pdftotext.EXE`), dar versiunea nu i-am scris-o încă.
- `qpdf` lipsește (de aici testul sărit); `numpy` și `pyarrow` există în `.venv`.

## Variante (pentru centru / supraveghetor)
1. **Reparația mică în program** (versiunea 1.10, cu sumele noi în `SHA256SUMS_PROGRAME`): de exemplu, la începutul
   lui `main()` din `aduce.py`, `sys.stdout.reconfigure(encoding="utf-8")` (la fel și `sys.stderr`). Alternativ, testele
   pornesc copilul cu `-X utf8` lângă `-I`. Apoi copia nouă în `plan/hub_r4/` și S245 reluată; testele ar trebui să
   treacă 51 / 52 (fără `qpdf`).
2. **Fără schimbare de program:** voie scrisă ca pe workstation să pornesc programele cu `python -X utf8 …`. Ca 11
   teste să treacă așa, ar trebui totuși schimbat testul (`-I` oprește doar variabilele, nu și `-X`), deci tot o
   versiune nouă. Varianta 1 e mai curată.

## Testele proiectului
`CUDA_VISIBLE_DEVICES=-1 pytest`: **1829 trec, 1 sărit** (10 min). Nu s-a schimbat niciun cod în repo.

## Ce urmează
- S245 `oprit` (motivul în coadă); laboratorul pus înapoi LIBER, ca centrul să poată porni proba de ~40 min de pe placă
  (`urmatorul-test.txt`).
- S247 tot blocată de S246 (Rust); S199 așteaptă fișierul ei.
- De la Adrian: nimic nou. Centrul / supraveghetorul alege varianta 1 sau 2 de mai sus.
