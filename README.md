# Power BI Model Performance Tuner

Audit Power BI semantic-model metadata—tables, columns, cardinality, relationships, and partitioning—for performance bottlenecks and receive a prioritised tuning plan with concrete remediation steps.

- **Full Package on Agensi ($15 one-time):** https://agensi.io/skills/power-bi-model-performance-tuner
- **Maintainer:** Vikram R · [GitHub](https://github.com/VIKRAM-1318) · [LinkedIn](https://www.linkedin.com/in/vikram1318)
- **License:** Commercial-Restricted Notice — see [LICENSE.md](LICENSE.md)

> **Showcase Repository:** This repository contains the architecture overview, fictional sample model metadata (`sample_data/sample_model_metadata.csv`), a local metadata schema validator (`scripts/validate_metadata_csv.py`), and verified sample output. The full skill package (`SKILL.md`, tuning pipeline, output validator, references, and templates) is distributed on Agensi.

---

## Project Overview

Power BI models degrade gradually as unused columns, high-cardinality text fields, bi-directional filters, and wide unpartitioned fact tables accumulate:

1. **High-cardinality text** (`Customer[Email]`, `Sales[SalespersonNotes]`) bloats VertiPaq dictionaries and slows grouping.
2. **Risky relationships** (`MANY_TO_MANY`, `BI_DIRECTIONAL_REL`) introduce ambiguous filter paths and expensive cross-table joins.
3. **Unused columns** consume memory and refresh duration without powering any visual.
4. **Wide, unpartitioned fact tables** force full-table scans and full dataset refreshes.

---

## Key Capabilities (Full Package)

- **7 Deterministic Metadata Checks:** `HIGH_CARDINALITY`, `MANY_TO_MANY`, `BI_DIRECTIONAL_REL`, `UNUSED_COLUMN`, `WIDE_FACT_TABLE`, `NEAR_UNIQUE_TEXT`, and `NO_PARTITIONING_HINT`.
- **Ranked Remediation Plan:** Findings ordered `High` → `Medium` → `Low` with actionable fixes and clean columns listed separately.
- **Local & Read-Only:** No `.pbix` binary parsing, no live Power BI service connection, no DAX execution, and no network egress.

---

## Architecture

```mermaid
flowchart LR
    A["model-metadata CSV"] --> B["validate_metadata_csv.py (Showcase Schema Check)"]
    B --> C["main_pipeline.py (Full Package: 7 Checks)"]
    C --> D["Prioritised Tuning Plan (Markdown + JSON)"]
    D --> E["validate_output.py (Schema, Order & Count Gate)"]
    E --> F["Tuning Plan + Fixes + Clean Columns"]
```

---

## Tuning Plan Dashboard Wireframe

```text
+----------------------------------------------------------------------------------+
| POWER BI MODEL PERFORMANCE TUNER          Model: US Retail Sample (5 Tables)     |
| Columns Audited: 14  |  With Findings: 5  |  High: 4  |  Medium: 3  |  Low: 2    |
+----------------------------------------------------------------------------------+
| Rank | Sev    | Target                  | Rule                 | Impact / Detail |
|------+--------+-------------------------+----------------------+-----------------|
|    1 | High   | Customer[Email]         | HIGH_CARDINALITY     | 96% unique/500K |
|    2 | High   | Sales[ProductID]        | MANY_TO_MANY         | Ambiguous join  |
|    3 | High   | Sales[SalespersonNotes] | HIGH_CARDINALITY     | 79% unique/2.4M |
|    4 | High   | Store[Region]           | BI_DIRECTIONAL_REL   | Expensive filter|
|    5 | Medium | Sales (whole table)     | WIDE_FACT_TABLE      | 6 cols x 2.4M   |
|    6 | Medium | Sales[SalespersonNotes] | UNUSED_COLUMN        | Drop unused col |
|    7 | Medium | Store[Region]           | UNUSED_COLUMN        | Drop unused col |
|    8 | Low    | Product[ProductName]    | NEAR_UNIQUE_TEXT     | 98% unique/1.2K |
|    9 | Low    | Sales (whole table)     | NO_PARTITIONING_HINT | 2.4M unpart.    |
+----------------------------------------------------------------------------------+
| Top Fix: Drop Sales[SalespersonNotes] (unused + 79% unique across 2.4M rows)     |
+----------------------------------------------------------------------------------+
```

---

## Repository Structure

```text
power-bi-model-performance-tuner/
├── README.md                              # Architecture, sample output, showcase guide
├── LICENSE.md                             # Commercial-Restricted Notice
├── .gitignore                             # Python, .pbix/.pbit, and editor ignores
├── scripts/
│   └── validate_metadata_csv.py           # Local CSV schema & consistency validator
├── sample_data/
│   └── sample_model_metadata.csv          # Fictional 5-table, 14-column retail model
└── tests/
    └── test_metadata_schema.py            # Automated schema validator tests (pytest)
```

---

## Setup & Usage

Requires **Python 3.9+** (standard library only for the schema validator; `pytest` for tests).

```powershell
git clone https://github.com/VIKRAM-1318/power-bi-model-performance-tuner.git
cd power-bi-model-performance-tuner
python scripts/validate_metadata_csv.py --input sample_data/sample_model_metadata.csv
```

---

## Testing & Verification

```powershell
python -m py_compile scripts/validate_metadata_csv.py tests/test_metadata_schema.py
python -m pytest -v
```

---

## Limits & Security

- Static metadata checks only—confirm structural changes with Performance Analyzer or VertiPaq Analyzer before modifying a production semantic model.
- Row counts and distinct counts are only as accurate as the exported metadata CSV.
- Never commit `.pbix` or `.pbit` files containing production data to version control.
