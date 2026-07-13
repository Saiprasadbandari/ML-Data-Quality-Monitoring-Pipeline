# Great Expectations (GX Core / v1.x)

This directory is the GX file context root. Use **v1.x APIs only** — the v0.x
`DataContext` API is completely different and every pre-2024 tutorial is wrong.

---

## What lives here

| Path | Purpose |
|---|---|
| `gx/` | GX file context (auto-created by `gx.get_context(mode="file", project_root_dir=...)`) |
| `gx/uncommitted/data_docs/local_site/` | Auto-generated HTML Data Docs after each validation run |

Do **not** hand-write HTML reports. Data Docs are generated automatically by the
`UpdateDataDocsAction` inside the Checkpoint.

---

## Expectation Suite — `house_prices_suite`

Defined in `dags/gx_validation.py → build_suite()`. One expectation per rule,
each tagged `meta={"category": "..."}` so the DAG can produce per-category stats.

| Category | Expectation | Columns |
|---|---|---|
| `schema` | `ExpectTableColumnsToMatchSet` | all 15 required columns |
| `completeness` | `ExpectColumnValuesToNotBeNull` | every required column |
| `type` | `ExpectColumnValuesToBeInTypeList` | 10 numeric columns |
| `validity` | `ExpectColumnValuesToBeBetween` | 10 numeric columns (see ranges below) |
| `consistency` | `ExpectColumnValuesToBeInSet` | 5 categorical columns (see sets below) |

### Phase-0 Feature Contract

**Numeric columns (10):**

| Column | Min | Max |
|---|---|---|
| OverallQual | 1 | 10 |
| GrLivArea | 300 | 6000 |
| GarageCars | 0 | 4 |
| GarageArea | 0 | 1500 |
| TotalBsmtSF | 0 | 6200 |
| FullBath | 0 | 4 |
| YearBuilt | 1870 | 2010 |
| TotRmsAbvGrd | 2 | 14 |
| LotArea | 1300 | 220000 |
| WoodDeckSF | 0 | 900 |

**Categorical columns (5):**

| Column | Allowed values |
|---|---|
| Neighborhood | Blmngtn, Blueste, BrDale, BrkSide, ClearCr, CollgCr, Crawfor, Edwards, Gilbert, IDOTRR, MeadowV, Mitchel, NAmes, NPkVill, NWAmes, NoRidge, NridgHt, OldTown, SWISU, Sawyer, SawyerW, Somerst, StoneBr, Timber, Veenker |
| MSZoning | C (all), FV, RH, RL, RM |
| HouseStyle | 1.5Fin, 1.5Unf, 1Story, 2.5Fin, 2.5Unf, 2Story, SFoyer, SLvl |
| CentralAir | N, Y |
| KitchenQual | Ex, Fa, Gd, TA |

---

## GX Execution Flow

```
build_suite()
    → context.suites.add_or_update(suite)
    → ValidationDefinition(data=batch_def, suite=suite)
    → context.validation_definitions.add_or_update(vd)
    → Checkpoint(validation_definitions=[vd], actions=[UpdateDataDocsAction])
    → checkpoint.run(batch_parameters={"dataframe": df})
    → parse results → invalid_mask + category_errors
```

---

## validate_dataframe(df) — public interface

Defined in `dags/gx_validation.py`. Callable standalone from pytest without Airflow.

```python
from dags.gx_validation import validate_dataframe

result = validate_dataframe(df, run_name="batch_0001.csv")
# result = {
#     "total_rows": int,
#     "invalid_rows": int,
#     "missing_column": bool,
#     "invalid_mask": [bool, ...],       # length == len(df)
#     "category_errors": {
#         "completeness": int,
#         "validity": int,
#         "consistency": int,
#         "schema": int,
#         "type": int,
#     },
#     "data_docs_dir": str,              # path to local_site/index.html
# }
```

---

## Integration contract for `dags/ingestion_dag.py`

The `validate_data` Airflow task should call:

```python
from gx_validation import validate_dataframe   # lazy import inside task body
from ingestion_utils import compute_criticality

gx_result = validate_dataframe(df, run_name=file_name)
criticality = compute_criticality(
    gx_result["total_rows"],
    gx_result["invalid_rows"],
    gx_result["missing_column"],
)
cat = gx_result["category_errors"]

return {
    "path": file_path,
    "data": payload["data"],           # JSON string, pass-through for downstream tasks
    "invalid_mask": gx_result["invalid_mask"],
    "criticality": criticality,
    "stats": {
        "total_rows": gx_result["total_rows"],
        "invalid_rows": gx_result["invalid_rows"],
        "completeness_errors": cat["completeness"],
        "validity_errors":     cat["validity"],
        "consistency_errors":  cat["consistency"],
        "schema_errors":       cat["schema"],
        "type_errors":         cat["type"],
    },
}
```

This maps exactly onto the `ingestion_stats` table columns.

**Required docker-compose settings for GX to work:**

```yaml
environment:
  PYTHONPATH: /opt/airflow/dags        # so `from gx_validation import ...` resolves
  GX_ROOT_DIR: /opt/airflow            # where GX creates its file context
volumes:
  - ./gx:/opt/airflow/gx               # persist Data Docs between runs
```

---

## Data Docs — local browser access

After a validation run, open:

```
gx/uncommitted/data_docs/local_site/index.html
```

Or if nginx is running on port 8081:

```
http://localhost:8081/index.html
```

---

## Error injection (for testing)

```bash
python scripts/inject_errors.py \
    --input data/raw_data/clean_batch.csv \
    --output data/raw_data/corrupted_batch.csv \
    --prob 0.3 \
    --schema-prob 0.1
```

Implements 8 error types: completeness (null), validity (below-min), consistency
(bad category), type (string-in-numeric), outlier, impossible YearBuilt, duplicate
rows, schema (dropped column).
