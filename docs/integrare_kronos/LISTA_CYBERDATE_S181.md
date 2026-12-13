# Lista exactă pentru centru: pachetul S181 și cele 3 texte de validare (S186, C-198 pasul 1.3)

Scris de executantul Kronos, 13 decembrie 2026, ~08:45. Doar citire și sume — **nimic copiat** pe `CYBERDATE`, pe stick
sau în hub (copierea = decizia DK a lui Adrian, prin centru). Sumele calculate cu
`lucru/cascada/S186_proba/sume.py` → `lucru/cascada/S186_proba/sume.json` (în `lucru/`, nu în Git).

## 1. Ce se copiază

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`.

| # | fișier | sursa în Windows | ținta | octeți | SHA-256 |
|---:|---|---|---|---:|---|
| 1 | `FORMAT.md` | `lucru\pachet_os\S181_R0_t152_s1163_start\FORMAT.md` | pe `CYBERDATE`, dosarul pachetului (locul îl spun OS-ul / centrul) | 1.262 | `4df1d0d9da5ec10d51bcb3d563f45426e7fa1101b50e9ae22e1db37ec4252a60` |
| 2 | `ferestre.bin` | `lucru\pachet_os\S181_R0_t152_s1163_start\ferestre.bin` | același dosar; e fișierul dat lui `--ferestre-pachet` | 7.872.429 | `8a8c493defed0c8b5990b005d8ef07ccdbfe14ea3aed016b4d834babc2ae7929` |
| 3 | `reteta.json` | `lucru\pachet_os\S181_R0_t152_s1163_start\reteta.json` | același dosar | 8.745 | `33930701b53d3723d2d0420f5dd582e9f08f6c3347bd8693f63e7e59f5acb8c1` |
| 4 | `start_f32.kgr` | `lucru\pachet_os\S181_R0_t152_s1163_start\start_f32.kgr` | același dosar; e fișierul dat lui `--start-pachet` | 392.361.568 | `e1207b7e65a5ee8e9b37c1ea0b2c61245bee51bde473323c000dff73f9e292bf` |
| 5 | `validare_curata.txt` (română — Wikipedia) | `date\ws\curat\wikipedia_ro\validare_curata.txt` | pe stick (locul îl spun OS-ul / centrul) — ce citește `run kronos --examen` | 4.856.684 | `24916dc66a4ecbe738b05fd04060c4f31f73eab80c623d734f56f7cb8bb71054` |
| 6 | `validare_curata.txt` (română — web) | `date\ws\curat\fineweb2_ro\validare_curata.txt` | pe stick (locul îl spun OS-ul / centrul) | 25.494.517 | `9c5e4d2f6a15a3f7239d1277045d338fa07481bae6ad0b90292e6d559e953dcf` |
| 7 | `validare_curata.txt` (română — cărți) | `date\ws\curat\wikisource_ro\validare_curata.txt` | pe stick (locul îl spun OS-ul / centrul) | 400.624 | `9eaef8570113f456b9a97470155bb2bc6a1a388967d237f3e30930c8927bc78f` |

Total: pachetul 400.244.004 octeți (+ `SHA256SUMS` de 317 octeți, sha `86750216…55ca`, care poate merge și el în dosar),
textele 30.751.825 octeți.

**Despre „ținta”:** în acest depozit nu e scrisă nicăieri o cale de pe `CYBERDATE` sau de pe stick, iar hub-ul (cu
`stare/cyber-universe.md`, P6-432 b, P6-435) nu e clonat pe workstation, deci nu l-am putut citi. N-am inventat căi:
**locul îl spun OS-ul / centrul**. Singurul lucru sigur: fișierele 1–4 stau împreună în același dosar (`SHA256SUMS`
le numește fără cale), iar cele trei texte au **același nume** (`validare_curata.txt`) — trebuie ținute în dosare
separate (de ex. păstrând `wikipedia_ro/`, `fineweb2_ro/`, `wikisource_ro/`) sau redenumite, altfel se suprascriu.

## 2. Verificarea făcută azi (pasul 1)

- `SHA256SUMS` din dosarul pachetului: **4/4 potrivite** cu fișierele de pe disc.
- Toate patru sunt **exact** sumele din `docs/integrare_kronos/PACHET_OS.md`, secțiunea S181 (`4df1d0d9…`, `8a8c493d…`,
  `33930701…`, `e1207b7e…`). Nicio nepotrivire.
- Cele trei texte au **exact** amprentele scrise în examenul de română (`module/examen_romana.py`, `AMPRENTE`) — deci
  sunt textele pe care s-a notat S181.

## 3. Cele 3 texte și cum se taie

Grupul se numește `romana_curat` (`unelte/examen_validari_ws.py`, `GRUPE`); nota lui, `bpb_romana_curat` =
`romana_bpb` din `module/examen_romana.py`. Textele vin din `unelte/validari_curate.py` (validările vechi fără textele
scurse în antrenare).

**Tăierea** (`unelte/validari_text.py`, `inceput_de_text(cale, 100_000)`): se deschide fișierul ca text UTF-8, se citesc
primele **100.001 caractere** (nu octeți); dacă fișierul e mai scurt, se ia tot; altfel se taie **înainte** de ultimul
separator `<|endoftext|>` aflat în primele 100.000 de caractere, dacă acel separator e după caracterul 50.000; altfel la
ultimul sfârșit de rând. Separatorul tăiat nu intră. La toate trei, tăierea a căzut pe un separator.

| nume în raport | fișier | caractere în fișier | tăiat: caractere | tăiat: octeți UTF-8 | SHA-256 al bucății tăiate |
|---|---|---:|---:|---:|---|
| `romana_wikipedia_curat` | `wikipedia_ro/validare_curata.txt` | 4.641.491 | 99.694 | 103.501 | `21b6681e7df86b4ea7bf61ef034081d73b76a2fcf0080793f0740c4195420179` |
| `romana_web_curat` | `fineweb2_ro/validare_curata.txt` | 24.500.846 | 96.532 | 98.395 | `1264ab18da51a014a86f2f54a7724eb29d96588a9e28564c8cc880d454502d33` |
| `romana_carti_curat` | `wikisource_ro/validare_curata.txt` | 370.117 | 74.448 | 80.259 | `9922ef8ea92486d677142ffa3e8191f1ca46eb80bf048b738442510d91504fdd` |

Cu sumele bucăților tăiate, OS-ul își poate verifica tăierea la octet (dacă iese altă sumă, tăierea diferă, nu modelul).
Octeții bucăților sunt exact cei din rezultatul S181 (`octeti_romana_*_curat`).

## 4. Notele de referință pentru 1.5 (din `lucru/laborator/S181_R0_t152_s1163/rezultat.json`, fără examen nou)

Rezultatul are pe fiecare text bpb și octeții; biții = bpb × octeți (calculați de mine, nu scriși acolo).

| text | biți | octeți | bpb |
|---|---:|---:|---:|
| `romana_wikipedia_curat` | 120.154,47 | 103.501 | 1,160902 |
| `romana_web_curat` | 142.318,97 | 98.395 | 1,446404 |
| `romana_carti_curat` | 116.763,39 | 80.259 | 1,454832 |
| **grupul `romana_curat`** (Σ biți ÷ Σ octeți) | **379.236,84** | **282.155** | **1,344073** |

Grupul recalculat (1,3440727…) e identic cu `romana_bpb` din rezultat (1,3440727174778866). Acestea sunt cifrele cu
care OS-ul trebuie să iasă „egal” pe același model (modelul de la sfârșitul S181, `lucru/laborator/S181_R0_t152_s1163/model.pt`
— **nu e în listă**: sarcina nu-l cere, iar un model din laborator nu pleacă fără decizia lui Adrian).

## 5. Comanda de verificare după copiere

Fișierul cu toate cele 7 sume: `docs/integrare_kronos/SHA256SUMS_S181_validare` (căile sunt cele din Windows, relative
la `C:\Kronos\cyberspace\`). În Windows (Git Bash), din `C:\Kronos\cyberspace`:

```
sha256sum -c docs/integrare_kronos/SHA256SUMS_S181_validare
```

Pe `CYBERDATE` / stick, după copiere, cu căile ajustate la locul ales:

```
cd <dosarul pachetului> && sha256sum -c SHA256SUMS          # 4 × OK
sha256sum <calea>/validare_curata.txt                       # câte una, de comparat cu rândurile 5–7 de mai sus
```

Toate 7 trebuie să dea OK / aceeași sumă; altfel copia nu e bună (nu se notează pe ea).
