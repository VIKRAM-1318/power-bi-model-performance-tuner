# Power BI Model Performance Tuner

**Paid skill — $15 one-time** · by Vikram R · [Agensi](https://agensi.io/skills/power-bi-model-performance-tuner) · [Agensi creator profile](https://www.agensi.io/creators/agensi-io-creators-vikram-r) · [LinkedIn](https://www.linkedin.com/in/vikram1318) · [GitHub](https://github.com/VIKRAM-1318)

Audit your Power BI *model* — tables, columns, cardinality, relationships — for performance risks, and get a prioritised tuning plan where every finding has a concrete fix and an estimated impact.

> **Get the full skill on Agensi:** https://agensi.io/skills/power-bi-model-performance-tuner
>
> This repo is a showcase only: architecture, sample input, and the verified sample output. The full skill package (SKILL.md, scripts, references, templates) is sold on Agensi.

## The problem

Power BI models grow one column at a time, and four failure modes keep showing up:

1. **High-cardinality text** — a near-unique text column (email, free-text notes) forces a huge dictionary, slow compression, and slow grouping.
2. **Bad relationships** — many-to-many and bi-directional relationships create ambiguous filter paths and expensive joins.
3. **Unused columns** — a column nobody uses still costs storage and refresh time on every row.
4. **Wide, unpartitioned fact tables** — every query scans a wide table, and every refresh is a full refresh.

Each one is cheap to fix once found and expensive to debug in a meeting. This skill finds them before the meeting — and tells you which fix to do first.

## Architecture

Script-first, stdlib-only, no Power BI connection:

```text
model-metadata CSV ──▶ main_pipeline.py ──▶ prioritised tuning plan (Markdown + JSON)
                                                   │
                                                   ▼
                                             validate_output.py
                                             (schema · ranked order · counts)
                                                   │
                                                   ▼
                                             tuning plan + fixes + clean columns
```

- `scripts/main_pipeline.py` — seven deterministic checks; CLI with `--input`, `--output`, `--json`.
- `scripts/validate_output.py` — gates the report; must print `Validation passed: 0 errors` before delivery.
- Seven checks: `HIGH_CARDINALITY`, `MANY_TO_MANY`, `BI_DIRECTIONAL_REL`, `UNUSED_COLUMN`, `WIDE_FACT_TABLE`, `NEAR_UNIQUE_TEXT`, `NO_PARTITIONING_HINT`.
- No model metadata leaves your machine. No credentials. No .pbix parsing. No DAX execution. No `eval`/`exec` on untrusted input.

## How this differs from the DAX Measure Audit

The free Power BI DAX Measure Audit reads DAX *text* and flags slow iterators, wrong totals, and missing filters. This skill reads model *metadata* and flags the shape of the model itself — cardinality, relationships, unused columns, table width. Use both: fix the model first, then the measures.

## Verified sample output

Real dry run on the fictional US retail sample model (5 tables, 14 columns, 2.4M-row Sales fact), 2026-11-30:

```text
Tables audited: 5
Columns audited: 14
Columns with findings: 5
Total findings: 9
High: 4 | Medium: 3 | Low: 2
1. [High] Customer[Email] — HIGH_CARDINALITY (96% unique: 480,000 distinct in 500,000 rows)
2. [High] Sales[ProductID] — MANY_TO_MANY (Relationships)
3. [High] Sales[SalespersonNotes] — HIGH_CARDINALITY (79% unique: 1,900,000 distinct in 2,400,000 rows)
4. [High] Store[Region] — BI_DIRECTIONAL_REL (Relationships)
5. [Medium] Sales (whole table) — WIDE_FACT_TABLE (6 columns across 2,400,000 rows)
6. [Medium] Sales[SalespersonNotes] — UNUSED_COLUMN (unused, still costs 2,400,000 rows)
7. [Medium] Store[Region] — UNUSED_COLUMN (unused)
8. [Low] Product[ProductName] — NEAR_UNIQUE_TEXT (98% unique in a small table)
9. [Low] Sales (whole table) — NO_PARTITIONING_HINT (2,400,000 rows, no partitioning hint)
```

Top fix: `Sales[SalespersonNotes]` is unused *and* 79% unique across 2.4M rows — delete it and the model gets smaller, refresh gets shorter, and no visual changes at all, because nothing references it. Validator result: `Validation passed: 0 errors`. Clean columns: Sales[OrderLineID], Sales[OrderDate], Sales[CustomerID], Sales[SalesAmount], Customer[CustomerID], Customer[Segment], Product[ProductID], Date[Date], Store[StoreID].

## What's in the full skill

```text
├── SKILL.md                        # Gated multi-stage workflow, [ASSUMPTION] discipline
├── README.md
├── CHANGELOG.md
├── LICENSE                         # Commercial-Restricted Notice
├── requirements.txt                # Stdlib only — no third-party deps
├── scripts/
│   ├── main_pipeline.py
│   └── validate_output.py
├── references/
│   ├── decision_matrix.md          # Senior heuristics / trade-off rules
│   └── failure_modes.md            # Common traps & recovery
├── templates/
│   └── output_template.md
└── sample_data/
    ├── sample_input.csv            # Fictional US retail model metadata
    └── expected_output.md          # Verified dry-run output
```

## Pricing & support

**$15 one-time** on Agensi: https://agensi.io/skills/power-bi-model-performance-tuner

Questions or issues: open an issue on GitHub, or reach Vikram via [LinkedIn](https://www.linkedin.com/in/vikram1318).

## Limits

- Static metadata checks only — they catch common model-shape risks, not every slow query. Confirm with Performance Analyzer / VertiPaq Analyzer before remodelling a production model.
- Row counts and distinct counts come from the input CSV; if the input numbers are stale, severity is wrong.
- Estimated impacts are estimates, not measured results.
- No live Power BI connection, no .pbix parsing, no DAX execution, no refresh. Sample data is fictional.
