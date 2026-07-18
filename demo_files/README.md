# Demo files — Defense 2

Prepared per `project/5_defense_instructions.md`. Keep these **outside**
`data/raw_data/` until the defense; copy them in one at a time to trigger the
ingestion DAG (`schedule="* * * * *"`, so a run picks up within a minute of the
copy).

All 5 files were generated from the real Kaggle `train.csv` using the team's
own scripts (`scripts/split_dataset.py` for clean batches, `scripts/inject_errors.py`
for corrupted ones) and verified against the actual `house_prices_suite`
(`dags/gx_validation.py`) before being committed here.

| File | Rows | Verified result | Demonstrates |
|---|---|---|---|
| `clean_batch_01.csv` | 10 | 0 invalid, criticality `none`, no alert | clean ingestion + prediction pipeline |
| `clean_batch_02.csv` | 10 | 0 invalid, criticality `none`, no alert | clean ingestion + prediction pipeline |
| `clean_batch_03.csv` | 10 | 0 invalid, criticality `none`, no alert | clean ingestion + prediction pipeline |
| `mixed_batch.csv` | 10 | 6 good / 4 bad, criticality `medium`, alert sent | good/bad row splitting |
| `all_errors_batch.csv` | 11 | 0 good / 11 bad, criticality `high`, alert sent | high-criticality alert, all rows to `bad_data` |

## Demo sequence

```bash
# from repo root, with the stack (docker compose) already running
cp demo_files/clean_batch_01.csv data/raw_data/
# wait ~1 min for the ingestion DAG to run, then check data/good_data/

cp demo_files/mixed_batch.csv data/raw_data/
# check data/good_data/ (6 rows) and data/bad_data/ (4 rows), Teams alert, Data Docs

cp demo_files/all_errors_batch.csv data/raw_data/
# check data/bad_data/ (all 11 rows), high-criticality Teams alert

cp demo_files/clean_batch_02.csv data/raw_data/
cp demo_files/clean_batch_03.csv data/raw_data/
```

Open the Data Docs report for a given run at:

```
gx/uncommitted/data_docs/local_site/index.html
```

(served at `http://localhost:8081` by nginx per `docker-compose.yml` — do not
show raw HTML, open it as a page).

## What each error type looks like (from `mixed_batch.csv` / `all_errors_batch.csv`)

- **completeness** — a required cell is empty (e.g. blank `TotalBsmtSF`)
- **validity** — numeric value outside its allowed range (e.g. `GarageCars = -100`)
- **consistency** — categorical value not in the allowed set (e.g. `Neighborhood = XYZ_INVALID`)
- **type** — a string where a number is expected (e.g. `GarageArea = not_a_number`)
- **schema** — a required column missing entirely (not present in these 5 files by design — see `--schema-prob` in `scripts/inject_errors.py` to demo separately if asked)

Re-generate or add more files anytime with:

```bash
python3 scripts/split_dataset.py --input <kaggle train.csv> --out /tmp/demo_gen --num-files 5
python3 scripts/inject_errors.py --input /tmp/demo_gen/batch_0000.csv --output demo_files/extra.csv --prob 0.1 --seed 10
```
