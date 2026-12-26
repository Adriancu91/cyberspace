# Copie din Cyber-hub pentru S245 (supraveghetorul; adusă la zi 26 dec 2026 10:20)

- **R4 1.12** (26 dec 10:20): `program/` = `examene/r4/program/`, `EXAMEN/` = `examene/r4/EXAMEN/` (cu dosarul nou
  `EXAMEN/certificate/`) și `PASUL_WORKSTATION.md` = `examene/r4/PASUL_WORKSTATION.md`, de la hub `ca0aa4c97`
  (capul hub-ului la copiere: `f6ce47372`).
- `program/*` verificat cu `EXAMEN/SHA256SUMS_PROGRAME` (fișierul are suma `9b3b3970…5784`): 7 / 7 OK.
  `python3 -m unittest test_r4` în cloud: **66 teste, OK** (~2,7 min).
- `EXAMEN/certificate/cacert_mozilla_certifi_2026.10.19.pem` (suma `50f79f98…0785`): lista publică de autorități Mozilla
  din pachetul `certifi` 2026.10.19 (MPL-2.0; sursa și licența în `EXAMEN/certificate/README.md`). Verificată de mine:
  aceeași sumă ca `certifi/cacert.pem` din roata luată direct de pe PyPI (roata `42d35340…0e1b`). Doar certificate publice.
- Față de copia 1.11 (26 dec 04:20): s-au schimbat `program/aduce.py`, `program/test_r4.py`, `EXAMEN/README.md`,
  `EXAMEN/SHA256SUMS_PROGRAME`, `PASUL_WORKSTATION.md`; nou `EXAMEN/certificate/` (3 fișiere). Restul la octet același.
- `SHA256SUMS_COPIE` = sumele celor 17 fișiere copiate (fără acest README).
- Aici nu e niciun text de examen. Ce aduce și construiește R4 rămâne pe workstation, în afara repo-ului.
