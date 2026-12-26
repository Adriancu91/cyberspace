# Copie din Cyber-hub pentru S245 (supraveghetorul; adusă la zi 26 dec 2026 04:20)

- **R4 1.11** (26 dec 04:20): `program/` = `examene/r4/program/`, `EXAMEN/` = `examene/r4/EXAMEN/` și
  `PASUL_WORKSTATION.md` = `examene/r4/PASUL_WORKSTATION.md`, de la hub `8198e86ea` (capul hub-ului la copiere: `913197086`).
- `program/*` verificat cu `EXAMEN/SHA256SUMS_PROGRAME` (fișierul are suma `717ec4a5…53e2`): 7 / 7 OK.
  `python3 -m unittest test_r4` în cloud: **60 teste, OK** (~2,3 min).
- Față de copia din 25 dec (1.10 la hub `1bd20400e`): s-au schimbat cele 7 programe și `EXAMEN/README.md` +
  `EXAMEN/SHA256SUMS_PROGRAME`; `MANIFEST_R4_SURSE.json`, `PORNIRE.json`, `SHA256SUMS`, `raport_construire.json` sunt la octet
  aceleași. Nou aici: `PASUL_WORKSTATION.md` (pașii 0, 0b, 4, 5, 6 cu ce trebuie să iasă).
- `SHA256SUMS_COPIE` = sumele celor 14 fișiere copiate.
- Aici nu e niciun text de examen. Ce aduce și construiește R4 rămâne pe workstation, în afara repo-ului.
