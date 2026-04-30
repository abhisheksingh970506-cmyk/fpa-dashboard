import dash
from dash import dcc, html, dash_table, ctx
from dash.dependencies import Input, Output, State
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import io, base64
from datetime import datetime
from data import (generate_pl_data, generate_dept_expenses, generate_cashflow,
                  generate_headcount, generate_ar_ap, generate_forecast)

# ── Data ──────────────────────────────────────────────────────────────────────
pl_df   = generate_pl_data()
dept_df = generate_dept_expenses()
cf_df   = generate_cashflow()
hc_df   = generate_headcount()
ar_df   = generate_ar_ap()

MONTHS_ORDER = ["Jan","Feb","Mar","Apr","May","Jun",
                "Jul","Aug","Sep","Oct","Nov","Dec"]
LAST_UPDATED = datetime.now().strftime("%d %b %Y, %H:%M")

# ── Helpers ───────────────────────────────────────────────────────────────────
def fmt(val, prefix="$"):
    if abs(val) >= 1_000_000:
        return f"{prefix}{val/1_000_000:.2f}M"
    elif abs(val) >= 1_000:
        return f"{prefix}{val/1_000:.1f}K"
    return f"{prefix}{val:,.0f}"

def rag(actual, budget, good_direction="above"):
    pct = (actual - budget) / abs(budget) * 100 if budget else 0
    if good_direction == "above":
        if pct >= 2:   return "#00C49F", "▲"
        if pct >= -2:  return "#F59E0B", "●"
        return "#EF4444", "▼"
    else:
        if pct <= -2:  return "#00C49F", "▲"
        if pct <= 2:   return "#F59E0B", "●"
        return "#EF4444", "▼"

DARK  = "#0f1117"
CARD  = "#1e2130"
CARD2 = "#252a3a"
TEXT  = "#e2e8f0"
MUTED = "#64748b"
BLUE  = "#3B82F6"
GREEN = "#10B981"
AMBER = "#F59E0B"
RED   = "#EF4444"
PURPLE= "#8B5CF6"
CYAN  = "#06B6D4"

# ── App ───────────────────────────────────────────────────────────────────────
app = dash.Dash(__name__, title="FP&A Dashboard", suppress_callback_exceptions=True)

def section(title, children, cols="1fr"):
    return html.Div(style={
        "display": "grid", "gridTemplateColumns": cols,
        "gap": "16px", "marginBottom": "20px"
    }, children=children) if cols != "1fr" else html.Div(style={"marginBottom": "20px"}, children=children)

def card(children, style_extra=None):
    s = {"backgroundColor": CARD, "borderRadius": "12px", "padding": "20px"}
    if style_extra:
        s.update(style_extra)
    return html.Div(style=s, children=children)

def card_title(text):
    return html.H3(text, style={"color": TEXT, "fontSize": "14px",
                                 "fontWeight": "600", "margin": "0 0 16px 0",
                                 "textTransform": "uppercase", "letterSpacing": "0.05em"})

GRAPH_CFG = {"displayModeBar": False}
LAYOUT_BASE = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#94a3b8", size=11),
    margin=dict(l=10, r=10, t=10, b=10),
)
LEGEND_H = dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.12, font=dict(size=11))
LEGEND_V = dict(bgcolor="rgba(0,0,0,0)", orientation="v", font=dict(size=11))

# ── Layout ────────────────────────────────────────────────────────────────────
app.layout = html.Div(style={"fontFamily": "'Segoe UI', sans-serif",
                              "backgroundColor": DARK, "minHeight": "100vh", "padding": "24px 28px"}, children=[

    dcc.Download(id="download-excel"),

    # Header
    html.Div(style={"display": "flex", "justifyContent": "space-between",
                    "alignItems": "flex-start", "marginBottom": "24px", "flexWrap": "wrap", "gap": "12px"}, children=[
        html.Div([
            html.H1("FP&A Performance Dashboard",
                    style={"color": "#fff", "margin": 0, "fontSize": "26px", "fontWeight": "700"}),
            html.P(f"Simulated Company · 2023–2024 · Last updated: {LAST_UPDATED}",
                   style={"color": MUTED, "margin": "4px 0 0 0", "fontSize": "13px"}),
        ]),
        html.Button("⬇ Export to Excel", id="export-btn",
                    style={"backgroundColor": BLUE, "color": "#fff", "border": "none",
                           "borderRadius": "8px", "padding": "10px 20px", "cursor": "pointer",
                           "fontSize": "13px", "fontWeight": "600"}),
    ]),

    # Filters
    html.Div(style={"display": "flex", "gap": "16px", "marginBottom": "24px", "flexWrap": "wrap", "alignItems": "flex-end"}, children=[
        html.Div([
            html.Label("Year", style={"color": MUTED, "fontSize": "12px", "marginBottom": "4px", "display": "block"}),
            dcc.Dropdown(id="year-filter",
                options=[{"label": str(y), "value": y} for y in [2023, 2024]],
                value=2024, clearable=False,
                style={"width": "130px", "backgroundColor": CARD, "color": "#fff", "border": f"1px solid {CARD2}"}),
        ]),
        html.Div([
            html.Label("Department", style={"color": MUTED, "fontSize": "12px", "marginBottom": "4px", "display": "block"}),
            dcc.Dropdown(id="dept-filter",
                options=[{"label": "All Departments", "value": "All"}] +
                        [{"label": d, "value": d} for d in ["Sales","Marketing","Operations","HR","IT","Finance"]],
                value="All", clearable=False,
                style={"width": "190px", "backgroundColor": CARD, "color": "#fff", "border": f"1px solid {CARD2}"}),
        ]),
        html.Div([
            html.Label("Scenario", style={"color": MUTED, "fontSize": "12px", "marginBottom": "4px", "display": "block"}),
            dcc.Dropdown(id="scenario-filter",
                options=[{"label": "Base Case", "value": "base"},
                         {"label": "Bull Case (+7%)", "value": "bull"},
                         {"label": "Bear Case (-7%)", "value": "bear"}],
                value="base", clearable=False,
                style={"width": "175px", "backgroundColor": CARD, "color": "#fff", "border": f"1px solid {CARD2}"}),
        ]),
        html.Div([
            html.Label("Compare YoY", style={"color": MUTED, "fontSize": "12px", "marginBottom": "4px", "display": "block"}),
            dcc.Checklist(id="yoy-toggle",
                options=[{"label": "  Show 2023 overlay", "value": "yoy"}],
                value=[], style={"color": TEXT, "fontSize": "13px"}),
        ]),
    ]),

    # KPI Cards
    html.Div(id="kpi-cards", style={"display": "flex", "gap": "14px", "marginBottom": "20px", "flexWrap": "wrap"}),

    # Row 1: Budget vs Actuals + Dept Pie
    html.Div(style={"display": "grid", "gridTemplateColumns": "2fr 1fr", "gap": "16px", "marginBottom": "16px"}, children=[
        card([card_title("Revenue — Budget vs Actuals + Forecast"),
              dcc.Graph(id="budget-actuals-chart", config=GRAPH_CFG)]),
        card([card_title("Department Expense Split"),
              dcc.Graph(id="dept-pie-chart", config=GRAPH_CFG)]),
    ]),

    # Row 2: Waterfall P&L + EBITDA Margin
    html.Div(style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px", "marginBottom": "16px"}, children=[
        card([card_title("P&L Waterfall (Full Year)"),
              dcc.Graph(id="waterfall-chart", config=GRAPH_CFG)]),
        card([card_title("EBITDA Margin % by Month"),
              dcc.Graph(id="ebitda-chart", config=GRAPH_CFG)]),
    ]),

    # Row 3: Cash Flow + AR/AP Aging
    html.Div(style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px", "marginBottom": "16px"}, children=[
        card([card_title("Cash Flow by Month"),
              dcc.Graph(id="cashflow-chart", config=GRAPH_CFG)]),
        card([card_title("AR/AP Aging — DSO vs DPO"),
              dcc.Graph(id="arap-chart", config=GRAPH_CFG)]),
    ]),

    # Row 4: Headcount + Revenue per Employee
    html.Div(style={"display": "grid", "gridTemplateColumns": "1fr 1fr", "gap": "16px", "marginBottom": "16px"}, children=[
        card([card_title("Headcount by Department"),
              dcc.Graph(id="headcount-chart", config=GRAPH_CFG)]),
        card([card_title("Revenue per Employee & Cost per Head"),
              dcc.Graph(id="rpe-chart", config=GRAPH_CFG)]),
    ]),

    # Row 5: P&L Table
    card([
        card_title("Monthly P&L Summary Table"),
        html.Div(id="pl-table"),
    ], style_extra={"marginBottom": "16px"}),

    # Row 6: Commentary
    card([
        card_title("CFO Commentary"),
        html.Div(style={"display": "flex", "gap": "12px", "alignItems": "flex-start"}, children=[
            dcc.Textarea(id="commentary-box",
                placeholder="Add your monthly commentary here — highlights, risks, actions...",
                style={"flex": 1, "backgroundColor": CARD2, "color": TEXT, "border": f"1px solid #334155",
                       "borderRadius": "8px", "padding": "12px", "fontSize": "13px",
                       "resize": "vertical", "minHeight": "100px", "fontFamily": "'Segoe UI', sans-serif"}),
            html.Button("Save Note", id="save-note-btn",
                style={"backgroundColor": GREEN, "color": "#fff", "border": "none",
                       "borderRadius": "8px", "padding": "10px 16px", "cursor": "pointer",
                       "fontSize": "13px", "fontWeight": "600", "whiteSpace": "nowrap"}),
        ]),
        html.P(id="note-saved-msg", style={"color": GREEN, "fontSize": "12px", "margin": "8px 0 0 0"}),
    ]),

    html.P("Built with Python · Plotly Dash · Portfolio Project — Abhishek Singh | MBA Finance",
           style={"color": "#2d3748", "fontSize": "12px", "textAlign": "center", "marginTop": "32px"}),
])


# ── Callbacks ─────────────────────────────────────────────────────────────────

@app.callback(Output("kpi-cards", "children"), Input("year-filter", "value"))
def update_kpis(year):
    d = pl_df[pl_df["Year"] == year]
    prev = pl_df[pl_df["Year"] == year - 1]
    hc = hc_df[hc_df["Year"] == year]
    ar = ar_df[ar_df["Year"] == year]

    total_rev   = d["Actual_Revenue"].sum()
    total_gp    = d["Actual_GrossProfit"].sum()
    total_ebitda = d["Actual_EBITDA"].sum()
    bud_rev     = d["Budget_Revenue"].sum()
    bud_ebitda  = d["Budget_EBITDA"].sum()
    prev_rev    = prev["Actual_Revenue"].sum() if len(prev) else total_rev
    yoy         = (total_rev - prev_rev) / prev_rev * 100 if prev_rev else 0
    gm_pct      = total_gp / total_rev * 100 if total_rev else 0
    ebitda_pct  = total_ebitda / total_rev * 100 if total_rev else 0
    total_hc    = hc.groupby("Department")["Headcount"].last().sum()
    rev_per_emp = total_rev / total_hc if total_hc else 0
    avg_dso     = ar["DSO"].mean()

    rev_color, rev_icon   = rag(total_rev, bud_rev, "above")
    ebit_color, ebit_icon = rag(total_ebitda, bud_ebitda, "above")

    cards_data = [
        ("Total Revenue", fmt(total_rev), f"{yoy:+.1f}% YoY", rev_color, rev_icon),
        ("Gross Margin", f"{gm_pct:.1f}%", "of Revenue", "#00C49F", "●"),
        ("EBITDA", fmt(total_ebitda), f"Margin {ebitda_pct:.1f}%", ebit_color, ebit_icon),
        ("Rev vs Budget", f"{((total_rev-bud_rev)/bud_rev*100):+.1f}%", "variance to plan", rev_color, rev_icon),
        ("Revenue / Head", fmt(rev_per_emp), f"{int(total_hc)} employees", CYAN, "●"),
        ("Avg DSO", f"{avg_dso:.0f} days", "days sales outstanding", AMBER if avg_dso > 45 else GREEN, "●"),
    ]

    return [
        html.Div(style={
            "backgroundColor": CARD, "borderRadius": "12px", "padding": "18px 20px",
            "flex": "1", "minWidth": "150px", "borderTop": f"3px solid {color}"
        }, children=[
            html.P(label, style={"color": MUTED, "fontSize": "11px", "margin": "0 0 6px 0",
                                  "textTransform": "uppercase", "letterSpacing": "0.06em"}),
            html.Div(style={"display": "flex", "alignItems": "baseline", "gap": "6px"}, children=[
                html.Span(icon, style={"color": color, "fontSize": "16px"}),
                html.H2(value, style={"color": "#fff", "fontSize": "22px", "margin": 0, "fontWeight": "700"}),
            ]),
            html.P(sub, style={"color": color, "fontSize": "12px", "margin": "4px 0 0 0"}),
        ])
        for label, value, sub, color, icon in cards_data
    ]


@app.callback(
    Output("budget-actuals-chart", "figure"),
    [Input("year-filter", "value"), Input("scenario-filter", "value"), Input("yoy-toggle", "value")],
)
def update_budget_actuals(year, scenario, yoy):
    d = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    fcast = generate_forecast(pl_df, year, scenario)

    fig = go.Figure()

    if "yoy" in yoy:
        prev = pl_df[pl_df["Year"] == year - 1].sort_values("Month_Num")
        fig.add_scatter(x=prev["Month"], y=prev["Actual_Revenue"], name=f"{year-1} Actual",
                        mode="lines", line=dict(color="#475569", dash="dot", width=1.5))

    fig.add_bar(x=d["Month"], y=d["Budget_Revenue"], name="Budget", marker_color="#2d3748", opacity=0.85)
    fig.add_bar(x=d["Month"], y=d["Actual_Revenue"], name="Actual", marker_color=BLUE, opacity=0.9)

    if not fcast.empty:
        sc_color = {"base": AMBER, "bull": GREEN, "bear": RED}[scenario]
        fig.add_scatter(x=fcast["Month"], y=fcast["Forecast_Revenue"],
                        name=f"Forecast ({scenario.title()})", mode="lines+markers",
                        line=dict(color=sc_color, width=2.5, dash="dash"),
                        marker=dict(size=8, symbol="diamond"))

    variance = d["Actual_Revenue"] - d["Budget_Revenue"]
    fig.add_scatter(x=d["Month"], y=variance, name="Variance $", mode="lines+markers",
                    line=dict(color="#a78bfa", width=1.5), marker=dict(size=5), yaxis="y2")

    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, barmode="group", height=290,
        yaxis=dict(gridcolor="#1e293b", tickprefix="$", tickformat=",.0f"),
        yaxis2=dict(overlaying="y", side="right", showgrid=False,
                    tickprefix="$", tickformat=",.0f", title="Variance"))
    return fig


@app.callback(Output("waterfall-chart", "figure"), Input("year-filter", "value"))
def update_waterfall(year):
    d = pl_df[pl_df["Year"] == year]
    revenue    = d["Actual_Revenue"].sum()
    cogs       = d["Actual_COGS"].sum()
    gp         = d["Actual_GrossProfit"].sum()
    opex       = d["Actual_OpEx"].sum()
    ebitda     = d["Actual_EBITDA"].sum()

    labels  = ["Revenue", "COGS", "Gross Profit", "OpEx", "EBITDA"]
    measure = ["absolute", "relative", "total", "relative", "total"]
    values  = [revenue, -cogs, gp, -opex, ebitda]
    colors  = [BLUE, RED, GREEN, RED, GREEN if ebitda > 0 else RED]

    fig = go.Figure(go.Waterfall(
        orientation="v", measure=measure,
        x=labels, y=values,
        texttemplate="%{y:$,.0f}",
        textposition="outside",
        connector=dict(line=dict(color="#334155", width=1)),
        increasing=dict(marker_color=GREEN),
        decreasing=dict(marker_color=RED),
        totals=dict(marker_color=BLUE),
    ))
    fig.update_layout(**LAYOUT_BASE, height=290,
        yaxis=dict(gridcolor="#1e293b", tickprefix="$", tickformat=",.0f"),
        showlegend=False)
    return fig


@app.callback(
    Output("dept-pie-chart", "figure"),
    [Input("year-filter", "value"), Input("dept-filter", "value")],
)
def update_dept_pie(year, dept):
    clrs = [BLUE, PURPLE, GREEN, AMBER, RED, CYAN]
    d = dept_df[dept_df["Year"] == year]

    # All departments → donut pie
    if dept == "All":
        grouped = d.groupby("Department")["Actual_Expense"].sum().reset_index()
        fig = go.Figure(go.Pie(
            labels=grouped["Department"], values=grouped["Actual_Expense"],
            hole=0.55, marker=dict(colors=clrs),
            textfont=dict(size=11), showlegend=True,
            hovertemplate="%{label}: $%{value:,.0f}<extra></extra>",
        ))
        fig.update_layout(**LAYOUT_BASE, legend=LEGEND_V, height=290)

    # Single department → monthly bar showing Budget vs Actual
    else:
        sub = d[d["Department"] == dept].sort_values("Month_Num")
        fig = go.Figure()
        fig.add_bar(x=sub["Month"], y=sub["Budget_Expense"], name="Budget",
                    marker_color="#2d3748", opacity=0.85)
        fig.add_bar(x=sub["Month"], y=sub["Actual_Expense"], name="Actual",
                    marker_color=PURPLE, opacity=0.9)
        fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, barmode="group", height=290,
            yaxis=dict(gridcolor="#1e293b", tickprefix="$", tickformat=",.0f"),
            title=dict(text=f"{dept} — Budget vs Actual", font=dict(color=TEXT, size=12)))

    return fig


@app.callback(Output("ebitda-chart", "figure"),
              [Input("year-filter", "value"), Input("yoy-toggle", "value")])
def update_ebitda(year, yoy):
    d = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    actual_m = (d["Actual_EBITDA"] / d["Actual_Revenue"] * 100).round(1)
    budget_m = (d["Budget_EBITDA"] / d["Budget_Revenue"] * 100).round(1)

    fig = go.Figure()
    if "yoy" in yoy:
        prev = pl_df[pl_df["Year"] == year - 1].sort_values("Month_Num")
        prev_m = (prev["Actual_EBITDA"] / prev["Actual_Revenue"] * 100).round(1)
        fig.add_scatter(x=prev["Month"], y=prev_m, name=f"{year-1} Actual",
                        mode="lines", line=dict(color="#475569", dash="dot", width=1.5))

    fig.add_scatter(x=d["Month"], y=budget_m, name="Budget %", mode="lines",
                    line=dict(color="#475569", dash="dash", width=1.5))
    fig.add_scatter(x=d["Month"], y=actual_m, name="Actual %", mode="lines+markers",
                    line=dict(color=GREEN, width=2.5), marker=dict(size=7),
                    fill="tozeroy", fillcolor="rgba(16,185,129,0.07)")

    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, height=265,
        yaxis=dict(gridcolor="#1e293b", ticksuffix="%"),
        xaxis=dict(gridcolor="#1e293b"))
    return fig


@app.callback(Output("cashflow-chart", "figure"), Input("year-filter", "value"))
def update_cashflow(year):
    d = cf_df[cf_df["Year"] == year].sort_values("Month_Num")
    fig = go.Figure()
    fig.add_bar(x=d["Month"], y=d["Operating"], name="Operating", marker_color=BLUE)
    fig.add_bar(x=d["Month"], y=d["Investing"], name="Investing", marker_color=RED)
    fig.add_bar(x=d["Month"], y=d["Financing"], name="Financing", marker_color=AMBER)
    fig.add_scatter(x=d["Month"], y=d["Net_Cash"], name="Net Cash",
                    mode="lines+markers", line=dict(color=GREEN, width=2.5), marker=dict(size=7))
    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, barmode="relative", height=265,
        yaxis=dict(gridcolor="#1e293b", tickprefix="$", tickformat=",.0f"))
    return fig


@app.callback(Output("arap-chart", "figure"), Input("year-filter", "value"))
def update_arap(year):
    d = ar_df[ar_df["Year"] == year].sort_values("Month_Num")
    fig = go.Figure()
    fig.add_scatter(x=d["Month"], y=d["DSO"], name="DSO (Days)", mode="lines+markers",
                    line=dict(color=BLUE, width=2.5), marker=dict(size=7))
    fig.add_scatter(x=d["Month"], y=d["DPO"], name="DPO (Days)", mode="lines+markers",
                    line=dict(color=AMBER, width=2.5), marker=dict(size=7))
    fig.add_scatter(x=d["Month"], y=d["CCC"], name="CCC (Days)", mode="lines",
                    line=dict(color=PURPLE, width=1.5, dash="dot"))
    fig.add_hline(y=45, line_dash="dash", line_color=RED, opacity=0.4,
                  annotation_text="DSO Target: 45d", annotation_font_color=RED)
    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, height=265,
        yaxis=dict(gridcolor="#1e293b", ticksuffix=" d"))
    return fig


@app.callback(Output("headcount-chart", "figure"),
              [Input("year-filter", "value"), Input("dept-filter", "value")])
def update_headcount(year, dept):
    dept_monthly = hc_df[hc_df["Year"] == year].groupby(["Department", "Month", "Month_Num"])["Headcount"].sum().reset_index()
    clrs = [BLUE, PURPLE, GREEN, AMBER, RED, CYAN]
    fig = go.Figure()
    for idx, dep in enumerate(["Sales","Marketing","Operations","HR","IT","Finance"]):
        sub = dept_monthly[dept_monthly["Department"] == dep].sort_values("Month_Num")
        fig.add_bar(x=sub["Month"], y=sub["Headcount"], name=dep,
                    marker_color=clrs[idx % len(clrs)])
    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, barmode="stack", height=265,
        yaxis=dict(gridcolor="#1e293b", title="Headcount"))
    return fig


@app.callback(Output("rpe-chart", "figure"), Input("year-filter", "value"))
def update_rpe(year):
    pl  = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    hc  = hc_df[hc_df["Year"] == year].groupby(["Month_Num","Month"])["Headcount"].sum().reset_index()
    hc2 = hc_df[hc_df["Year"] == year].groupby(["Month_Num","Month"])["Total_Cost"].sum().reset_index()
    merged = pl.merge(hc, on=["Month_Num"]).merge(hc2, on=["Month_Num"])
    merged["Rev_per_Emp"] = (merged["Actual_Revenue"] / merged["Headcount"]).round(0)
    merged["Cost_per_Emp"] = (merged["Total_Cost"] / merged["Headcount"]).round(0)

    fig = go.Figure()
    fig.add_bar(x=merged["Month_x"], y=merged["Rev_per_Emp"], name="Revenue / Head",
                marker_color=BLUE, yaxis="y")
    fig.add_scatter(x=merged["Month_x"], y=merged["Cost_per_Emp"], name="Cost / Head",
                    mode="lines+markers", line=dict(color=RED, width=2), marker=dict(size=6), yaxis="y2")
    fig.update_layout(**LAYOUT_BASE, legend=LEGEND_H, height=265,
        yaxis=dict(gridcolor="#1e293b", tickprefix="$", tickformat=",.0f"),
        yaxis2=dict(overlaying="y", side="right", showgrid=False,
                    tickprefix="$", tickformat=",.0f"))
    return fig


@app.callback(Output("pl-table", "children"), Input("year-filter", "value"))
def update_pl_table(year):
    d = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    rows = []
    for _, r in d.iterrows():
        var_pct = (r["Actual_Revenue"] - r["Budget_Revenue"]) / r["Budget_Revenue"] * 100
        gm      = r["Actual_GrossProfit"] / r["Actual_Revenue"] * 100
        ebitda_m = r["Actual_EBITDA"] / r["Actual_Revenue"] * 100
        rows.append({
            "Month": r["Month"],
            "Budget Rev": fmt(r["Budget_Revenue"]),
            "Actual Rev": fmt(r["Actual_Revenue"]),
            "Var %": f"{var_pct:+.1f}%",
            "Gross Profit": fmt(r["Actual_GrossProfit"]),
            "GM %": f"{gm:.1f}%",
            "OpEx": fmt(r["Actual_OpEx"]),
            "EBITDA": fmt(r["Actual_EBITDA"]),
            "EBITDA %": f"{ebitda_m:.1f}%",
        })
    tbl = pd.DataFrame(rows)
    return dash_table.DataTable(
        data=tbl.to_dict("records"),
        columns=[{"name": c, "id": c} for c in tbl.columns],
        style_table={"overflowX": "auto"},
        style_cell={"backgroundColor": CARD, "color": "#94a3b8", "border": f"1px solid {CARD2}",
                    "padding": "10px 14px", "fontSize": "13px", "textAlign": "right"},
        style_header={"backgroundColor": DARK, "color": TEXT, "fontWeight": "bold",
                      "border": f"1px solid {CARD2}", "textAlign": "center"},
        style_data_conditional=[
            {"if": {"filter_query": "{Var %} contains '+'", "column_id": "Var %"}, "color": GREEN},
            {"if": {"filter_query": "{Var %} contains '-'", "column_id": "Var %"}, "color": RED},
        ],
        page_size=12,
    )


@app.callback(Output("download-excel", "data"), Input("export-btn", "n_clicks"),
              State("year-filter", "value"), prevent_initial_call=True)
def export_excel(n, year):
    d = pl_df[pl_df["Year"] == year].sort_values("Month_Num")
    rows = []
    for _, r in d.iterrows():
        rows.append({
            "Month": r["Month"], "Year": year,
            "Budget Revenue": r["Budget_Revenue"], "Actual Revenue": r["Actual_Revenue"],
            "Revenue Variance": r["Actual_Revenue"] - r["Budget_Revenue"],
            "Budget COGS": r["Budget_COGS"], "Actual COGS": r["Actual_COGS"],
            "Gross Profit": r["Actual_GrossProfit"],
            "GM %": round(r["Actual_GrossProfit"] / r["Actual_Revenue"] * 100, 1),
            "Budget OpEx": r["Budget_OpEx"], "Actual OpEx": r["Actual_OpEx"],
            "EBITDA": r["Actual_EBITDA"],
            "EBITDA %": round(r["Actual_EBITDA"] / r["Actual_Revenue"] * 100, 1),
        })
    df_out = pd.DataFrame(rows)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df_out.to_excel(writer, index=False, sheet_name=f"P&L {year}")
        dept_df[dept_df["Year"] == year].to_excel(writer, index=False, sheet_name="Dept Expenses")
        hc_df[hc_df["Year"] == year].to_excel(writer, index=False, sheet_name="Headcount")
        ar_df[ar_df["Year"] == year].to_excel(writer, index=False, sheet_name="AR AP")
    buf.seek(0)
    return dcc.send_bytes(buf.read(), filename=f"FPA_Dashboard_{year}.xlsx")


@app.callback(Output("note-saved-msg", "children"),
              Input("save-note-btn", "n_clicks"),
              State("commentary-box", "value"), prevent_initial_call=True)
def save_note(n, text):
    if text:
        ts = datetime.now().strftime("%H:%M")
        return f"✓ Note saved at {ts}"
    return "Nothing to save."


if __name__ == "__main__":
    app.run(debug=True)
