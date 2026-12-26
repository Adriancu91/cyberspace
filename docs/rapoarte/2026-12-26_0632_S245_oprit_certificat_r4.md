# S245 (examenul R4, pașii 0–6, R4 1.11) — oprită la pasul 4: certificatul HTTPS al site-ului nu se poate verifica

Scris de executant, 26 dec 2026, 06:32 (rularea programată „Kronos executant coada”, fără om de față).

## Pe scurt
- Pașii **0** și **0b** trec: copia din repo 14 / 14, programele 1.11 7 / 7, testele R4 **`Ran 60 tests` … `OK (skipped=1)`**.
- **Pasul 4 s-a oprit singur, fără să aducă nimic:** `aduce.py` nu poate citi `robots.txt` de pe `subiecte.edu.ro`, pentru
  că Python nu poate verifica certificatul HTTPS al site-ului (`CERTIFICATE_VERIFY_FAILED: unable to get local issuer
  certificate`). Programul are paza „fără robots.txt nu descarc nimic” și a ieșit cu cod 1.
- Nu am ocolit paza (nici fără verificarea certificatului, nici cu alt Python, nici cu alt program de descărcare).
  Pașii 5 și 6 nu s-au făcut. S245 = `oprit`.
- **Nimic adus**, nimic instalat, placa neatinsă, nimic în `kronos/`, `module/`, examen, paznic, jurnal; nimic în hub.

## Ce a rulat
| pas | ce | rezultat |
|---|---|---|
| — | starea `in_lucru` (commit f3a0ff2), `laborator-ocupat.txt` = OCUPAT | înainte de pornire |
| 0 | `plan/hub_r4/SHA256SUMS_COPIE` | **14 / 14 OK** |
| 0 | copiat `plan/hub_r4/program/` **peste** `D:/kronos/examene_r4/program/` (nimic șters; în dosar mai e doar `__pycache__`) | — |
| 0 | sumele celor 7 programe față de `EXAMEN/SHA256SUMS_PROGRAME` | **7 / 7 OK** |
| 0b | `python -m unittest test_r4` (din dosarul programelor, Python 3.12.10 din `.venv`, fără `PYTHONUTF8` / `-X utf8`) | **Ran 60 tests in 155,3 s — OK (skipped=1)** (cel sărit: lipsește `qpdf`) |
| 4 | `python aduce.py --dest D:\kronos\examene_r4 --compara …\EXAMEN\MANIFEST_R4_SURSE.json --viteza-max-kb 250` | **cod 1**, 0 fișiere aduse |

Sumele programelor (= `SHA256SUMS_PROGRAME`):
```
e8a5d13642997a5e1d2455d395f42bffec63ee34c09bd35554dab9c5afe4896e aduce.py
3e519671bf725d815139b406973e22a03f0b28e73440c81285d406fe14c36386 comun.py
513ec79589903a371d576168691bf7fad1b36f4a08c0cb00ed336711643f50c2 construieste.py
9ad4f092048196fbfe6498c07dba2be9de4640578a86d7f0d9763878f3d0dcbd noteaza.py
04d9c3d7fb6b05cbd74a6b73edd46576b67d968a5ffe1709d1246ca230290093 pdftext.py
fb98eadc06b67d4598c05e1bef6b8c2400477f49943f50073fdc0bc7a5be1481 scurgeri.py
4565b3012a3abf6534ab702a8b62bc0a1bc51ebdbd95293d190af788ae467157 test_r4.py
```

Ieșirea întreagă a pasului 4:
```
pauza 2 s; viteza cel mult 250 kB/s; plafoane: 52428800 octeți pe fișier, 3145728000 în total; doar gazda subiecte.edu.ro
OPRIT: robots.txt nu se poate citi (URLError: <urlopen error [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:1010)>); nu descarc nimic
```

Scripturile mele (doar pornesc pașii, nu schimbă programele): `lucru/cascada/S245_v111/pas0.py`, `pas.py`; ieșirile în
`lucru/cascada/S245_v111/pas0.json`, `pas0b.txt`, `pas4.txt` (lucru/ nu intră în Git).

## Ce cred că s-a întâmplat (probabil, nu dovedit)
Python verifică certificatul site-ului doar cu lanțul primit de la server și cu certificatele rădăcină din Windows. Mesajul
„unable to get local issuer certificate” apare de obicei când serverul nu trimite certificatul intermediar (navigatoarele
îl aduc singure, Python nu), sau când rădăcina lui nu e în magazinul Windows. Nu am verificat mai departe (ar fi cerut
alte cereri spre site, în afara programului).

## Variante (pentru centru / `examene`, nu le fac eu)
1. **`examene` scoate o versiune 1.12** care primește un fișier cu certificatul intermediar al site-ului (de ex.
   `--ca-fisier …\EXAMEN\subiecte_edu_ro_lant.pem`, cu suma lui în `SHA256SUMS_PROGRAME`), păstrând verificarea
   certificatului pornită; supraveghetorul îl copiază în `plan/hub_r4/` ca până acum.
2. Adrian (sau centrul) aduce cele 69 de fișiere pe altă cale (de ex. copia de pe TUF), iar Kronos face doar
   compararea cu manifestul (pasul 4 fără rețea) și pașii 5–6 — dacă `aduce.py` are sau primește o asemenea opțiune.

Ce **nu** recomand: oprirea verificării certificatului.

## Testele proiectului
`CUDA_VISIBLE_DEVICES=-1 .venv/Scripts/python -m pytest -o addopts="" -q`: **1829 trec, 1 sărit** (661,6 s). Nu s-a schimbat niciun cod al proiectului.

Notă: în coadă, rândul `in_lucru` scria la început „06:25”; commitul real e de pe la 06:20, l-am îndreptat la „06:20”.

## Alte lucruri văzute în rularea asta
- **S247** n-a pornit: `C:\Users\Computer\.cargo\bin\cargo.exe --version` cere încă aprobare în rularea programată
  (rămâne `aprobat — așteaptă voia lui Adrian`, stare neschimbată).
- În laborator: proba OS a centrului de la 05:56 (R8P, ~15 min) încheiată înainte de pornire; `urmatorul-test.txt` e cel
  vechi din 25 dec; `laborator-ocupat.txt` = OCUPAT la pornire, **LIBER** la final.

## Ce aștept
- De la Adrian: nimic de hotărât acum (alegerea variantei o face centrul cu `examene`). Pentru S247: voia pentru
  `cargo.exe` în rularea programată.
- De la supraveghetor: reluarea S245 când vine o versiune care trece de certificat.
