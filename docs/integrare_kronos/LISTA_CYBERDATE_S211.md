# Lista exactă pentru centru: pachetele lungi cu bucăți S211 (pentru proba 1.9)

Scris de executantul Kronos, 21 decembrie 2026. Doar sume — **nimic copiat** pe `CYBERDATE`, pe stick sau în hub: copierea o
face centrul. Sumele sunt calculate cu `lucru/cascada/S211_proba/s211.py` → `s211.json` (în `lucru/`, nu în Git).

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`. Ținta: câte un dosar NOU pe `CYBERDATE` (locul îl spun
OS-ul / centrul), nu peste dosarele vechi.

## 1. Treapta de 2 ore: `lucru\pachet_os\S171_A_t152_s1163_lung\`

| # | fișier | octeți | SHA-256 |
|---:|---|---:|---|
| 1 | `FORMAT.md` | 1.262 | `4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60` |
| 2 | `ferestre.bin` (dat lui `--ferestre-pachet`) | 18.360.093 | `19f29fd9356143fb33be755b0ac4eba60160d41b9a7c3a11df9ebff102096085` |
| 3 | `reteta.json` | 9.092 | `7d91aca16cf86402b98485e6f08a97eb3cdc5b4b3fed3a88a23e512162c81cdc` |
| 4 | `start_f32.kgr` (dat lui `--start-pachet`) | 392.361.568 | `3b2b7c896f09da0823e37f7d1f3daa4da11181513a7598c35a748a99e8d0bb91` |

Total: 410.732.015 octeți (+ `SHA256SUMS`, 313 octeți, `1b88bb49d79010caaabac35885e932cff11c0ed9fbf232acda3dde118b184904`).

## 2. Noaptea: `lucru\pachet_os\S174_A_t304_s1163_lung\`

| # | fișier | octeți | SHA-256 |
|---:|---|---:|---|
| 1 | `FORMAT.md` | 1.262 | `4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60` |
| 2 | `ferestre.bin` (dat lui `--ferestre-pachet`) | 36.720.093 | `f9ac6868b6d90f6e5eb8ca22ad68b5650d4cb2dea2b92da845dde2443bc2853e` |
| 3 | `reteta.json` | 8.531 | `c7eaf895c71ec569740dea51258c783128416e14a29ce9a172762c0f4d69626d` |
| 4 | `start_f32.kgr` (dat lui `--start-pachet`) | 392.361.568 | `e9b64f0c8f15619d73ac807a82d3001f78530a6851f20e45a7f9f48c0efdccf9` |

Total: 429.091.454 de octeți (+ `SHA256SUMS`, 313 octeți, `a4a1a60dbdebaad1a955efba258c7a75df486c862bba13e841993b680c44eb7b`).

## 3. De știut

- Față de pachetele vechi cu bucăți (`S171_A_t152_s1163_start`, `S174_A_t304_s1163_start`) sunt noi **doar `ferestre.bin` și
  `reteta.json`**. `FORMAT.md` și `start_f32.kgr` au aceeași sumă; dacă startul e deja pe `CYBERDATE`, poate fi folosit de acolo.
- Primele 1.575.912 / 2.995.440 de ferestre sunt identice cu cele din pachetele vechi: antrenarea e aceeași, doar se poate
  întinde până la 85.000 / 170.000 de pași (vechi: 65.663 / 124.810).
- `reteta.json` are `"start": null` (făcută fără placă, needitată); startul e fișierul 4.
- Textele de validare sunt cele de la S181 (`LISTA_CYBERDATE_S181.md`, rândurile 5–7).

## 4. Comanda de verificare după copiere, în fiecare dosar

```
sha256sum -c SHA256SUMS          # 4 × OK
```

Toate 4 trebuie să dea OK; altfel copia nu e bună. Pragurile rămân: română ≤ **1,3288** (2 ore) și ≤ **1,2601** (noaptea).
