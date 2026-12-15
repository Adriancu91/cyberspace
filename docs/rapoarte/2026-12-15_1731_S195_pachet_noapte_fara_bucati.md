# S195 — pachetul OS de noapte fără bucăți (din `S184_R0_t304_s1163`), pentru 1.7

Executantul Kronos, 15 decembrie 2026, 17:31. Aprobat de centru (hub `COMENZI.md` C-201, „17:10 — DA pentru S195”,
doar procesor). **Placa n-a fost atinsă.** Durata: câteva minute (pasul 1 ~1 min, copierea + verificarea ~1 min).

## Pe scurt

**GATA.** Pachetul `lucru/pachet_os/S184_R0_t304_s1163_start/` are 4 fișiere, 4/4 sume corecte, **72.819 pași**
(minimul cerut 67.300), rețeta = S184 exact, startul = fișierul S181 (aceeași sămânță și același model). Nimic copiat pe
`CYBERDATE` / stick. Lista pentru centru: `docs/integrare_kronos/LISTA_CYBERDATE_S195.md`.

## Ce am făcut, pas cu pas

1. **Ferestrele și rețeta, fără start** (procesor):
   `python -X utf8 unelte/pachet_os.py --fara-start --din-rulare lucru/laborator/S184_R0_t304_s1163 --rulari-referinta
   lucru/laborator/S184_R0_t304_s1163 lucru/laborator/S188_R0_t304_s1164 lucru/laborator/S189_R0_t304_s1165
   lucru/laborator/S194_R0_t304_s1166 --iesire lucru/pachet_os/S184_R0_t304_s1163_fara_start` → cod 0;
   pași = ⌈1,3 × 56.014⌉ = **72.819** (cea mai lungă = S194), 1.747.656 ferestre. ≥ 67.300 ✓.
2. **Startul din S181:** `rezultat.json` S181 ↔ S184 — sămânța 1163 / 1163, rețeta 0 / 0; argumentele diferite:
   doar `minute`, `minute_bucati`, `incalzire_minute`, `racire_minute`, `iesire`; în `setari_model` doar
   `incalzire_secunde`, `racire_secunde` (urma timpilor). Modelul (12 straturi, 12 capete, 768, context 512,
   tokenizer) identic. `start_f32.kgr` S181: SHA-256 `e1207b7e…f292bf` ✓; `init_pe: cuda` în rețeta S181 ✓.
3. **Dosarul final** `lucru/pachet_os/S184_R0_t304_s1163_start/` (nou): `FORMAT.md`, `ferestre.bin`, `reteta.json`
   copiate neschimbate de la pasul 1 (sume identice cu originalele) + `start_f32.kgr` din S181; `SHA256SUMS` cu cele
   4 nume (sumă, două spații, nume). `reteta.json` are `"start": null` — n-am editat-o; în `PACHET_OS.md` scrie că
   startul e fișierul S181 (în el „sursa” spune 152 min, greutățile sunt cele de la pasul 0).
4. **Verificări:**
   - `SHA256SUMS` **4/4** (verificat cu scriptul; `sha256sum -c` e blocat în rulările fără om, l-am înlocuit cu
     aceeași socoteală în Python);
   - `argumente` din rețetă = cele din `rezultat.json` S184 — **nicio diferență**;
   - `faze.buget_secunde` = **18.240**, `bucati_secunde` = **0**, `k_bucata` = **1** ✓;
   - primele **36.446 × 24 = 874.704** ferestre (începuturi + grupe) **identice** cu pachetul S181 ✓;
   - numărătoarea pe grupe la pasul **55.876** = cea din rularea S184 ✓ (en 550.605, wiki 174.418, web 163.954,
     cărți 57.541, ro_alt 52.559, cod 233.945, numere 108.002);
   - SHA 21/21 neschimbat (comparat cu cel de după S194), C: 160,2 GB liberi.

## Sumele

```
S184_R0_t304_s1163_start:
4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60  FORMAT.md        (1.262 o)
e32703d920ac695b145ce7e331fa0735977288d4cd6f8caa79eb6c799922b5db  ferestre.bin     (15.728.997 o)
86a81da372f8e8f959274b15b6a4fa412afe4176a7ce200998ca0b3ee142d3d0  reteta.json      (10.254 o)
e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf  start_f32.kgr    (392.361.568 o)
SHA256SUMS: 313 o, 585f7acc489c048d7f8de1321000eb14954243efb094c5b1edf40f7486eaf09d
```

## Teste

Codul nu s-a schimbat (`git diff` pe `unelte/`, `module/`, `kronos/`, `config/`, `teste/` gol) → rămâne valabil pytest-ul
de la S194: **1744 trec / 1 sărit**. N-am rulat pytest acum (S196 începe la 19:00 și sarcina spune că ajunge cel de la S194).

## Ce NU am făcut

Placa; nimic în `kronos/`, `module/`, `config/`, unelte, examen, paznic, jurnal; pachetul S181 neatins; nimic șters
(dosarul intermediar `S184_R0_t304_s1163_fara_start/` rămâne); nimic copiat pe `CYBERDATE` sau pe stick.

## Ce aștept / ce urmează

- **Centrul / Adrian:** „da” pentru copierea celor 4 fișiere pe `CYBERDATE` (lista S195), ca 1.7 să poată porni din ele.
- **Executantul:** S196 (noaptea 15→16, referința fără bucăți la 608 min) de la 19:00, ultima pornire 19:40.
