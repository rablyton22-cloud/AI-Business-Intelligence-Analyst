# DAX Measures Library

This file contains all DAX measures used in the Power BI dashboard. Import these into your Power BI data model.

---

## KPI Measures

### Total Revenue
```dax
Total Revenue = SUM(Sales[Sales])
```

### Total Profit
```dax
Total Profit = SUM(Sales[Profit])
```

### Total Quantity
```dax
Total Quantity = SUM(Sales[Quantity])
```

### Active Customers
```dax
Active Customers = DISTINCTCOUNT(Sales[Customer ID])
```

### Profit Margin %
```dax
Profit Margin % = 
DIVIDE(
    [Total Profit],
    [Total Revenue],
    0
) * 100
```

---

## Time Intelligence

### Monthly Revenue
```dax
Monthly Revenue = 
CALCULATE(
    [Total Revenue],
    DATESMTD(Sales[Order Date])
)
```

### Previous Month Revenue
```dax
Previous Month Revenue = 
CALCULATE(
    [Total Revenue],
    DATEADD(Sales[Order Date], -1, MONTH)
)
```

### Month-over-Month Growth %
```dax
MoM Growth % = 
VAR _current = [Total Revenue]
VAR _previous = [Previous Month Revenue]
RETURN
    DIVIDE(_current - _previous, _previous, 0) * 100
```

### YTD Revenue
```dax
YTD Revenue = 
TOTALYTD([Total Revenue], Sales[Order Date])
```

---

## Ranking Measures

### Revenue Rank
```dax
Revenue Rank = 
RANKX(
    ALL(Sales[Product Name]),
    [Total Revenue],
    ,
    DESC,
    Dense
)
```

### Category Revenue Rank
```dax
Category Revenue Rank = 
RANKX(
    ALL(Sales[Category]),
    [Total Revenue],
    ,
    DESC,
    Dense
)
```

---

## Customer Intelligence

### Customer Lifetime Revenue
```dax
Customer Lifetime Revenue = 
CALCULATE(
    [Total Revenue],
    ALLEXCEPT(Sales, Sales[Customer ID])
)
```

### Customer Order Frequency
```dax
Customer Order Frequency = 
CALCULATE(
    DISTINCTCOUNT(Sales[Order ID]),
    ALLEXCEPT(Sales, Sales[Customer ID])
)
```

### Average Order Value
```dax
Average Order Value = 
DIVIDE(
    [Total Revenue],
    DISTINCTCOUNT(Sales[Order ID]),
    0
)
```

### Revenue Contribution %
```dax
Revenue Contribution % = 
DIVIDE(
    [Total Revenue],
    CALCULATE([Total Revenue], ALL(Sales)),
    0
) * 100
```

---

## Churn Risk

### Last Purchase Date
```dax
Last Purchase Date = 
MAXX(
    FILTER(Sales, Sales[Customer ID] = EARLIER(Sales[Customer ID])),
    Sales[Order Date]
)
```

### Days Since Last Purchase
```dax
Days Since Last Purchase = 
DATEDIFF(
    [Last Purchase Date],
    TODAY(),
    DAY
)
```

### Churn Risk Level
```dax
Churn Risk Level = 
SWITCH(
    TRUE(),
    [Days Since Last Purchase] > 180, "High",
    [Days Since Last Purchase] > 90, "Medium",
    [Days Since Last Purchase] > 30, "Low",
    "Active"
)
```
