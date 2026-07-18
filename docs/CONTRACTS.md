# Contracts

## Project

**House Price Prediction System**

The purpose of this document is to define how each part of the project communicates with the others so that every team member follows the same structure during development.

---

# Dataset

The project uses the **Kaggle House Prices** dataset.

The target variable is:

- `SalePrice`

The ingestion pipeline only works with the selected input features, not with the target.

The selected features are:

- OverallQual
- GrLivArea
- GarageCars
- GarageArea
- TotalBsmtSF
- FullBath
- YearBuilt
- TotRmsAbvGrd
- Fireplaces
- LotArea
- MSZoning
- Neighborhood
- BldgType
- HouseStyle
- SaleCondition

These features are defined in `scripts/features.py` and should be used by every component.

---

# Raw Data

Location:

`data/raw_data/`

The dataset splitting script creates CSV files containing **10 houses per file**.

Example:

- `batch_0000.csv`
- `batch_0001.csv`

These files are the input of the Ingestion DAG.

---

# Good and Bad Data

After validation:

Valid rows are saved in `data/good_data/`

Invalid rows are saved in `data/bad_data/`

Only the data in `good_data` will be used later for predictions.

---

# Validation

The ingestion pipeline validates every batch using **Great Expectations**.

The validation checks include:

- Required columns
- Missing values
- Numeric ranges
- Valid categorical values
- Wrong data types

After validation, Great Expectations generates **Data Docs**.

---

# Criticality

| Level | Condition |
|--------|-----------|
| None | No validation errors |
| Low | Less than 10% invalid rows |
| Medium | Between 10% and 50% invalid rows |
| High | More than 50% invalid rows or missing required columns |

Only **Medium** and **High** criticality send a Microsoft Teams notification.

---

# Ingestion Statistics

For every processed file, the pipeline stores:

- File name
- Processing time
- Total rows
- Valid rows
- Invalid rows
- Criticality level

These statistics will be stored in PostgreSQL.

---

# Airflow

The Ingestion DAG follows this workflow:

```text
Read file
    ↓
Validate data
    ↓
Calculate criticality
    ↓
Save statistics
    ↓
Send Teams alert
    ↓
Split into good_data and bad_data
```

---

# FastAPI

The FastAPI service:

- Loads the trained model
- Makes predictions
- Saves predictions into PostgreSQL

The Streamlit application communicates only with the API.

---

# Streamlit

The Streamlit application allows users to:

- Predict the price of one house
- Upload a CSV file for batch prediction
- View previous predictions

It does not connect directly to the database.

---

# Team Responsibilities

| Member | Responsibility |
|---------|----------------|
| Rayyan | FastAPI |
| Marouane | Ingestion DAG, Great Expectations, Criticality, Statistics, Teams Alerts |
| Arman | PostgreSQL and Prediction DAG |
| Sai | Streamlit, Docker, Dataset Scripts |

---

This document defines the agreements between the different parts of the project. If a contract changes, every affected component should be updated accordingly.
