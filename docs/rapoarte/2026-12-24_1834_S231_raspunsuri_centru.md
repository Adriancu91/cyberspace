# S231 — Răspunsurile Kronos pentru centru (C-205 nota 08:54 + adaosurile 12:58 / 14:41)

Executantul Kronos, 24 dec 2026, 18:17 – 18:4x. Doar procesor, doar citit cod și fișiere; placa neatinsă; nicio descărcare,
nimic în `kronos/`, `module/`, `config/`, examen, paznic, jurnal; nu am scris în hub.
Laboratorul: fără `urmatorul-test.txt` / `porneste-test.txt` la pornire; `laborator-ocupat.txt` = OCUPAT la 18:17, LIBER la sfârșit.

**Documentul cu răspunsuri (pentru centru, îl duce supraveghetorul în hub):** `docs/raspunsuri_centru/2026-12-24_C205_0854.md`.

## Pe scurt, întrebare cu întrebare

1. **Notarea la 16 straturi — da.** Lanțul de note citește numărul de straturi din fișier (`module/model_gpt.py` r. 685–693;
   `.kgr` prin `kronos.setari`); S221 a notat modelul 16 × 768 cu note identice (commit `b57b202`). Un risc: scriptul
   `lucru/cascada/S200_proba/completeaza_chei.py` cere 148 de tensori (12 straturi) — contează doar dacă `.kgr`-ul lui B vine
   fără cheile `kronos.*`. Româna = biți totali ÷ octeți totali pe cele 3 texte (fiecare la 100.000 de caractere), nu media celor trei.
2. **Răcirea se oprește la 0** (câmpul `optimizator.rata_dupa_ceas`; codul `module/model_trepte.py` r. 153–161). Vârful 6e-4.
3. **Î3** verificarea pachetului există și durează sub 1 min (`pachet_os_a2.py verifica`); o antrenare dintr-un pachet nu se poate
   proba în Windows. **Î4** `reteta.json` se poate face fără Windows dintr-un `.kgr` existent (probabil); câmpurile „din Windows”
   sunt doar copiate; un start de la zero cere CUDA. **Î8** 912 / 4.560 / 18.240 / 7.296 sunt **secunde de ceas** (nu pași); 6e-4 e rata de vârf.
   **Î14** tokenizerul e reproductibil pe același cod și aceleași fișiere; la egalitate câștigă perechea cea mai mică (heap pe tuplu);
   la `bpe_16384` frecvențele sunt zecimale, deci depinde de ordinea adunărilor. **Î16** „C3” nu apare la noi; lista de ținut deoparte
   = cele 4 fișiere din manifestul EC-1 + `chat_deoparte_titluri.json` (cu sume), plus examenele „răspuns din text” și `ascuns.jsonl`.
4. **Confirmări:** Î6 / Î9 **da, cu precizare** (fiecare fișier la octet cum e azi: `FORMAT.md` / `reteta.json` / `SHA256SUMS` cu `\r\n`,
   dar `index.json` din `bucati_din_text.py` cu `\n`). **Î18 — „titlurile potrivite exact” e greșit pentru Kronos:** la noi se
   potrivesc după normalizare (fără diacritice, litere mici), nu la octet. EC-1 cu ferestre de 50 — da, în `suprapunere.py`.
   **Î20** da; lista S110 / S119 nu are `examen_formulari.json` și `conv_tinut_deoparte.jsonl` — de pus explicit.
5. Marginea „p < 13” și netezirea de la nivelul 0 sunt cum le-am vrut (`a2_memoria_numarata.py` r. 46, 135, 357–358; 5–8, 218–230).
6. **`note_r4` (a)–(c): `scurgeri.py` și `noteaza.py` (cel cu refuzul) nu sunt în repo-ul Kronos**, deci nu le-am putut verifica
   pe cod. Din ce e la noi: (a) tiparul e intenționat; (b) nu atinge azi nimic (singurele câmpuri puse unul în altul sunt `cheie`
   și `numere`); (c) problemă reală în principiu (`lower()` pe Σ depinde de vecini), aproape fără efect azi (2 rânduri cu Σ în textele apărate).
7. **Biții pe item:** prompt + `" " + raspuns.strip()`, fără separator / simbol de început; tăiere din stânga la `context + 1`;
   răspuns peste context → eroare și oprire; biți = Σ −log₂ p pe simbolurile răspunsului, octeți = UTF-8 cu spațiul din față,
   pe set Σ biți ÷ Σ octeți; `<|endoftext|>` nenotat. Exemplu: `" Cu plăcere!"` = 13 octeți; (8 + 4) / (4 + 4) = 1,5. `--biti` nu există.

## Cum am lucrat

Trei căutări în paralel prin cod (note + rețetă + ceas; tokenizer + examene + pachete; `note_r4` + biți), apoi am verificat
eu direct rândurile-cheie (`examen_ec1.py` r. 164–203, `model_trepte.py` r. 153–161, `reteta.json` S230 r. 49–68,
`tokenizer_bpe.py` r. 304–311) și am corectat numerele de rând unde erau decalate. Răspunsurile „probabil” sunt marcate așa în document.

## Testele

`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -q`: **1799 trecute, 1 sărit** (10 min 54 s; nu am atins cod, le-am rulat pentru siguranță).

## Ce urmează

- Supraveghetorul duce documentul în hub (centrul / Echipa 25).
- De hotărât de centru / Adrian (nu le-am schimbat): la `--biti`, oprire vs. sărirea itemului prea lung; la `note_r4` (c), `casefold()`
  sau tăierea bucăților la spațiu; potrivirea titlurilor cel puțin după pliu (fără diacritice), nu la octet.
- În coadă, următoarea: **S232** (pachetul brațului B), dacă laboratorul nu cere placa pentru o probă OS.

## Ce aștept de la Adrian

Nimic de hotărât acum.
