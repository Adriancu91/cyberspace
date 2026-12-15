# Lista exactă pentru centru: pachetul de noapte fără bucăți S195 (pentru 1.7)

Scris de executantul Kronos, 15 decembrie 2026, ~17:31. Doar sume — **nimic copiat** pe `CYBERDATE`, pe stick sau în
hub (ca la S181, copierea o face centrul, după „da”-ul lui Adrian; cel din 13 dec acoperă doar fișierele S181). Sumele
calculate cu `lucru/cascada/S195_proba/s195.py` → `lucru/cascada/S195_proba/s195.json` (în `lucru/`, nu în Git).

## 1. Ce se copiază

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`.

| # | fișier | sursa în Windows | ținta | octeți | SHA-256 |
|---:|---|---|---|---:|---|
| 1 | `FORMAT.md` | `lucru\pachet_os\S184_R0_t304_s1163_start\FORMAT.md` | pe `CYBERDATE`, un dosar NOU al pachetului de noapte (locul îl spun OS-ul / centrul) — nu peste dosarul S181 | 1.262 | `4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60` |
| 2 | `ferestre.bin` | `lucru\pachet_os\S184_R0_t304_s1163_start\ferestre.bin` | același dosar; e fișierul dat lui `--ferestre-pachet` | 15.728.997 | `e32703d920ac695b145ce7e331fa0735977288d4cd6f8caa79eb6c799922b5db` |
| 3 | `reteta.json` | `lucru\pachet_os\S184_R0_t304_s1163_start\reteta.json` | același dosar | 10.254 | `86a81da372f8e8f959274b15b6a4fa412afe4176a7ce200998ca0b3ee142d3d0` |
| 4 | `start_f32.kgr` | `lucru\pachet_os\S184_R0_t304_s1163_start\start_f32.kgr` | același dosar; e fișierul dat lui `--start-pachet` | 392.361.568 | `e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf` |

Total: 408.102.081 octeți (+ `SHA256SUMS` de 313 octeți, sha `585f7acc489c048d7f8de1321000eb14954243efb094c5b1edf40f7486eaf09d`,
care merge și el în dosar).

- `FORMAT.md` și `start_f32.kgr` sunt **aceleași fișiere** ca în pachetul S181 (aceeași sumă). Dacă `start_f32.kgr` S181
  e deja pe `CYBERDATE`, OS-ul îl poate folosi de acolo — suma trebuie să fie `e1207b7e…f292bf`.
- `ferestre.bin` și `reteta.json` sunt **noi** (S181 avea `8a8c493d…` / `33930701…`); fără ele noaptea s-ar opri la
  36.446 de pași (152 min).
- Cele 3 texte de validare sunt aceleași ca la S181 (`LISTA_CYBERDATE_S181.md`, rândurile 5–7); nu se copiază din nou.

## 2. Verificarea făcută azi

- `SHA256SUMS` din dosar: **4/4 potrivite** cu fișierele de pe disc.
- Rețeta: `argumente` = cele din `lucru/laborator/S184_R0_t304_s1163/rezultat.json` (nicio diferență); `faze.buget_secunde`
  18.240, `faze.bucati_secunde` 0, `k_bucata` 1; 72.819 pași (≥ 67.300, calculul Cyber-GPU pentru 1.7).
- Ferestrele: primele 874.704 (36.446 pași × 24) identice cu pachetul S181; numărătoarea pe grupe la pasul 55.876 =
  cea a rulării S184.
- Startul: S181 ↔ S184 aceeași sămânță 1163, rețeta 0, același model; diferă doar timpii. `reteta.json` are
  `"start": null` (nu e editată de mână); vezi `PACHET_OS.md`, secțiunea „pachetul S195”.

## 3. Comanda de verificare după copiere

```
cd <dosarul pachetului de noapte> && sha256sum -c SHA256SUMS          # 4 × OK
```

Toate 4 trebuie să dea OK; altfel copia nu e bună (noaptea nu se judecă pe ea). Noaptea 1.7 se compară cu
`S184_R0_t304_s1163`: română ≤ 1,2818, `examen_bpb` ≤ 0,4409, cod ≤ 0,9177, numere ≤ 0,5259, fabule ≤ 0,1201.
