# New Zealand and UAE CEPA: tariff commitments, line by line

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25552487.svg)](https://doi.org/10.5281/zenodo.25552487)

Every tariff commitment in the New Zealand and United Arab Emirates Comprehensive Economic Partnership Agreement (in force 28 August 2025), read from the official annex and put in one table.

- **The UAE's schedule:** 7,908 tariff lines at HS 8 digits, each with its base rate, category, what it ends at and when.
- **New Zealand's schedule:** one sentence. Annex 2A-a eliminates all customs duties on originating UAE goods at entry into force, so there is no line-by-line table to publish.

Compiled by Anil Yadav and RAOSCAFF from the agreement text published by the New Zealand Ministry of Foreign Affairs and Trade.

## What the UAE's schedule says, in one table

| Category | Outcome for originating New Zealand goods | Tariff lines |
|---|---|---|
| E(0) | Duty free on entry into force, 28 August 2025 (897 of these already had a 0% base rate) | 7,743 |
| E(3) | Duty free from 1 January 2027 (poultry meat and offal) | 19 |
| TR | Reduced by 10% from the base rate on entry into force (sparkling wine, and wine in containers of 2 L or less) | 2 |
| SG | Special goods: duty not eliminated (mainly tobacco, pork products and alcohol) | 109 |
| PG | Prohibited goods: duty not eliminated | 35 |

## Files

| File | What it holds |
|---|---|
| `data/uae-schedule.csv` | The UAE's commitments, one row per tariff line |
| `data-dictionary.md` | Every column, its meaning and allowed values |
| `sources.csv` | The official PDF, its URL, licence and checksum |
| `scripts/download.sh` | Fetches the PDF from MFAT and checks its checksum |
| `scripts/build.py` | Rebuilds the CSV: `uv run --with-requirements requirements.txt scripts/build.py` |
| `scripts/validate.py` | Fails on any row that breaks the contract |
| `scripts/crosscheck.py` | Compares every row with a second reading of the PDF (needs `pdftotext`) |
| `scripts/prove_checks.py` | Breaks the data on purpose and requires the validator to fail |
| `MUTATION-LOG.txt` | The output of that proof |

## How it is checked

- **Two independent readings.** The build reads the ruled table cells. `crosscheck.py` reads the page text with a different tool. All 7,908 HS codes, base rates and categories match in order, page by page, and all 41,298 description words match across the schedule.
- **A validator** checks the line count, code format and order, chapter coverage, that each category carries the outcome and date Annex 2-A gives it, and that the source PDF is unchanged.
- **Each validator check is proven** by breaking the data on purpose and confirming it fails (`MUTATION-LOG.txt`).

## Limits

- This is the agreement's schedule, not the UAE's current applied tariff. Check the applied rate before a shipment.
- Goods must meet the agreement's rules of origin to get these rates.
- Base rates are the UAE's applied MFN rates as of 1 January 2024. Most special goods, and all prohibited goods, are printed in words instead of a rate, and are kept that way.
- Excise taxes, permits and import bans sit outside this schedule.
- Descriptions are as printed, including the source's own spelling. One chemical formula (H3BO3, line 25280000) is restored where its subscripts were misplaced in extraction.

## How to cite

Yadav, Anil and RAOSCAFF (2026). *New Zealand and UAE CEPA: tariff commitments, line by line*, version 1.0. RAOSCAFF. https://doi.org/10.5281/zenodo.25552487

## Licence

The compilation is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Reuse it freely with credit to Anil Yadav and RAOSCAFF. A link to https://raoscaff.com/trade/new-zealand-uae is appreciated.

The source annex is Crown copyright, licensed by MFAT under CC BY 4.0. Attribute it to the Crown, as the Ministry's copyright page asks.

See also: [New Zealand and UAE Corridor Brief](https://raoscaff.com/trade/new-zealand-uae?src=gh-data-nz-uae-cepa-tariff) · [India and New Zealand FTA tariff dataset](https://github.com/raoscaff-png/india-nz-fta-tariff) · [RAOSCAFF](https://raoscaff.com?src=gh-data-nz-uae-cepa-tariff)
