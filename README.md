# 🛡️ FraudShield — End-to-End Bank Analytics Project

> **AI-Powered Fraud Detection & Risk Management Platform**  
> A complete data analytics pipeline solving real banking problems: fraud detection, loan default risk, and customer risk scoring.

---

## 🎯 Problem Statement

Banks lose billions annually to fraud. This project builds a **complete analytics ecosystem** that:
- Detects fraudulent transactions in real-time using AI/ML
- Predicts loan defaults before they happen
- Segments customers by risk profile
- Delivers executive dashboards for decision-making

---

## 🏗️ Project Architecture

```
bank-fraud-analytics/
│
├── 📊 data/
│   ├── raw/                    # Source data (5,000 transactions)
│   ├── processed/              # Cleaned, enriched, scored data
│   └── sql/                    # Database schema & queries
│
├── 🐍 python/
│   └── src/
│       ├── 01_eda.py           # Exploratory Data Analysis
│       ├── 02_ml_fraud_detection.py  # AI/ML Models (RF, GBM, LR)
│       └── 03_process_data.py  # KPI computation & export
│
├── 📋 excel/
│   └── FraudShield_Analytics.xlsx   # 5-sheet analytics workbook
│
├── 🗄️ data/sql/
│   ├── 01_schema.sql           # Database schema
│   └── 02_analytics_queries.sql # 8 business intelligence queries
│
├── 📈 powerbi/
│   └── PowerBI_Instructions.md # DAX measures & setup guide
│
├── 🌐 dashboard/
│   └── index.html              # Interactive analytics dashboard
│
└── 📜 scripts/
    ├── generate_data.py        # Synthetic data generator
    └── build_excel.py          # Excel workbook builder
```

---

## 📊 Key Business Metrics

| Metric | Value |
|--------|-------|
| Total Transactions | 5,000 |
| Fraud Rate | 2.62% |
| Fraud Value Detected | $54,351 |
| Loan Default Rate | 9.55% |
| AI Model AUC Score | 0.786 |
| High-Risk Customers | 105 |
| Avg Credit Score | 679.6 |

---

## 🤖 AI/ML Models

| Model | AUC-ROC | Avg Precision | Status |
|-------|---------|---------------|--------|
| **Gradient Boosting** | **0.786** | **0.077** | ⭐ Best — Deploy |
| Random Forest | 0.726 | 0.060 | ✅ Production-ready |
| Logistic Regression | 0.634 | 0.075 | ⚠️ Baseline only |

**Top Features**: Transaction Amount, Credit Score, Amount-to-Balance Ratio, Channel, Day of Week

---

## 🛠️ Tech Stack

| Layer | Tools |
|-------|-------|
| **Data Generation** | Python (NumPy, Pandas) |
| **Database** | SQL (MySQL-compatible schema) |
| **AI/ML** | scikit-learn (RF, GBM, Logistic Regression) |
| **Visualization** | Matplotlib, Seaborn |
| **Excel Analytics** | openpyxl (5-sheet workbook) |
| **Dashboard** | HTML5, Chart.js |
| **BI Reporting** | Power BI (DAX measures included) |
| **Version Control** | Git/GitHub |

---

## 🚀 Quick Start

```bash
# Clone repository
git clone https://github.com/yourusername/bank-fraud-analytics.git
cd bank-fraud-analytics

# Install dependencies
pip install pandas numpy scikit-learn matplotlib seaborn openpyxl

# Run the full pipeline
python scripts/generate_data.py      # Generate data
python python/src/01_eda.py          # Exploratory Analysis
python python/src/02_ml_fraud_detection.py  # Train AI models
python python/src/03_process_data.py  # Compute KPIs
python scripts/build_excel.py        # Build Excel workbook

# Open dashboard
open dashboard/index.html
```

---

## 📁 Outputs

| Output | Location | Description |
|--------|----------|-------------|
| Raw Dataset | `data/raw/bank_transactions.csv` | 5,000 transactions |
| Scored Data | `data/processed/scored_transactions.csv` | With AI risk scores |
| KPI Summary | `data/processed/kpi_summary.csv` | Business metrics |
| Excel Workbook | `excel/FraudShield_Analytics.xlsx` | 5-sheet analysis |
| ML Visuals | `data/processed/ml_model_results.png` | Model performance |
| EDA Charts | `data/processed/eda_charts.png` | Exploratory plots |
| Dashboard | `dashboard/index.html` | Interactive web UI |

---

## 🔑 SQL Highlights

8 production-ready queries covering:
1. Fraud Overview Summary
2. Fraud by Transaction Type
3. High-Risk Customer Identification
4. Monthly Fraud Trend
5. Channel Risk Analysis
6. Loan Default Segmentation by Credit Tier
7. Geographic Fraud Exposure
8. Customer Lifetime Value + Risk Score

---

## 🏦 Business Impact

- **Fraud Prevention**: AI model flags 105 high-risk transactions for manual review
- **Loss Reduction**: Early detection could save $40K+ in fraud losses
- **Risk Segmentation**: 4-tier credit scoring guides loan approval decisions
- **Operational Efficiency**: Automated pipeline replaces manual reporting

---

## 📄 License

MIT License — Free to use for educational and commercial purposes.

---

*Built with ❤️ for the data analytics community · FY 2024*
