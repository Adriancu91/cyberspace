# Manifestul surselor de date (W2, `date/ws/brut/surse.json`)

Scris de executant la S226 (24 dec 2026), răspuns la Î12 din `echipa-25/e25-pachete/LANT-DATE.md` §5. Copiat **doar** din `date/ws/brut/surse.json` (SHA-256 `22870124af2d0567cd00ead1f209b1d83d88be0d84a208503ab1a7f21a0c95c0`, 11268 octeți, 11 surse); fișierele de date nu sunt în Git. Nimic scos: în fișier nu sunt chei, căi personale sau adrese private (doar adrese publice Hugging Face / OPUS). Câmpul `obligatii` de la The Stack spune că termenii setului (cu acces condiționat) au fost acceptați de Adrian pe contul lui; numele contului nu e în fișier și nu e scris aici.

Ce NU e în acest fișier (deci nici aici): TinyStories, numerele generate, conversația (EC-1) — ele au manifestele lor (de ex. `docs/conversatie/ec1/MANIFEST.json`, `lucru/conversatie_ec1_os/curatare.json`).

| sursa | de unde | revizia | octeți | licența | descărcat |
|---|---|---|---|---|---|
| `wikipedia_ro` | https://huggingface.co/datasets/wikimedia/wikipedia | `b04c8d1ceb2f5cd4588862100d08de323dccfbaa` | 466,937,380 | cc-by-sa-3.0, gfdl | 2026-10-12T12:20:07 |
| `wikisource_ro` | https://huggingface.co/datasets/wikimedia/wikisource | `f31a033f5f3d2107b3e864e578710df104a00baa` | 81,375,524 | cc-by-sa-3.0, gfdl | 2026-10-12T12:20:07 |
| `tatoeba_en_ro` | https://object.pouta.csc.fi/OPUS-Tatoeba/v2023-04-12/moses/en-ro.txt.zip | `— (adresă cu versiune)` | 551,107 | cc-by-2.0-fr | 2026-10-12T12:20:32 |
| `europarl_en_ro` | https://object.pouta.csc.fi/OPUS-Europarl/v8/moses/en-ro.txt.zip | `— (adresă cu versiune)` | 39,495,951 | fara-licenta-formala | 2026-10-12T12:20:33 |
| `cod_instruct` | https://huggingface.co/datasets/bigcode/self-oss-instruct-sc2-exec-filter-50k | `356bb069eee815daa6e23e9a282eeefe1490ad44` | 90,128,158 | odc-by | 2026-10-12T12:20:32 |
| `fabule_ro` | https://huggingface.co/datasets/klusai/ds-tf3-ro-3m | `16f01891f8c7ada6b58edbcc62ebee78accb30aa` | 1,489,809,904 | apache-2.0 | 2026-10-12T12:20:32 |
| `fineweb2_ro` | https://huggingface.co/datasets/HuggingFaceFW/fineweb-2 | `af9c13333eb981300149d5ca60a8e9d659b276b9` | 4,845,242,371 | odc-by | 2026-10-12T12:20:26 |
| `cod_stack_smol` | https://huggingface.co/datasets/bigcode/the-stack-smol | `4a6938ce94446f324c6629e7de00ac591710044b` | 86,969,704 | pe-fisier | 2026-10-12T17:36:19 |
| `cod_stack_dedup` | https://huggingface.co/datasets/bigcode/the-stack-dedup | `17cad72c886a2858e08d4c349a00d6466f54df63` | 598,501,259 | pe-fisier | 2026-10-12T17:37:30 |
| `oasst2` | https://huggingface.co/datasets/OpenAssistant/oasst2 | `179dd21fc55192153d94adb0e0ce8f69e222bf75` | 54,301,900 | apache-2.0 | 2026-11-17T09:38:06 |
| `fineweb2_ro_s119` | https://huggingface.co/datasets/HuggingFaceFW/fineweb-2 | `af9c13333eb981300149d5ca60a8e9d659b276b9` | 9,689,612,964 | odc-by | 2026-11-17T09:54:43 |

## `wikipedia_ro`

- ce e: Wikipedia în română, copia din 1 noiembrie 2023, curățată de Wikimedia
- de unde: https://huggingface.co/datasets/wikimedia/wikipedia
- revizia: `b04c8d1ceb2f5cd4588862100d08de323dccfbaa`
- licența: cc-by-sa-3.0, gfdl (pe fișa setului: cc-by-sa-3.0, gfdl)
- obligații: atribuire; ce redistribuim din ea rămâne sub aceeași licență (CC BY-SA)
- mărimea: 466,937,380 octeți; verificat 2026-10-12T12:20:05, descărcat 2026-10-12T12:20:07

| fișier | octeți | SHA-256 |
|---|---|---|
| `wikipedia_ro/20231101.ro/train-00000-of-00002.parquet` | 272,311,539 | `3caae45c692dfa9b205225d2700ab756922700e522c9824aefeb43a075ce653a` |
| `wikipedia_ro/20231101.ro/train-00001-of-00002.parquet` | 194,625,841 | `c8ee8de1caeac0abd6895db203c740fec4e699f54a3734239a4ec23bceaad565` |

## `wikisource_ro`

- ce e: Wikisource în română, copia din 1 decembrie 2023, curățată de Wikimedia
- de unde: https://huggingface.co/datasets/wikimedia/wikisource
- revizia: `f31a033f5f3d2107b3e864e578710df104a00baa`
- licența: cc-by-sa-3.0, gfdl (pe fișa setului: cc-by-sa-3.0, gfdl)
- obligații: atribuire; aceeași licență la redistribuire; operele sunt mai ales în domeniul public
- mărimea: 81,375,524 octeți; verificat 2026-10-12T12:20:07, descărcat 2026-10-12T12:20:07

| fișier | octeți | SHA-256 |
|---|---|---|
| `wikisource_ro/20231201.ro/train-00000-of-00001.parquet` | 81,375,524 | `eb52fd71543a52bd0f90f2be18354ae09f8cef441e6d9affb5dc75127d693a40` |

## `tatoeba_en_ro`

- ce e: Tatoeba engleză–română, prin OPUS (versiunea 2023-04-12)
- de unde: https://object.pouta.csc.fi/OPUS-Tatoeba/v2023-04-12/moses/en-ro.txt.zip
- revizia: `— (adresa conține versiunea)`
- licența: cc-by-2.0-fr; termenii: https://tatoeba.org/en/terms_of_use
- obligații: atribuire (tatoeba.org)
- mărimea: 551,107 octeți; verificat 2026-10-12T12:20:32, descărcat 2026-10-12T12:20:32

| fișier | octeți | SHA-256 |
|---|---|---|
| `tatoeba_en_ro/en-ro.txt.zip` | 551,107 | `41af9ea7e9aac93d7b341ffe46e2aa342eb9abc7992d4a006f8176bd379c3dba` |

## `europarl_en_ro`

- ce e: Europarl v8 engleză–română, prin OPUS
- de unde: https://object.pouta.csc.fi/OPUS-Europarl/v8/moses/en-ro.txt.zip
- revizia: `— (adresa conține versiunea)`
- licența: fara-licenta-formala; termenii: https://www.statmt.org/europarl/
- obligații: sursa se menționează (Parlamentul European permite reutilizarea)
- mărimea: 39,495,951 octeți; verificat 2026-10-12T12:20:32, descărcat 2026-10-12T12:20:33

| fișier | octeți | SHA-256 |
|---|---|---|
| `europarl_en_ro/en-ro.txt.zip` | 39,495,951 | `6fcad948c6f5952a36bc6550fd9918f7ff450bfee9bea08943d18a20ffa60cea` |

## `cod_instruct`

- ce e: self-oss-instruct-sc2-exec-filter-50k: 50.000 de perechi sarcină–cod Python, verificate prin rulare
- de unde: https://huggingface.co/datasets/bigcode/self-oss-instruct-sc2-exec-filter-50k
- revizia: `356bb069eee815daa6e23e9a282eeefe1490ad44`
- licența: odc-by (pe fișa setului: odc-by)
- obligații: atribuire
- mărimea: 90,128,158 octeți; verificat 2026-10-12T12:20:32, descărcat 2026-10-12T12:20:32

| fișier | octeți | SHA-256 |
|---|---|---|
| `cod_instruct/data/train-00000-of-00001.parquet` | 90,128,158 | `7bd6092e9940aedebe31f7049c460ba1549a920de5cb4b9bb36b0093cd51fc93` |

## `fabule_ro`

- ce e: ds-tf3-ro-3m: 3 milioane de fabule în română, generate de alt model
- de unde: https://huggingface.co/datasets/klusai/ds-tf3-ro-3m
- revizia: `16f01891f8c7ada6b58edbcc62ebee78accb30aa`
- licența: apache-2.0 (pe fișa setului: apache-2.0)
- obligații: atribuire; dacă modelul se publică vreodată, se reverifică termenii modelului care le-a generat
- mărimea: 1,489,809,904 octeți; verificat 2026-10-12T12:20:26, descărcat 2026-10-12T12:20:32

| fișier | octeți | SHA-256 |
|---|---|---|
| `fabule_ro/data/train-00000-of-00010.parquet` | 148,983,481 | `6a81171d4217fc7bab18a6bb9ae54963c840394d3d0e342dce697a6cc275b977` |
| `fabule_ro/data/train-00001-of-00010.parquet` | 149,003,301 | `e06f169e3278bda7d3eba8c9973960cddae1613119bf9d51c36b54006ebd243c` |
| `fabule_ro/data/train-00002-of-00010.parquet` | 148,994,572 | `7194f6a158e8d15afe68df8ba8a232dba7d2d8ff88e6563796f003597472c884` |
| `fabule_ro/data/train-00003-of-00010.parquet` | 149,018,336 | `d4f523f1b695bf2a935d8acb82554d5dd3a9131d6c94e9929b06c7b101f6dba3` |
| `fabule_ro/data/train-00004-of-00010.parquet` | 149,008,853 | `97dd86a87b3ed90bf00da355ce335bdb5d4e78ee0c48744b668bde9b56ba549b` |
| `fabule_ro/data/train-00005-of-00010.parquet` | 148,921,289 | `7eac34ac7e88b9b149b6daf4bd347fda80bd814b9c23282ac01bd3ba7fedfa67` |
| `fabule_ro/data/train-00006-of-00010.parquet` | 148,953,114 | `e4fa881b89c98e68e1a361b0d49df4235ec036cdeb66aaa9f53314520600296a` |
| `fabule_ro/data/train-00007-of-00010.parquet` | 149,008,458 | `abc048ab6ce4c4508e8ee47a3c60e70c9323a5bd163acfe7c7d40513259aa890` |
| `fabule_ro/data/train-00008-of-00010.parquet` | 148,987,350 | `5441b0047443beda81c55ed06a1f5e4b27c142343d733e4558cf35beb332b2cb` |
| `fabule_ro/data/train-00009-of-00010.parquet` | 148,931,150 | `3ed8dcdb80dec10aca5199a454acb7004b9f5db39232fa03fcaf0d74acb5adde` |

## `fineweb2_ro`

- ce e: FineWeb-2, ron_Latn: un fișier din 20 (din el se taie o felie de 3 GB de text)
- de unde: https://huggingface.co/datasets/HuggingFaceFW/fineweb-2
- revizia: `af9c13333eb981300149d5ca60a8e9d659b276b9`
- licența: odc-by (pe fișa setului: odc-by)
- obligații: atribuire; textele rămân ale site-urilor de unde au fost luate (termenii Common Crawl)
- mărimea: 4,845,242,371 octeți; verificat 2026-10-12T12:20:07, descărcat 2026-10-12T12:20:26

| fișier | octeți | SHA-256 |
|---|---|---|
| `fineweb2_ro/data/ron_Latn/train/000_00000.parquet` | 4,845,242,371 | `fc26165cfa257590291823dd21edec873e77a189d14bee5348732553f98703b8` |

## `cod_stack_smol`

- ce e: The Stack smol, Python: 10.000 de fișiere de cod, fiecare cu licența lui
- de unde: https://huggingface.co/datasets/bigcode/the-stack-smol
- revizia: `4a6938ce94446f324c6629e7de00ac591710044b`
- licența: pe-fisier (pe fișa setului: None)
- obligații: termenii The Stack, acceptați de Adrian cu contul lui; se păstrează doar fișierele cu licențe permisive, cu atribuirea lor (depozit, cale, licență)
- mărimea: 86,969,704 octeți; verificat 2026-10-12T17:36:12, descărcat 2026-10-12T17:36:19

| fișier | octeți | SHA-256 |
|---|---|---|
| `cod_stack_smol/data/python/data.json` | 86,969,704 | `9c40af895077d72688e050ef9dac823f729fd7c3bc6240d615e6d88e24054d12` |

## `cod_stack_dedup`

- ce e: The Stack dedup, Python: 3 fișiere din 144 (din ele se taie o felie de cod curat)
- de unde: https://huggingface.co/datasets/bigcode/the-stack-dedup
- revizia: `17cad72c886a2858e08d4c349a00d6466f54df63`
- licența: pe-fisier (pe fișa setului: other)
- obligații: termenii The Stack, acceptați de Adrian cu contul lui; se păstrează doar fișierele cu licențe permisive, cu atribuirea lor (depozit, cale, licență)
- mărimea: 598,501,259 octeți; verificat 2026-10-12T17:36:19, descărcat 2026-10-12T17:37:30

| fișier | octeți | SHA-256 |
|---|---|---|
| `cod_stack_dedup/data/python/data-00000-of-00144.parquet` | 205,202,500 | `e505976824a91a4bb92b8218d51b6098b4225841e3ac60ba0c4ba8c3e1c0f529` |
| `cod_stack_dedup/data/python/data-00001-of-00144.parquet` | 194,995,315 | `729ebaf9f4399380ad2696da2fc7f7e23bb09a70d42878979ef3b961b004e1f3` |
| `cod_stack_dedup/data/python/data-00002-of-00144.parquet` | 198,303,444 | `3a647e9d6b37934b2839be7f5d1e71411fa63a431683b5c6adf14e1c12d17c7e` |

## `oasst2`

- ce e: OpenAssistant oasst2: mesajele verificate de oameni (ready), din care se păstrează doar lang = ro
- de unde: https://huggingface.co/datasets/OpenAssistant/oasst2
- revizia: `179dd21fc55192153d94adb0e0ce8f69e222bf75`
- licența: apache-2.0 (pe fișa setului: apache-2.0)
- obligații: atribuire (OpenAssistant, Apache-2.0)
- mărimea: 54,301,900 octeți; verificat 2026-11-17T09:37:57, descărcat 2026-11-17T09:38:06

| fișier | octeți | SHA-256 |
|---|---|---|
| `oasst2/2023-11-05_oasst2_ready.messages.jsonl.gz` | 54,301,900 | `a9f240c4c77aa1378364f70d37e753c07ba284e247b019d700e1947a0e5da751` |

## `fineweb2_ro_s119`

- ce e: FineWeb-2, ron_Latn: încă 2 fișiere din 20 (S119), altele decât cel din fineweb2_ro
- de unde: https://huggingface.co/datasets/HuggingFaceFW/fineweb-2
- revizia: `af9c13333eb981300149d5ca60a8e9d659b276b9`
- licența: odc-by (pe fișa setului: odc-by)
- obligații: atribuire; textele rămân ale site-urilor de unde au fost luate (termenii Common Crawl)
- mărimea: 9,689,612,964 octeți; verificat 2026-11-17T09:38:06, descărcat 2026-11-17T09:54:43

| fișier | octeți | SHA-256 |
|---|---|---|
| `fineweb2_ro_s119/data/ron_Latn/train/000_00001.parquet` | 4,844,966,021 | `48db7d1890a389dac7ca6828537ba7b5a750b09ab4563716628c77132ac9d970` |
| `fineweb2_ro_s119/data/ron_Latn/train/000_00002.parquet` | 4,844,646,943 | `4586628847a1e4dc7ee511e718a87ff1f780b59867a0d97ef266992d4883ec36` |
