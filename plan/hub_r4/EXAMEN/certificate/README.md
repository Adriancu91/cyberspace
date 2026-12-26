# Lista publică de autorități de certificare (pentru `aduce.py --ca-fisier`, R4 1.12)

**Ce e:** `cacert_mozilla_certifi_2026.10.19.pem` — lista autorităților rădăcină a programului Mozilla (aceeași pe care
o folosesc Linux-ul și Firefox), așa cum o publică pachetul Python `certifi` 2026.10.19. **Doar certificate publice**
(120 de blocuri `CERTIFICATE`, nicio cheie), 238.856 de octeți. Fișierul e **neschimbat**, octet cu octet.

**De ce:** pe workstation (Windows), Python ia din magazinul Windows doar autoritățile aflate deja acolo; Windows le
aduce pe celelalte abia când i le cere un program al lui. Așa `subiecte.edu.ro` nu se verifica (S245, 26 dec 06:32:
`unable to get local issuer certificate`), deși pe TUF (Linux, cu lista Mozilla) se verifica. Cu fișierul acesta,
Python pe Windows verifică site-ul **cu aceeași listă ca pe TUF** — verificarea rămâne pornită, nu se ocolește nimic.
Nu se instalează nimic și magazinul Windows nu se schimbă: lista e folosită doar de `aduce.py`, doar cât rulează.

**De unde (citit la sursă, 26 dec 2026 08:18):**
- roata `certifi-2026.10.19-py3-none-any.whl` de pe PyPI, SHA-256 `42d35340cc5b9ba78e818ddbff0c5b1c2b779de448a340fd1b989f5fa8670e1b`
  (= suma publicată de PyPI pentru acest fișier, `https://pypi.org/pypi/certifi/2026.10.19/json`);
- din ea, `certifi/cacert.pem` → aici, cu alt nume, neschimbat.

**Licența:** Mozilla Public License 2.0 (`License: MPL-2.0` în metadatele pachetului; fișierul de licență al pachetului:
„This Source Code Form is subject to the terms of the Mozilla Public License, v. 2.0. If a copy of the MPL was not
distributed with this file, You can obtain one at http://mozilla.org/MPL/2.0/.”). Proiectul: https://github.com/certifi/python-certifi.
Fișierul nu e text de antrenare și nu e examen: e o listă de chei publice, folosită doar la verificarea conexiunii.

**Suma:** `SHA256SUMS` (`50f79f98dac192b20dbf73f35c56f0b0c557ab267ff5199d1117cc1180b70785`). `aduce.py` o cere pe
linia de comandă (`--ca-sha256`) și refuză fișierul dacă nu se potrivește sau dacă are altceva decât certificate.

**Cum se verifică independent** (oriunde e `pip`): `pip download certifi==2026.10.19 --no-deps`, desfaci roata (e un
.zip) și compari suma lui `certifi/cacert.pem` cu cea de mai sus.

**Varianta mai strânsă** (dacă centrul o vrea): în loc de toată lista, doar lanțul exact al site-ului, scos pe TUF cu
`python aduce.py --dest <dosar> --lant` (o singură strângere de mână TLS, nicio cerere HTTP) → `LANT_R4.pem`
(câțiva kB), apoi folosit pe workstation la fel, cu `--ca-fisier LANT_R4.pem --ca-sha256 <suma lui>`.
