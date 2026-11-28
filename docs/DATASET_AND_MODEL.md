# Dataset & Model Learning

**Project:** Personal Expense Tracker with Data Visualization  
**Author:** Akash Das  
**Status:** Phase 3 Complete - Raw dataset acquired & standardized CSV created (Phase 5 cleaning pending).

## 1. Dataset Attribution & Source

- **Name:** MoneyData – Bank Transactions Dataset
- **Source:** [Mendeley Data](https://data.mendeley.com/datasets/dnxtg6n4rv/1)
- **DOI:** `10.17632/dnxtg6n4rv.1`
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Contributors:** Robert Laramee (Mendeley Data); MoneyVis paper authors: Elif E. Firat, Dharmateja Vytia, Navya Vasudeva, Zhuoqun Jiang, Robert S. Laramee (*MoneyVis: Open Bank Transaction Data for Visualization and Beyond*, EuroVis Short Papers 2023, `https://doi.org/10.2312/evs.20231052`).

## 2. Original Workbook Details (`data/raw/`)

- **Filename:** `data/raw/laramee26openBankTransactionData.xlsx` (excluded from Git via `.gitignore`)
- **Size:** 507,389 bytes
- **SHA-256:** `716eaf9ad4a3cf60dc9c9c8a20ed9a917c545a1b5f139f40ed91d2104faa3ff7`
- **Worksheets:**
  1. `Anonymized Original with Catego` - **6,567 rows × 10 columns** (primary transaction ledger)
  2. `Description of Categories` - **47 rows × 2 columns** (citation header + category descriptions)

### Observed Source Schema (`Anonymized Original with Catego`)

| Source Column | Pandas Dtype | Null Count | Notes |
| :--- | :--- | ---: | :--- |
| `Transaction Number` | `int64` | 0 | Sequential transaction ID |
| `Transaction Date` | `object` | 0 | Mixed `DD/MM/YYYY` strings (3,751 cells, `General` format) and Excel-parsed `datetime` cells (2,816 cells, `mm/dd/yyyy` / `m/d/yyyy` format where month & day <= 12) |
| `Transaction Type` | `str` | 61 | 13 unique bank codes (`BP`, `DEB`, `FPO`, `FPI`, `DD`, `CPT`, `BGC`, `DEP`, `PAY`, `SO`, etc.) |
| `Transaction Description` | `object` | 0 | 908 unique merchant/transaction descriptions |
| `Debit Amount` | `float64` | 445 | Non-null for 6,122 debit transactions |
| `Credit Amount` | `float64` | 6,122 | Non-null for 445 credit transactions |
| `Balance` | `float64` | 0 | Account balance after transaction |
| `Category` | `str` | 24 | 30 unique categories |
| `Location City` | `str` | 672 | 58 unique cities (mixed casing observed, e.g., `Nottingham`, `nottingham`) |
| `Location Country` | `str` | 686 | 16 unique countries (`UK`, `Italy`, `USA`, etc.) |

- **Exact Duplicate Rows:** `0`
- **Currency Verification:** No explicit `Currency` column exists in the workbook, and all 24,942 monetary cells (`Debit Amount`, `Credit Amount`, `Balance`) use Excel's `General` number format with no currency symbol. While `NON-GBP PURCH FEE` descriptions and UK locations strongly suggest GBP, currency is **not explicitly confirmed** in the workbook metadata. All amounts are preserved unmodified, and **neutral monetary labels (without a currency symbol)** should be used unless currency is explicitly verified.

## 3. Standardized Processed CSV (`data/processed/moneydata_transactions.csv`)

- **Shape:** 6,567 rows × 11 columns (UTF-8 encoded)
- **Source-to-Processed Field Mapping:**

| Source Column | Standardized Column | Transformation Applied (Phase 3) |
| :--- | :--- | :--- |
| `Transaction Number` | `transaction_number` | Renamed to `snake_case` |
| `Transaction Date` | `transaction_date` | Renamed to `snake_case`; raw representation preserved (date normalization deferred to Phase 5) |
| `Transaction Type` | `transaction_type` | Renamed to `snake_case` |
| `Transaction Description` | `transaction_description` | Renamed to `snake_case` |
| `Debit Amount` | `debit_amount` | Renamed to `snake_case` |
| `Credit Amount` | `credit_amount` | Renamed to `snake_case` |
| `Balance` | `balance` | Renamed to `snake_case` |
| `Category` | `category` | Renamed to `snake_case` |
| `Location City` | `location_city` | Renamed to `snake_case` |
| `Location Country` | `location_country` | Renamed to `snake_case` |
| *(Derived)* | `transaction_direction` | Derived directly from non-null `debit_amount` (`debit`: 6,122) vs. `credit_amount` (`credit`: 445); verified 0 rows have both or neither |

## 4. Transformation & Cleaning Summary (Phase 5)

- **Cleaned Output:** `data/processed/moneydata_transactions_cleaned.csv` (6,567 rows x 13 columns spanning `85` consecutive months from `2015-07` through `2022-07`; `6,122` debit transactions and `445` credit transactions; Phase 3 `moneydata_transactions.csv` remains unmodified).
- **Date Normalization (Anchor-Based):**
  - Unambiguous `DD/MM/YYYY` strings (`3,751`) and same-day/month dates (`195`) were preserved as `valid_as_is` (`3,946` total) and formatted to ISO `YYYY-MM-DD`.
  - Excel-parsed `YYYY-MM-DD 00:00:00` cells (`2,621` where `month != day`) were corrected to `DD/MM/YYYY` (`corrected_with_evidence`) **only** because surrounding unambiguous `DD/MM/YYYY` anchors proved the swapped date fits `[next_anchor, prev_anchor]` while the literal date does not. `0` rows remained `ambiguous_unresolved` or `invalid_or_missing`.
- **Missing Values:** Retained as `NaN` without fabrication (`transaction_type`: 61 interest postings; `category`: 24; `location_city`: 672; `location_country`: 686; `debit_amount`: 445; `credit_amount`: 6,122).
- **Text Standardization:** Trimmed whitespace (`category` 30 -> 29 distinct) and normalized exact case-variant city names (`location_city` 58 -> 54 distinct, e.g., `nottingham` -> `Nottingham`, `swansea` -> `Swansea`) without merging distinct cities.
- **Financial Integrity:** `debit_amount` sum (`511,178.92`), `credit_amount` sum (`503,203.29`), `balance`, and `transaction_number` (`1..6567`) are 100% preserved. Currency remains unconfirmed in workbook metadata.
- **Licensing Separation:** The CC BY 4.0 license applies strictly to the MoneyData dataset; the enhanced project's software license remains pending owner selection (see [LICENSE_SELECTION_PENDING.md](./LICENSE_SELECTION_PENDING.md)).

## 5. Model & Learning Pipeline

*(No ML/predictive model has been implemented yet; analytical aggregations and pattern interpretation will be documented in Phases 6–11.)*
