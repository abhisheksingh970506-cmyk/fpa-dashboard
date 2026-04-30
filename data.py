import pandas as pd
import numpy as np

np.random.seed(42)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

DEPARTMENTS = ["Sales", "Marketing", "Operations", "HR", "IT", "Finance"]
YEARS = [2023, 2024]


def generate_pl_data():
    records = []
    for year in YEARS:
        base_revenue = 1_200_000 if year == 2023 else 1_400_000
        for i, month in enumerate(MONTHS):
            seasonality = 1 + 0.15 * np.sin((i - 2) * np.pi / 6)
            budget_revenue = base_revenue * seasonality
            actual_revenue = budget_revenue * np.random.uniform(0.92, 1.10)
            budget_cogs = budget_revenue * 0.45
            actual_cogs = actual_revenue * np.random.uniform(0.43, 0.48)
            budget_opex = budget_revenue * 0.30
            actual_opex = budget_opex * np.random.uniform(0.94, 1.06)
            records.append({
                "Year": year, "Month": month, "Month_Num": i + 1,
                "Budget_Revenue": round(budget_revenue, 0),
                "Actual_Revenue": round(actual_revenue, 0),
                "Budget_COGS": round(budget_cogs, 0),
                "Actual_COGS": round(actual_cogs, 0),
                "Budget_OpEx": round(budget_opex, 0),
                "Actual_OpEx": round(actual_opex, 0),
                "Budget_GrossProfit": round(budget_revenue - budget_cogs, 0),
                "Actual_GrossProfit": round(actual_revenue - actual_cogs, 0),
                "Budget_EBITDA": round(budget_revenue - budget_cogs - budget_opex, 0),
                "Actual_EBITDA": round(actual_revenue - actual_cogs - actual_opex, 0),
            })
    return pd.DataFrame(records)


def generate_dept_expenses():
    records = []
    weights = {"Sales": 0.30, "Marketing": 0.20, "Operations": 0.22,
               "HR": 0.10, "IT": 0.12, "Finance": 0.06}
    for year in YEARS:
        base_opex = 360_000 if year == 2023 else 420_000
        for i, month in enumerate(MONTHS):
            for dept, weight in weights.items():
                budget = base_opex * weight / 12
                actual = budget * np.random.uniform(0.90, 1.12)
                records.append({
                    "Year": year, "Month": month, "Month_Num": i + 1,
                    "Department": dept,
                    "Budget_Expense": round(budget, 0),
                    "Actual_Expense": round(actual, 0),
                })
    return pd.DataFrame(records)


def generate_cashflow():
    records = []
    for year in YEARS:
        base = 180_000 if year == 2023 else 210_000
        for i, month in enumerate(MONTHS):
            operating = base * np.random.uniform(0.80, 1.20)
            investing = -np.random.uniform(20_000, 80_000)
            financing = np.random.uniform(-30_000, 30_000)
            records.append({
                "Year": year, "Month": month, "Month_Num": i + 1,
                "Operating": round(operating, 0),
                "Investing": round(investing, 0),
                "Financing": round(financing, 0),
                "Net_Cash": round(operating + investing + financing, 0),
            })
    return pd.DataFrame(records)


def generate_headcount():
    records = []
    hc_base = {"Sales": 18, "Marketing": 10, "Operations": 22, "HR": 6, "IT": 12, "Finance": 5}
    salary_base = {"Sales": 72000, "Marketing": 68000, "Operations": 58000,
                   "HR": 62000, "IT": 85000, "Finance": 78000}
    for year in YEARS:
        for i, month in enumerate(MONTHS):
            for dept in DEPARTMENTS:
                hc = hc_base[dept] + (1 if year == 2024 else 0) + np.random.randint(-1, 2)
                hc = max(hc, hc_base[dept] - 1)
                sal = salary_base[dept] * (1.05 if year == 2024 else 1.0)
                records.append({
                    "Year": year, "Month": month, "Month_Num": i + 1,
                    "Department": dept,
                    "Headcount": int(hc),
                    "Avg_Salary": round(sal, 0),
                    "Total_Cost": round(hc * sal / 12, 0),
                })
    return pd.DataFrame(records)


def generate_ar_ap():
    records = []
    for year in YEARS:
        base_rev = 1_200_000 if year == 2023 else 1_400_000
        for i, month in enumerate(MONTHS):
            monthly_rev = base_rev / 12 * np.random.uniform(0.90, 1.10)
            monthly_cogs = monthly_rev * 0.45 * np.random.uniform(0.95, 1.05)
            dso = np.random.uniform(38, 55)
            dpo = np.random.uniform(28, 42)
            ar = monthly_rev / 30 * dso
            ap = monthly_cogs / 30 * dpo
            records.append({
                "Year": year, "Month": month, "Month_Num": i + 1,
                "DSO": round(dso, 1),
                "DPO": round(dpo, 1),
                "AR_Balance": round(ar, 0),
                "AP_Balance": round(ap, 0),
                "CCC": round(dso - dpo, 1),
            })
    return pd.DataFrame(records)


def generate_forecast(pl_df, year, scenario="base"):
    actuals = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    last_3 = actuals.tail(3)
    avg_rev = last_3["Actual_Revenue"].mean()
    avg_cogs_pct = (last_3["Actual_COGS"] / last_3["Actual_Revenue"]).mean()
    avg_opex_pct = (last_3["Actual_OpEx"] / last_3["Actual_Revenue"]).mean()

    multipliers = {"bear": 0.93, "base": 1.00, "bull": 1.07}
    growth = multipliers[scenario]

    records = []
    for j in range(3):
        fwd_month_num = actuals["Month_Num"].max() + j + 1
        if fwd_month_num > 12:
            break
        month_name = ["Jan","Feb","Mar","Apr","May","Jun",
                      "Jul","Aug","Sep","Oct","Nov","Dec"][fwd_month_num - 1]
        rev = avg_rev * (1 + 0.02 * (j + 1)) * growth
        cogs = rev * avg_cogs_pct
        opex = rev * avg_opex_pct
        records.append({
            "Month": month_name, "Month_Num": fwd_month_num,
            "Forecast_Revenue": round(rev, 0),
            "Forecast_COGS": round(cogs, 0),
            "Forecast_OpEx": round(opex, 0),
            "Forecast_GrossProfit": round(rev - cogs, 0),
            "Forecast_EBITDA": round(rev - cogs - opex, 0),
            "Scenario": scenario,
        })
    return pd.DataFrame(records)
