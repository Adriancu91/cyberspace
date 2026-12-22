# Lista exactă pentru centru: șirul de conversație S217 (pentru prima antrenare de conversație din OS)

Scris de executantul Kronos, 22 decembrie 2026, 14:45. Doar sume — **nimic copiat** pe `CYBERDATE`, pe stick sau în hub:
copierea o face centrul. Sumele sunt calculate cu `lucru/cascada/S217_proba/pas.py sume` (în `lucru/`, nu în Git).

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`. Ținta: un dosar NOU pe `CYBERDATE` (locul îl spun OS-ul /
centrul), nu peste dosarele vechi.

## `lucru\bucati\conv_ec1_be12\`

| # | fișier | octeți | SHA-256 |
|---:|---|---:|---|
| 1 | `bucata_00000.bin` | 17.827.702 | `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023` |
| 2 | `index.json` | 762 | `17f850cc84788aaaaa325be7fa333d7338887b4a93145a2c0c015863718cd648` |

Total: 17.828.464 de octeți. Șirul: 8.913.851 simboluri int16 little-endian, tokenizerul `date/ws/bpe_16384.json`
(216.041 octeți, `2fcb9937a02ae3fb23723399d8fb2fdbecad96b697e0c626109d53232974b546`, același ca la W2).

## De știut

- **Nu sunt încă `ferestre.bin` / `reteta.json`:** amestecul cu textul W2 și felul în care OS-ul citește două șiruri se
  stabilesc cu sesiunea OS (S218).
- `index.json` pomenește sursa `lucru/cache/simboluri_conv_ec1_s217.pt` (17.829.465 octeți); nu trebuie copiată, bucata e
  tot șirul.
- Ce s-a scos și de ce: `docs/integrare_kronos/DATE_CONVERSATIE_OS.md`.

## Verificarea după copiere

În dosarul copiat: SHA-256 al lui `bucata_00000.bin` trebuie să fie `6ff1b2c7…1023` (același cu `sha256_tot` din
`index.json`).
