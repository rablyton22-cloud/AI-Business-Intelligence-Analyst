# AI-Powered Business Intelligence Analyst

> An intelligent business analytics platform that transforms raw CSV data into actionable insights through automated profiling, machine learning, and AI-assisted analysis.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.x-150458?style=flat-square&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.x-3F4F75?style=flat-square&logo=plotly&logoColor=white)
![scikit--learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Tests](https://img.shields.io/badge/tests-100%20passing-brightgreen?style=flat-square)
[![Streamlit](https://img.shields.io/badge/Deployed_on-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://ai-business-intelligence-analyst-3j4l3qckyhalemccxr5azd.streamlit.app/)

## 🚀 Live Demo

[🚀 Launch the Live Application](https://ai-business-intelligence-analyst-3j4l3qckyhalemccxr5azd.streamlit.app/)

> Upload a CSV dataset and explore interactive business analytics, customer intelligence, sales forecasting, SQL insights, data quality analysis, and AI-powered business recommendations.

---

## Project Overview

Traditional business dashboards require users to manually explore data, write queries, and interpret charts. This application combines **data analytics**, **business intelligence**, **machine learning**, and **AI-assisted analysis** into a single interactive platform.

Upload any CSV dataset and the application will automatically:

- Profile and validate your data quality
- Detect column roles and data types
- Generate executive-level KPIs and visualizations
- Predict customer churn risk
- Forecast future sales
- Answer natural language business questions
- Produce prioritized business recommendations

No database setup, no configuration files, no SQL expertise required.

---

## Key Features

### Executive Overview

Real-time business performance summary with KPI cards, trend indicators, and key insights.

- Total revenue, orders, customers, and average order value
- Profit margin and month-over-month growth tracking
- Revenue decline detection and risk alerts
- Data quality score with visual ring indicator

### Sales Intelligence

Comprehensive revenue analysis with interactive Plotly charts.

- Revenue trends over time (line chart)
- Monthly sales performance (bar chart)
- Top products by revenue (horizontal bar)
- Product revenue contribution (treemap)
- Sales by category (donut chart)
- Revenue by region (bar chart)
- Profit vs revenue analysis (scatter plot)
- Sales distribution histogram
- Interactive filters by category, region, and product

### Customer Intelligence

Customer value analysis and churn risk assessment.

- Customer-level revenue aggregation
- Average customer value and purchase frequency
- Top customers by revenue
- Churn prediction using two approaches:
  - **Supervised ML:** Logistic regression with feature importance
  - **Heuristic:** RFM-based (Recency, Frequency, Monetary) risk scoring
- Customer risk distribution visualization
- Downloadable risk table export

### AI Business Analyst

Natural language interface for business question answering.

The AI Business Analyst uses **deterministic intent detection** — a rule-based system that classifies questions into predefined intents and generates structured analyses. No external API keys are required.

Supported question types:

| Intent | Example Question |
|--------|-----------------|
| Top products | "What are our best-selling products?" |
| Bottom products | "Which products are underperforming?" |
| Revenue trend | "How is revenue trending over time?" |
| Revenue decline | "Why did revenue decrease?" |
| Category analysis | "Which category generates the most revenue?" |
| Regional analysis | "How does revenue compare across regions?" |
| Customer churn | "Which customers are likely to churn?" |
| Forecast | "Predict next month's sales" |
| Recommendations | "Give me business recommendations" |

Optional: Connect an OpenAI or Anthropic API key for enhanced natural language responses (see [Optional LLM Integration](#optional-llm-integration)).

### Sales Forecasting

Revenue projection using linear regression with engineered lag features.

- Automatic monthly revenue aggregation
- Lag feature engineering (1–3 month lags)
- Linear regression model training
- 1–12 month forecast horizon
- Model metrics: MAE, RMSE, MAPE
- Historical vs forecast visualization with legend

### Business Recommendations

Data-driven, prioritized business actions generated from your dataset.

- Revenue trend analysis
- Product concentration risk detection
- Regional performance gaps
- Category profitability analysis
- Customer segmentation insights
- Priority ranking (High / Medium / Low)
- Downloadable recommendations as Markdown

### SQL Analytics

Run predefined business queries or write custom SQL against your uploaded dataset.

- Predefined queries auto-generated based on detected column roles
- Custom SQL editor with SELECT-only safety guard
- Query results displayed in dark-themed data tables
- CSV export of query results
- Powered by SQLite in-memory database

### Data Quality

Comprehensive data health scoring and cleaning controls.

- **Quality Score:** 0–100 composite score with category rating (Excellent / Good / Needs Attention / Poor)
- **Penalty breakdown:** Missing values, duplicates, invalid dates, outliers
- **Cleaning controls:**
  - Remove duplicates
  - Fill missing values (median or mode strategy)
- **Validation warnings:** Severity-based alerts (critical / warning / info)
- **Outlier detection:** IQR-based with bounds display
- **Data preview:** Scrollable cleaned dataset view

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | [Streamlit](https://streamlit.io) | Interactive web dashboard |
| **Language** | Python 3.10+ | Core runtime |
| **Data Processing** | [Pandas](https://pandas.pydata.org), [NumPy](https://numpy.org) | Data manipulation and numerical computation |
| **Machine Learning** | [scikit-learn](https://scikit-learn.org) | Logistic regression (churn), Linear regression (forecasting) |
| **Visualization** | [Plotly](https://plotly.com/python) | Interactive charts (bar, line, pie, treemap, scatter, histogram) |
| **Database** | SQLite (in-memory) | SQL query execution engine |
| **AI / NLP** | Deterministic intent routing | Natural language question classification and analysis |
| **Testing** | [pytest](https://pytest.org) | 100 unit tests across 8 test files |
| **Design** | Custom CSS + SVG | Futuristic dark navy UI theme with neon accents |

---

## Project Architecture

```
CSV Dataset
     │
     ▼
┌─────────────────┐
│  Data Upload &   │
│  Column Detection│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Data Cleaning   │
│  & Validation    │
└────────┬────────┘
         │
    ┌────┴────┐
    ▼         ▼
┌────────┐ ┌────────┐
│Business│ │ Data   │
│Analytics│ │ Quality│
└────┬───┘ └────────┘
     │
  ┌──┴──────────┐
  ▼              ▼
┌────────┐  ┌────────┐
│  ML    │  │  SQL   │
│Models  │  │Analytics│
└────┬───┘  └────┬───┘
     │           │
     └─────┬─────┘
           ▼
    ┌────────────┐
    │ AI Business │
    │  Analyst    │
    └──────┬─────┘
           ▼
    ┌────────────┐
    │ Streamlit  │
    │ Dashboard  │
    └────────────┘
```

---

## Project Structure

```
AI-Business-Intelligence-Analyst/
│
├── app.py                          # Streamlit UI orchestrator
│
├── modules/
│   ├── __init__.py
│   ├── utils.py                    # Dataclasses, enums, column detection
│   ├── data_loader.py              # CSV loading, column role detection
│   ├── data_cleaning.py            # Modular cleaning pipeline (5 stages)
│   ├── data_profiler.py            # Statistical profiling, classification
│   ├── data_validation.py          # Quality scoring, outlier detection
│   ├── analytics.py                # KPI calculations, revenue analysis
│   ├── visualizations.py           # Plotly chart factory
│   ├── sql_engine.py               # SQLite query engine (SELECT-only)
│   ├── churn.py                    # Churn prediction (supervised + heuristic)
│   ├── forecasting.py              # Linear regression forecasting
│   ├── ai_analyst.py               # Intent detection + NL-to-analysis
│   ├── recommendations.py          # Data-driven business recommendations
│   └── styles.py                   # CSS, color palette, SVG logo, UI helpers
│
├── sql/
│   ├── schema.sql                  # Reference database schema
│   ├── business_queries.sql        # Predefined business queries
│   └── views.sql                   # Database views
│
├── powerbi/
│   ├── README.md                   # Power BI integration overview
│   ├── dashboard_specification.md  # Dashboard layout specification
│   └── dax_measures.md             # DAX measure definitions
│
├── tests/
│   ├── fixtures/
│   │   └── sample_sales.csv        # Sample dataset (78 rows)
│   ├── test_data_cleaning.py       # 20 tests
│   ├── test_data_validation.py     # 22 tests
│   ├── test_sql_engine.py          # 14 tests
│   ├── test_analytics.py           # 15 tests
│   ├── test_churn.py               # 7 tests
│   ├── test_forecasting.py         # 6 tests
│   ├── test_ai_analyst.py          # 13 tests
│   └── test_recommendations.py     # 5 tests
│
├── data/
│   ├── raw/                        # Raw data storage (git-ignored)
│   └── processed/                  # Processed data storage (git-ignored)
│
├── models/                         # Trained model artifacts (git-ignored)
│
├── notebooks/                      # Jupyter notebooks (reserved)
│
├── requirements.txt
├── .gitignore
├── .env.example
├── AGENTS.md
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.10 or higher
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/BlytonRA/AI-Business-Intelligence-Analyst.git

# Navigate to the project directory
cd AI-Business-Intelligence-Analyst

# Create a virtual environment
python -m venv .venv

# Activate the virtual environment
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

The application opens at `http://localhost:8501`.

---

## How to Use

1. **Launch** the application with `streamlit run app.py`
2. **Upload** a CSV file using the sidebar file uploader
3. **Explore** the Executive Overview for KPIs and business health
4. **Analyze** Sales Intelligence for revenue trends and product performance
5. **Assess** Customer Intelligence for churn risk and customer value
6. **Ask** questions in the AI Business Analyst using natural language
7. **Forecast** future sales with the built-in ML model
8. **Review** prioritized business recommendations
9. **Query** data using SQL Analytics (predefined or custom queries)
10. **Check** Data Quality for cleaning controls and validation warnings

---

## Sample Dataset

The included sample dataset (`tests/fixtures/sample_sales.csv`) contains 78 rows of office supply sales data:

| Column | Description | Detected Role |
|--------|-------------|---------------|
| `Order ID` | Unique order identifier | `ID` |
| `Order Date` | Transaction date (2024-01 to 2025-06) | `DATE` |
| `Customer ID` | Customer identifier | `CUSTOMER_ID` |
| `Product Name` | Product name | `PRODUCT` |
| `Category` | Product category (Electronics, Furniture) | `CATEGORY` |
| `Sales` | Transaction revenue | `SALES` |
| `Quantity` | Units sold | `QUANTITY` |
| `Profit` | Transaction profit | `PROFIT` |
| `Region` | Geographic region (North, South, East, West, Midwest) | `REGION` |
| `State` | US state | `REGION` |
| `City` | City name | `REGION` |
| `Segment` | Customer segment (Consumer, Corporate, Home Office) | `CATEGORY` |
| `Discount` | Discount percentage | — |

The application performs automatic column-role detection from header names. Upload any CSV with similar column structures and the system will adapt.

---

## Testing

```bash
# Run all 100 tests
python -m pytest tests/ -v

# Run tests for a specific module
python -m pytest tests/test_analytics.py -v
python -m pytest tests/test_churn.py -v

# Run with coverage summary
python -m pytest tests/ -q
```

| Test File | Tests | Coverage |
|-----------|-------|----------|
| `test_data_cleaning.py` | 20 | Cleaning pipeline stages |
| `test_data_validation.py` | 22 | Quality scoring, outlier detection |
| `test_sql_engine.py` | 14 | Query generation, safety guards |
| `test_analytics.py` | 15 | KPI calculations, revenue analysis |
| `test_churn.py` | 7 | RFM scoring, supervised + heuristic |
| `test_forecasting.py` | 6 | Linear regression, lag features |
| `test_ai_analyst.py` | 13 | Intent detection, slot extraction |
| `test_recommendations.py` | 5 | Recommendation generation |
| **Total** | **100** | |

---

## Optional LLM Integration

The AI Business Analyst works fully with deterministic intent routing — no API keys required.

For enhanced natural language responses, you can connect an LLM provider:

1. Copy `.env.example` to `.env`
2. Add your API key:

```
OPENAI_API_KEY=sk-your-key-here
LLM_PROVIDER=openai
```

Supported providers: OpenAI, Anthropic.

Without API keys, the application uses rule-based analysis and returns structured business insights.

---

## Application Screenshots

> Screenshots will be added after the next deployment.

<!-- 
To add screenshots:
1. Launch the application
2. Navigate to each page
3. Take screenshots
4. Place them in a docs/images/ directory
5. Reference them here:

![Executive Overview](docs/images/executive-overview.png)
![Sales Intelligence](docs/images/sales-intelligence.png)
-->

---

## Business Value

This dashboard helps business stakeholders:

- **Identify top-performing products** and double down on winners
- **Detect revenue trends** early — growth or decline
- **Understand customer value** and prioritize high-value segments
- **Spot churn risk** before customers leave
- **Forecast sales** to plan inventory and staffing
- **Detect data quality issues** before they affect decisions
- **Generate actionable recommendations** backed by data

---

## Author

**Blyton R.A.**

Aspiring Data Analyst | Business Intelligence & Analytics Enthusiast

---

## License

This project is for portfolio and educational purposes.
