# 📊 FP&A Performance Dashboard

![Python](https://img.shields.io/badge/Python-3.9-blue) ![Dash](https://img.shields.io/badge/Plotly_Dash-4.1-orange) ![Status](https://img.shields.io/badge/Status-Complete-success) ![Charts](https://img.shields.io/badge/Charts-10+-brightgreen) ![Export](https://img.shields.io/badge/Export-Excel-217346)

## 📌 Project Overview

An interactive **Financial Planning & Analysis (FP&A) dashboard** built with Python and Plotly Dash. The dashboard simulates a company's financial performance across 2023–2024, covering P&L, headcount, cash flow, working capital, and budget variance — the core metrics tracked by FP&A teams in real business environments.

**Purpose:** Portfolio project demonstrating FP&A reporting, financial modelling, and data visualisation skills relevant to Finance, FP&A, and Business Analysis roles.

---

## 🎯 Business Context

FP&A teams are responsible for budgeting, forecasting, and performance reporting. This dashboard replicates the kind of management reporting pack a Finance team would produce monthly for senior leadership — covering:

- Are we hitting revenue targets vs budget?
- Where are we overspending?
- What does our EBITDA margin look like?
- Is our headcount cost under control?
- Are customers paying on time (DSO)?

---

## 🚀 Features

### Filters & Controls
- **Year selector** — toggle between 2023 and 2024
- **Department filter** — drill into any business unit
- **Scenario Analysis** — switch between Base, Bull (+7%), and Bear (-7%) forecasts
- **YoY overlay** — compare current year vs prior year on Revenue and EBITDA charts

### KPI Cards (with RAG indicators)
| KPI | Description |
|---|---|
| Total Revenue | Actual vs prior year, YoY % change |
| Gross Margin % | Gross profit as % of revenue |
| EBITDA | Absolute value + margin % |
| Revenue vs Budget | Variance % to plan — green/amber/red |
| Revenue per Head | Revenue efficiency per employee |
| Avg DSO | Days Sales Outstanding — flags if above 45-day target |

### Charts (10 visualisations)
| Chart | Type | Insight |
|---|---|---|
| Revenue — Budget vs Actuals + Forecast | Grouped bar + line | Monthly performance vs plan with 3-month scenario forecast |
| P&L Waterfall | Waterfall | Revenue → COGS → Gross Profit → OpEx → EBITDA flow |
| Department Expense Split | Donut pie / Bar | Cost breakdown by business unit (switches to monthly bar on drill-down) |
| EBITDA Margin % | Area + line | Monthly margin trend vs budget |
| Cash Flow | Stacked bar + line | Operating / Investing / Financing + Net Cash |
| AR/AP Aging | Multi-line | DSO, DPO, and Cash Conversion Cycle with target benchmark |
| Headcount by Department | Stacked bar | Monthly headcount trend across all departments |
| Revenue per Employee vs Cost per Head | Dual-axis | Workforce productivity and cost efficiency |

### Other Features
- **Export to Excel** — one-click download of a 4-sheet workbook (P&L, Dept Expenses, Headcount, AR/AP)
- **CFO Commentary box** — free-text note field with timestamp save
- **Dark theme** — professional dashboard UI optimised for presentations

---

## 📂 Project Structure

```
fpa-dashboard/
│
├── app.py               # Main Dash application — layout, callbacks, charts
├── data.py              # Synthetic data generator — P&L, headcount, cash flow, AR/AP
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

---

## 🔄 Data Model

All data is **synthetically generated** using NumPy — no external dataset required. This demonstrates the ability to model realistic financial data structures from scratch.

| Dataset | Rows | Description |
|---|---|---|
| P&L Data | 24 months | Revenue, COGS, OpEx, Gross Profit, EBITDA — Budget vs Actual |
| Department Expenses | 144 rows | Monthly spend by 6 departments — Budget vs Actual |
| Cash Flow | 24 months | Operating, Investing, Financing, Net Cash |
| Headcount | 144 rows | Monthly headcount and salary cost by department |
| AR/AP Aging | 24 months | DSO, DPO, AR balance, AP balance, CCC |

**Synthetic data design principles:**
- Seasonal revenue pattern using sine wave (peaks mid-year)
- Budget variances bounded at ±10% with random noise
- Realistic department cost weightings (Sales 30%, Ops 22%, Marketing 20%...)
- YoY growth of ~16% built into 2024 base assumptions

---

## ⚙️ How to Run

### Prerequisites
```bash
pip install -r requirements.txt
```

### Launch the Dashboard
```bash
python app.py
```

Then open your browser and go to: **http://127.0.0.1:8050**

---

## 📦 Requirements

```
pandas
numpy
plotly
dash
openpyxl
```

---

## 📈 Key Concepts Demonstrated

- **Budget vs Actuals variance analysis** — core FP&A workflow
- **Scenario modelling** — Base / Bull / Bear sensitivity on revenue forecast
- **Waterfall P&L** — standard format used in CFO/board reporting
- **Working capital metrics** — DSO, DPO, Cash Conversion Cycle
- **Workforce analytics** — Revenue per head, cost per head by department
- **RAG status indicators** — traffic light KPIs vs budget thresholds
- **Interactive drill-down** — department-level filtering across all charts
- **Excel export** — multi-sheet output matching real FP&A reporting formats

---

## 🔮 Future Improvements

- **Live data integration** — connect to a real database or ERP system (SAP, Oracle)
- **Rolling 12-month forecast** — extend beyond 3-month horizon
- **Headcount planning model** — hiring plan vs actuals with vacancy tracking
- **FX sensitivity** — multi-currency P&L for international businesses
- **Automated commentary** — AI-generated variance explanations

---

## 👤 Author

**Abhishek Singh**
MBA Finance | Computer Science Engineering
[GitHub](https://github.com/abhisheksingh970506-cmyk) | [LinkedIn](https://linkedin.com/in/)

---

## 📄 License

This project is for educational and portfolio purposes. All financial data is synthetically generated and does not represent any real company or entity.
