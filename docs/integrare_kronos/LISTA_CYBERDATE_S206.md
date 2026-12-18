# Lista exactă pentru centru: pachetul de 10 ore fără bucăți S206

Scris de executantul Kronos, 18 decembrie 2026. Doar sume — **nimic copiat** pe `CYBERDATE`, pe stick sau în hub.
Copierea cere „da”-ul lui Adrian; cel din 15 dec 19:18 acoperă doar pachetul S195. Sumele sunt calculate cu
`lucru/cascada/S206_proba/s206.py` → `lucru/cascada/S206_proba/s206.json` (în `lucru/`, nu în Git).

## 1. Ce s-ar copia

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`. Ținta: pe `CYBERDATE`, un dosar NOU al pachetului de
10 ore (locul îl spun OS-ul / centrul), nu peste dosarele S181 sau S195.

| # | fișier | sursa în Windows | octeți | SHA-256 |
|---:|---|---|---:|---|
| 1 | `FORMAT.md` | `lucru\pachet_os\S196_R0_t608_s1163_start\FORMAT.md` | 1.262 | `4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60` |
| 2 | `ferestre.bin` (dat lui `--ferestre-pachet`) | `lucru\pachet_os\S196_R0_t608_s1163_start\ferestre.bin` | 31.503.909 | `6d2eed7c4b4afa01e99c61c365550f08e841b3d0448c1d2277408e3c0fcd65db` |
| 3 | `reteta.json` | `lucru\pachet_os\S196_R0_t608_s1163_start\reteta.json` | 9.128 | `9dae266312fa6d712206ef2243804b0e488ee3a9647548f58776394933ff306f` |
| 4 | `start_f32.kgr` (dat lui `--start-pachet`) | `lucru\pachet_os\S196_R0_t608_s1163_start\start_f32.kgr` | 392.361.568 | `e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf` |

Total: 423.875.867 de octeți (+ `SHA256SUMS` de 313 octeți, SHA-256
`ca0bc69b80c87376df1d872b4cf66a3c400e206c42fb0479db547a6d34eac8c4`, care merge și el în dosar).

- `FORMAT.md` și `start_f32.kgr` sunt **aceleași fișiere** ca în pachetele S181 și S195 (aceeași sumă). Dacă startul e
  deja pe `CYBERDATE`, OS-ul îl poate folosi de acolo.
- `ferestre.bin` și `reteta.json` sunt **noi**: cu cele din S195, antrenarea s-ar opri la 72.819 pași.
- Cele 3 texte de validare sunt aceleași ca la S181 (`LISTA_CYBERDATE_S181.md`, rândurile 5–7); nu se copiază din nou.

## 2. Verificarea făcută

- `SHA256SUMS`: **4/4 potrivite** cu fișierele de pe disc.
- Rețeta: `argumente` = cele din `lucru/laborator/S196_R0_t608_s1163/rezultat.json` (nicio diferență);
  `faze.buget_secunde` 36.480, `faze.bucati_secunde` 0, `k_bucata` 1; 145.851 de pași, 3.500.424 de ferestre.
- Ferestrele: primele 1.747.656 (72.819 pași × 24) identice cu pachetul S195; numărătoarea pe grupe la pasul 112.193 = cea
  a rulării S196.
- Startul: S181 ↔ S196 au aceeași sămânță (1163), rețeta 0 și același model; diferă doar timpii. `reteta.json` are
  `"start": null` (nu e editată de mână); vezi `PACHET_OS.md`, secțiunea „pachetul S206”.

## 3. Comanda de verificare după copiere

```
cd <dosarul pachetului de 10 ore> && sha256sum -c SHA256SUMS          # 4 × OK
```

Toate 4 trebuie să dea OK; altfel copia nu e bună. Rularea se compară cu `S196_R0_t608_s1163`: română ≤ **1,2276**.
Celelalte patru limite nu sunt hotărâte încă.
