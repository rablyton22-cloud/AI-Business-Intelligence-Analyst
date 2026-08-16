# Dashboard Specification

This document specifies the Power BI dashboard layout, visual types, and configuration for each page.

---

## Page 1: Executive Summary

**Layout:** 4 KPI cards (top) + 2 wide charts (middle) + 1 table (bottom)

| Position | Visual Type | Title | Data Source | Notes |
|----------|-------------|-------|-------------|-------|
| Top-1 | Card | Total Revenue | `SUM(Sales)` | Format: $#,##0 |
| Top-2 | Card | Total Profit | `SUM(Profit)` | Format: $#,##0 |
| Top-3 | Card | Total Quantity | `SUM(Quantity)` | Format: #,##0 |
| Top-4 | Card | Active Customers | `DISTINCTCOUNT(Customer ID)` | Format: #,##0 |
| Middle-Left | Line Chart | Monthly Revenue Trend | Month axis, Revenue values | 12-month window |
| Middle-Right | Donut Chart | Revenue by Category | Category legend, Revenue values | Max 6 slices |
| Bottom | Table | Top Products | Product, Revenue, % of Total | Top 10 rows |

---

## Page 2: Sales Intelligence

**Layout:** 2 charts (top) + 1 chart (bottom-left) + 1 chart (bottom-right)

| Position | Visual Type | Title | Data Source | Notes |
|----------|-------------|-------|-------------|-------|
| Top-Left | Bar Chart | Top Products by Revenue | Product, Revenue | Horizontal bars, top 10 |
| Top-Right | Bar Chart | Revenue by Region | Region, Revenue | Horizontal bars |
| Bottom-Left | Waterfall Chart | Monthly Revenue Change | Month, Revenue delta | Green/red bars |
| Bottom-Right | Stacked Bar | Sales by Category and Region | Category x Region, Revenue | 100% stacked |

---

## Page 3: Customer Intelligence

**Layout:** 1 chart (top) + 2 charts (middle) + 1 table (bottom)

| Position | Visual Type | Title | Data Source | Notes |
|----------|-------------|-------|-------------|-------|
| Top | Scatter Chart | Customer Value vs. Frequency | Frequency (x), Monetary (y), Size=Recency | Bubble size |
| Middle-Left | Bar Chart | Top Customers by Revenue | Customer, Revenue | Top 10 |
| Middle-Right | Donut Chart | Customer Segments | Segment, Count | RFM-based |
| Bottom | Table | Customer Risk Table | Customer, Last Order, Revenue, Risk Level | Risk color-coded |

---

## Page 4: Forecast

**Layout:** 1 chart (full width) + 1 table (bottom)

| Position | Visual Type | Title | Data Source | Notes |
|----------|-------------|-------|-------------|-------|
| Top | Line Chart | Revenue Forecast | Month axis, Actual + Forecast | Confidence band |
| Bottom | Table | Forecast Details | Month, Forecast Revenue, Lower, Upper, Growth % | 6 months |

---

## Theme and Formatting

```json
{
  "name": "Business Intelligence",
  "dataColors": [
    "#1f77b4",
    "#2ca02c",
    "#ff7f0e",
    "#d62728",
    "#9467bd",
    "#8c564b"
  ],
  "background": "#FFFFFF",
  "foreground": "#1a1a2e",
  "tableAccent": "#16213e"
}
```

### Font
- Primary: Segoe UI Semibold (12pt for cards, 10pt for tables)
- Title: Segoe UI Bold (14pt)
