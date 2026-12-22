# Lista exactă pentru centru: pachetul K-C1 (S219, pentru S218 — prima antrenare de conversație în OS)

Scris de executantul Kronos, 22 decembrie 2026, 18:00. Doar sume — **nimic copiat** pe `CYBERDATE`, pe stick sau în hub:
copierea o face centrul. Sumele sunt calculate din nou după scriere (`unelte/pachet_os_amestec.py verifica`).

Sursa: workstation-ul Windows, rădăcina `C:\Kronos\cyberspace\`. Ținta: dosare NOI pe `CYBERDATE` (locul îl spun OS-ul /
centrul), nu peste cele vechi.

## 1. `lucru\pachet_os\S218_kc1_t304\` (tot dosarul, nou)

| # | fișier | octeți | SHA-256 |
|---:|---|---:|---|
| 1 | `FORMAT.md` | 1.320 | `e0a4ecd228502baed39847f6beaed8dbdb9314e19d6a0c58b297ac84eaf8e224` |
| 2 | `SHA256SUMS` | 395 | (lista celor 5 de aici) |
| 3 | `ferestre.bin` | 36.720.108 | `db77b0f5050decd910f0eb1232ce2177b9bb3dd90166d3949ccf61faa9157a02` |
| 4 | `index.json` | 7.652 | `fb5501ecbe5f459ee9fa15edd1b21c098ac8f7dbfb2875e253eb8bd22533ef25` |
| 5 | `reteta.json` | 10.472 | `8541adb8ca6c2f22c62b1f71a051cd337ff6a2df8453e64d926ea07e4a453188` |
| 6 | `start_f32.kgr` | 392.361.792 | `c014a83e623b1a9064b36d7488c8998ce8a762995bdf5a7bc16e6c13c484c31e` |

`start_f32.kgr` e exact `model_513_pas_117156.kgr` (S214) — dacă e deja pe `CYBERDATE`, centrul poate folosi copia de acolo,
cu aceeași sumă.

## 2. Șirul unic `lucru\bucati\w2conv_kc1_be12\`

**Doar două fișiere noi:**

| # | fișier | octeți | SHA-256 |
|---:|---|---:|---|
| 1 | `bucata_00027.bin` | 17.827.702 | `6ff1b2c7f86da784141b4047b54f6237195b27fc1b3962a826933f38c6b11023` |
| 2 | `index.json` | 7.652 | `fb5501ecbe5f459ee9fa15edd1b21c098ac8f7dbfb2875e253eb8bd22533ef25` |

- `bucata_00000.bin` … `bucata_00026.bin` sunt **aceleași fișiere** (aceleași nume, octeți și sume) ca în
  `lucru\bucati\w2_amestec_be12\`, deja pe `CYBERDATE` de la 1.9 (sumele: `reteta.json` din `S174_A_t304_s1163_lung`,
  `date.bucati`). Nu trebuie copiate din nou; în dosarul OS al șirului unic trebuie doar să stea lângă `bucata_00027.bin`
  și noul `index.json` (de exemplu copiate / legate din dosarul W2 de pe `CYBERDATE`).
- `bucata_00027.bin` = `bucata_00000.bin` din `conv_ec1_be12` (S217, listat în `LISTA_CYBERDATE_S217.md`), doar cu alt nume.
  Dacă e deja copiat, centrul îl poate redenumi / lega în loc să-l copieze din nou.
- **NU** pune noul `index.json` peste cel din dosarul W2 vechi: cel vechi (`792e69dd…be29`) rămâne pentru pachetele 1.9.

## Verificarea după copiere

În dosarul șirului unic: 28 de bucăți, simbolurile totale **1.350.104.642**, `sha256_tot` (toate bucățile la rând)
`79ee50f0a294f52424d435e4b39a716126df6a296e0de97760eb9513a68dfec5`. În dosarul pachetului: `sha256sum -c SHA256SUMS`.
