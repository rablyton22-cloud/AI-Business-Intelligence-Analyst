# AGENTS.md — AI Business Intelligence Analyst

## Project Overview

A Streamlit-based AI Business Intelligence Analyst portfolio application that ingests CSV datasets and performs automated profiling, cleaning, SQL analytics, visualizations, ML forecasting, churn prediction, NL Q&A, and business recommendations.

## Environment

- **OS:** Windows
- **Python:** 3.14.0
- **pandas:** 3.x (critical: no `infer_datetime_format` param, use `format="mixed"` for `pd.to_datetime()`)
- **numpy:** 2.5.1
- **Streamlit:** 1.60.0
- **scikit-learn:** available

## Architecture

```
app.py                          Thin Streamlit UI orchestrator (no business logic)
├── modules/
│   ├── utils.py                Dataclasses, enums, ColumnRole, ColumnMapping, column detection
│   ├── data_loader.py          CSV loading, column role detection
│   ├── data_cleaning.py        Modular cleaning pipeline (5 stages)
│   ├── data_profiler.py        Statistical profiling, column classification
│   ├── data_validation.py      Quality scoring (0–100), outlier detection
│   ├── sql_engine.py           SQLite in-memory, query generation, SQL safety
│   ├── analytics.py            KPI calculations, revenue analysis, decline detection
│   ├── visualizations.py       Plotly chart factory (7 chart types)
│   ├── churn.py                Churn prediction (supervised + heuristic)
│   ├── forecasting.py          Linear regression with lag features
│   ├── ai_analyst.py           Intent detection + deterministic NL-to-analysis
│   └── recommendations.py      Data-driven business recommendations
├── sql/                        Reference SQL (schema, queries, views)
├── powerbi/                    Power BI integration docs
├── tests/                      100 tests across 8 test files
│   ├── fixtures/sample_sales.csv  Sample dataset (78 rows)
│   ├── test_data_cleaning.py   (20 tests)
│   ├── test_data_validation.py (22 tests)
│   ├── test_sql_engine.py      (14 tests)
│   ├── test_analytics.py       (15 tests)
│   ├── test_churn.py           (7 tests)
│   ├── test_forecasting.py     (6 tests)
│   ├── test_ai_analyst.py      (13 tests)
│   └── test_recommendations.py (5 tests)
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Implementation Phases

### Phase 1 — Foundation
- `app.py`, `requirements.txt`, `.gitignore`, `.env.example`
- `modules/utils.py`, `data_loader.py`, `data_cleaning.py`, `data_profiler.py`

### Phase 2 — Data Quality
- `modules/data_validation.py`
- User-triggered missing value filling via `handle_missing_values()`
- Quality score: `100 - (missing*40/total_cells + duplicates*30/total_rows + invalid_dates*15/total_cells + outliers*15/total_cells)`

### Phase 3 — SQL Analytics
- `modules/sql_engine.py` — SQLite in-memory, blocks destructive SQL (SELECT only)
- `sql/schema.sql`, `sql/business_queries.sql`, `sql/views.sql`

### Phase 4 — Sales Intelligence
- `modules/analytics.py` — KPIs, monthly revenue, decline detection, product contribution
- `modules/visualizations.py` — Bar, line, pie, treemap, waterfall, heatmap charts

### Phase 5 — Customer Intelligence
- `modules/churn.py` — RFM scoring, heuristic mode (no churn column), supervised mode (with churn column)

### Phase 6 — Sales Forecasting
- `modules/forecasting.py` — LinearRegression with lag features, 1–12 month horizon

### Phase 7 — AI Business Analyst
- `modules/ai_analyst.py` — Intent detection, slot extraction, deterministic routing

### Phase 8 — Recommendations
- `modules/recommendations.py` — Data-driven prioritized business recommendations

### Phase 9 — Documentation
- `README.md`, `AGENTS.md`

### Phase 10 — Power BI Integration
- `powerbi/dashboard_specification.md`, `powerbi/dax_measures.md`

## Key Design Decisions

- `ColumnRole.CUSTOMER_ID` is separate from `ColumnRole.ID` — customer IDs excluded from SQL aggregation, used for churn analysis
- `clean_dataset()` does structural cleaning only — missing value filling is user-triggered
- `ColumnMapping.original_name` = display name from CSV header; `sql_name` = sanitized for SQL
- Account for `($50.00)` negative values in `_convert_numeric()` in `data_cleaning.py`
- LLM integration is optional — app works fully with deterministic fallback

## Running Tests

```bash
python -m pytest tests/ -v
```

## Running the App

```bash
streamlit run app.py
```

Then upload `tests/fixtures/sample_sales.csv` to test all features.
