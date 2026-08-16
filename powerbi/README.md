# Power BI Documentation

This folder contains Power BI integration documentation for the AI Business Intelligence Analyst application.

## Contents

| File | Description |
|------|-------------|
| `dashboard_specification.md` | Layout, visuals, measures, and page structure for the Power BI sales dashboard |
| `dax_measures.md` | Complete DAX measure library with documentation |
| `README.md` | This file — overview and getting started |

## Overview

The Power BI integration provides a bridge between Streamlit's Python analytics and Power BI's enterprise reporting platform. It maps the data from the Streamlit application directly to Power BI-ready measures and visual layouts that can be recreated in Power BI Desktop.

## Key Mapping

| Streamlit Module | Power BI Equivalent |
|------------------|---------------------|
| `modules/analytics.py` | DAX Measures |
| `modules/visualizations.py` | Power BI Visuals |
| `modules/sql_engine.py` | Power Query (M) |
| `modules/churn.py` | Risk Score Table |
| `modules/forecasting.py` | Forecast Visual |

## Quick Start

1. Open the `dashboard_specification.md` to see the recommended layout.
2. Use the measures from `dax_measures.md` in your Power BI report.
3. Export your CSV from the Streamlit app and import it via Get Data in Power BI.
