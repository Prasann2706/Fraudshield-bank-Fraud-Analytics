# 📊 Power BI Setup — FraudShield Analytics

## Data Sources to Connect
| File | Sheet/Table | Purpose |
|------|-------------|---------|
| `data/processed/scored_transactions.csv` | — | Main fraud data with AI scores |
| `data/processed/monthly_summary.csv` | — | Trend analysis |
| `data/processed/state_summary.csv` | — | Geographic analysis |
| `data/processed/kpi_summary.csv` | — | Executive KPIs |
| `excel/FraudShield_Analytics.xlsx` | All sheets | Master workbook |

## Recommended Visuals

### Page 1: Executive Overview
- **Card visuals**: Total Transactions, Fraud Rate, Fraud Value, Loan Default Rate
- **KPI visual**: AUC Score vs target (0.80)
- **Line chart**: Monthly fraud trend
- **Gauge**: Satisfaction score (0–10)

### Page 2: Fraud Intelligence
- **Matrix**: Fraud by Channel × Transaction Type
- **Filled map**: Fraud cases by US State
- **Scatter**: Credit Score vs Fraud Risk Score
- **Waterfall**: Fraud value breakdown

### Page 3: AI Risk Scoring
- **Table**: High-risk customers with conditional formatting
  - Red: risk_score > 0.75
  - Amber: risk_score 0.5–0.75
  - Green: risk_score < 0.5
- **Histogram**: Risk score distribution
- **Bar**: Model AUC comparison

### Page 4: Loan Portfolio Risk
- **Clustered bar**: Default rate by credit tier
- **Treemap**: Loan amounts by account type
- **Stacked area**: Loan status over time

## DAX Measures

```dax
Fraud Rate % =
DIVIDE(
    COUNTROWS(FILTER('scored_transactions', 'scored_transactions'[is_fraud] = 1)),
    COUNTROWS('scored_transactions'),
    0
) * 100

High Risk Count =
COUNTROWS(
    FILTER('scored_transactions',
        'scored_transactions'[risk_label] IN {"High","Critical"})
)

Fraud Value Lost =
CALCULATE(
    SUM('scored_transactions'[transaction_amount]),
    'scored_transactions'[is_fraud] = 1
)

Rolling 3M Fraud Rate =
CALCULATE(
    [Fraud Rate %],
    DATESINPERIOD('Calendar'[Date], LASTDATE('Calendar'[Date]), -3, MONTH)
)
```

## Theme Colors (Custom JSON Theme)
```json
{
  "name": "FraudShield Dark",
  "dataColors": ["#00D4FF","#EF4444","#10B981","#F59E0B","#A78BFA","#06B6D4","#EC4899"],
  "background": "#0D1117",
  "foreground": "#F1F5F9",
  "tableAccent": "#00D4FF"
}
```
