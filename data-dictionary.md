# Data dictionary: data/uae-schedule.csv

| Column | Meaning |
|---|---|
| `hs8` | HS code at 8 digits (HS 2022), as in the UAE tariff on 1 January 2024. Keep it as text: codes can start with 0 |
| `level` | Number of dashes printed before the description, 0 to 4: its depth in the tariff's hierarchy |
| `description` | Description as printed, without the leading dashes. Parent headings are not printed in the annex, so read "Other" with its HS code |
| `base_rate` | `0%`, `5%`, `10%` or `100%`, or the words `Special Goods` or `PROHIBITED` as printed |
| `category` | `E(0)`, `E(3)`, `TR`, `SG` or `PG`, defined in Annex 2-A, Additional Notes, paragraph 2 |
| `end_treatment` | What that category ends at |
| `end_date` | When it reaches that, ISO date. Empty for special and prohibited goods |
| `annex_2a_note` | Sub-paragraph of the Additional Notes that sets the rule |
| `source_doc` | Source PDF file name |
| `page` | Page of the PDF, counted from its first page |
