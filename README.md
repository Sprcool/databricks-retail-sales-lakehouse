# Retail Sales Lakehouse

![ci](https://github.com/<your-github-username>/retail-lakehouse/actions/workflows/ci.yml/badge.svg)

> **Self-built practice project.** The retailer, the data and every metric are simulated. The goal is to practise
> enterprise-style data engineering on Databricks: a reliable daily batch pipeline with tests, CI, quality checks
> and documentation, not just a notebook.

## The problem

A fictional mid-size retailer builds its sales reports from manual Excel exports. The numbers arrive two days late,
and POS and e-commerce totals often disagree. This project builds one trusted daily sales mart that is ready
before 07:00 and reconciles to finance control totals.

## Targets (simulated SLAs)

| Measure | Target |
|---|---|
| Freshness | Gold data ready by 07:00 local time every day |
| Reliability | At least 99% successful scheduled runs per month |
| Accuracy | Reconciliation variance of 0.1% or less against control totals |
| Recovery | A failed run is repaired and complete within 2 hours |

## Architecture

```mermaid
flowchart LR
    A["POS CSV, e-commerce JSON,<br/>product and store masters"] --> B["Landing volume"]
    B --> C["Bronze<br/>raw, append-only"]
    C --> D["Silver<br/>typed, deduplicated"]
    D --> E["Gold<br/>daily sales mart, dimensions"]
    D --> Q["Quarantine<br/>rejected rows with reason"]
    E --> F["Dashboard"]
    D --> G["Ops tables<br/>DQ summary, reconciliation"]
```

Design principles:

- **Idempotent loads.** `COPY INTO` skips files it has already loaded, and Silver uses `MERGE` on the business key, so any run can be repeated safely.
- **Bad data is kept, not lost.** Invalid rows go to a quarantine table with a reject reason, and every run reports how many rows were read, loaded and quarantined.
- **No hardcoded environments.** The catalog and landing path come from configuration (`common.config.Config`), so the same code runs in dev, test and prod.

## Stack

Databricks (built first on Free Edition), Delta Lake, Unity Catalog, `COPY INTO`, PySpark and SQL,
Databricks Workflows, pytest, GitHub Actions.

Planned, not built yet: Databricks Asset Bundles, and an Azure deployment (ADLS Gen2, Key Vault, service principals).

## Status

- [ ] Day 1: repo skeleton, CI, workspace setup, `COPY INTO` smoke test
- [ ] Day 2: data generator and control totals
- [ ] Day 3: store and product masters, Bronze ingestion
- [ ] Day 4: Silver (rules, quarantine, deduplication, `MERGE`)
- [ ] Day 5: Gold mart and reconciliation
- [ ] Day 6: Workflow with retries and alerts, first incident write-ups
- [ ] Week 2: e-commerce feed, dashboard, more incident reports, performance and cost numbers, documentation

## Repository layout

```
.github/
  workflows/ci.yml            # runs unit tests on every pull request
  pull_request_template.md    # review checklist
resources/                    # job and pipeline definitions (planned)
src/
  common/                     # shared helpers, such as Config
  ingestion/                  # Bronze loading
  transform/                  # Silver and Gold logic as testable functions
  quality/                    # data quality rules and reconciliation
  notebooks/                  # thin entry-point notebooks
sql/                          # DDL, grants, views
tests/
  unit/  integration/  data_quality/
docs/                         # design docs, data dictionary, runbook, incident reports
scripts/                      # data generators and helper tools
pytest.ini  requirements-dev.txt
```

## Getting started

Requires Git and Python 3.11 or newer.

```bash
git clone https://github.com/<your-github-username>/retail-lakehouse.git
cd retail-lakehouse
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest
```

`pytest.ini` puts `src/` on the import path, so modules are imported as `common.config`, the same way they are in Databricks.

To set up the workspace, import `src/notebooks/00_setup_and_smoke_test.py` into Databricks (Workspace, then Import) and run it.
It creates the catalog, schemas and landing volume, then checks how `COPY INTO` behaves. Set the `catalog` widget if
you cannot create `retail_dev`.

## Testing approach

| Layer | What it covers | Runs |
|---|---|---|
| Unit | Pure transformation and config functions on small DataFrames | Every pull request (in CI today) |
| Integration | The full pipeline on a fixed dataset, asserting on output tables | After deploy to dev (planned) |
| Data quality | Row counts, uniqueness, referential integrity, control-total reconciliation | Every pipeline run (planned) |
| Smoke | Post-deploy check that the job exists, points at the right catalog and runs | After each deploy (planned) |

## Conventions

- Trunk-based development: short-lived `feature/US-<id>-<name>` branches, merged to `main` only through a pull request with a completed checklist.
- Conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `chore:`.
- Catalog, schema and path names are built through `Config`, never typed into transformation code.
- Technical columns are prefixed with an underscore (`_source_file`, `_ingest_ts`, `_batch_id`).

## Documentation

Design documents, the data dictionary, a runbook and incident post-mortems will live in `docs/` as the project progresses.

## About

Built as a self-driven learning project. Scenario, data volumes and results are simulated, and any numbers reported here are
measured on synthetic data at the scale stated next to them.