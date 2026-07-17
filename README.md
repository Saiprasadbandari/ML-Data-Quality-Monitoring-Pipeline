# ML-Data-Quality-Monitoring-Pipeline

# House Prices — Data Science in Production (DSP)

End-to-end MLOps application for the EPITA DSP project, built around the Kaggle
[House Prices: Advanced Regression Techniques](https://www.kaggle.com/c/house-prices-advanced-regression-techniques).

---

# Project Overview

This project implements a complete machine learning pipeline for predicting house prices while monitoring data quality throughout the workflow.

The project includes:

- FastAPI prediction service
- Streamlit web application
- Great Expectations data validation
- Airflow ingestion and prediction pipelines
- Automated testing with Pytest
- Continuous Integration using GitHub Actions

---

# Project Structure

```text
ML-Data-Quality-Monitoring-Pipeline/
│
├── airflow/                 # Airflow configuration
├── dags/                    # Airflow DAGs
├── data/                    # Dataset files
├── db/                      # Database initialization
├── docs/                    # Project documentation
├── gx/                      # Great Expectations
├── model_service/           # FastAPI prediction service
├── scripts/                 # Utility scripts
├── tests/                   # Test suite
├── training/                # Model training
├── webapp/                  # Streamlit web application
├── .github/workflows/       # GitHub Actions
├── docker-compose.yml
├── requirements-dev.txt
├── setup.cfg
└── README.md
```

---

# Installation

Clone the repository:

```bash
git clone https://github.com/Saiprasadbandari/ML-Data-Quality-Monitoring-Pipeline.git
cd ML-Data-Quality-Monitoring-Pipeline
```

Install development dependencies:

```bash
pip install -r requirements-dev.txt
```

---

# Running the API

Start the FastAPI service:

```bash
uvicorn model_service.app.main:app --reload --port 8001
```

API documentation:

```
http://127.0.0.1:8001/docs
```

---

# Running the Streamlit Web Application

Launch the Streamlit interface:

```bash
streamlit run webapp/Home.py
```

The application provides:

- Single house price prediction
- Batch CSV prediction
- Prediction history viewer
- CSV export of prediction results

---

---

# Running Airflow

Airflow orchestrates the data ingestion, validation, and prediction pipelines.

Start all project services using Docker Compose:

```bash
docker compose up --build
```

Once the containers are running, open the Airflow web interface:

```
http://localhost:8080
```

The Airflow DAGs are located in the `dags/` directory.

# Running Tests

Execute all tests:

```bash
pytest -q
```

---

# Code Style

Run Flake8:

```bash
flake8 .
```

Project configuration is defined in:

```
setup.cfg
```

---

# Continuous Integration

GitHub Actions automatically:

- installs project dependencies
- runs Flake8
- runs the Pytest test suite

Workflow file:

```
.github/workflows/ci.yml
```

---

# Technologies Used

- Python
- FastAPI
- Streamlit
- Airflow
- Great Expectations
- SQLAlchemy
- Pandas
- Scikit-learn
- Pytest
- Flake8
- GitHub Actions

---

# Authors
- Sai Prasad Bandari
- Marouane Benhimoud
- Arman Ahmed 
- Rayyan Ahemad

EPITA – Data Science in Production Team Project