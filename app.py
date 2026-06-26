#Import Libraries
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from dash import Dash, html, dcc, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# DATA PREPARATION
df = pd.read_csv("Sample - Superstore.csv",  encoding='cp1252')

df["Order Date"] = pd.to_datetime(df["Order Date"])
df["Ship Date"] = pd.to_datetime(df["Ship Date"])

df["Shipping_Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
df["Profit_Margin"] = np.where(df["Sales"] != 0,
                               (df["Profit"] / df["Sales"]) * 100,
                               0)

df["Year_Month"] = df["Order Date"].dt.to_period("M").astype(str)

# STATIC VISUALS
Path("assets").mkdir(exist_ok=True)

plt.figure(figsize=(8,5))
sns.histplot(df["Profit"], kde=True)
plt.axvline(0, color="red", linestyle="--", label="Break-even")
plt.title("Profit Distribution")
plt.xlabel("Profit ($)")
plt.ylabel("Frequency")
plt.legend()
plt.tight_layout()
plt.savefig("assets/profit_distribution.png")
plt.close()

avg_profit = df.groupby("Sub-Category")["Profit"].mean().sort_values()
colors = ["red" if x < 0 else "green" for x in avg_profit]

plt.figure(figsize=(10,7))
plt.barh(avg_profit.index, avg_profit.values, color=colors)
plt.title("Average Profit by Sub-Category")
plt.xlabel("Average Profit ($)")
plt.ylabel("Sub-Category")
plt.tight_layout()
plt.savefig("assets/subcategory_profit.png")
plt.close()

plt.figure(figsize=(8,6))
sns.heatmap(
    df[["Sales","Quantity","Discount","Profit"]].corr(),
    annot=True,
    cmap="coolwarm"
)
plt.title("Correlation Heatmap")
plt.tight_layout()
plt.savefig("assets/correlation_heatmap.png")
plt.close()

# DASH APP

app = Dash(__name__, external_stylesheets=[dbc.themes.FLATLY])

app.layout = dbc.Container([

    dbc.Row([
        dbc.Col([
            html.H1("SuperStore Executive Analytics Dashboard"),
            html.H5("Student Number: 402502458"),
            html.P(
                "Executive decision-support dashboard analysing profitability, "
                "regional performance, discount strategy and customer behaviour."
            )
        ])
    ]),

    html.Hr(),

    dbc.Row([

        #Region Dropdown Filter
        dbc.Col([
            html.Label("Region"),
            dcc.Dropdown(
                id="region_filter",
                options=[{"label":"All Regions","value":"All"}] +
                        [{"label":x,"value":x}
                         for x in sorted(df["Region"].unique())],
                value="All"
            )
        ], md=4),

        #Category dropdown filter
        dbc.Col([
            html.Label("Category"),
            dcc.Dropdown(
                id="category_filter",
                options=[{"label":"All Categories","value":"All"}] +
                        [{"label":x,"value":x}
                         for x in sorted(df["Category"].unique())],
                value="All"
            )
        ], md=4),

        #DateTime Picker
        dbc.Col([
            html.Label("Date Range"),
            dcc.DatePickerRange(
                id="date_filter",
                start_date=df["Order Date"].min(),
                end_date=df["Order Date"].max()
            )
        ], md=4)
    ]),

    html.Br(),

    #KPI Cards - Sales, Profit, Orders and Profit Margin

    dbc.Row([
        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("💰 Total Sales"),
            html.H2(id="sales_kpi")
        ]), className="shadow-sm")),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("📈 Total Profit"),
            html.H2(id="profit_kpi")
        ]), className="shadow-sm")),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("🎯 Avg Profit Margin"),
            html.H2(id="margin_kpi")
        ]), className="shadow-sm")),

        dbc.Col(dbc.Card(dbc.CardBody([
            html.H6("🛒 Orders"),
            html.H2(id="orders_kpi")
        ]), className="shadow-sm"))
    ]),

    html.Br(),

    dbc.Tabs([

        dbc.Tab(label="Executive Overview", children=[
            dcc.Graph(id="sales_profit_scatter"),
            dcc.Graph(id="monthly_trend")
        ]),

        dbc.Tab(label="Product Performance", children=[
            dcc.Graph(id="discount_profit_chart"),

            html.Br(),
            html.H4("Profit Distribution"),
            html.Img(src="/assets/profit_distribution.png",
                     style={"width":"80%"}),
            html.P(
                "Loss-making transactions appear to the left of the break-even line."
            ),

            html.Br(),
            html.H4("Average Profit by Sub-Category"),
            html.Img(src="/assets/subcategory_profit.png",
                     style={"width":"90%"}),
            html.P(
                "Negative values highlight product groups requiring review."
            )
        ]),

        dbc.Tab(label="Regional Performance", children=[
            dcc.Graph(id="regional_chart")
        ]),

        dbc.Tab(label="Business Insights", children=[

            html.H4("Correlation Analysis"),
            html.Img(src="/assets/correlation_heatmap.png",
                     style={"width":"60%"}),

            html.Br(),
            html.H4("Executive Recommendations"),
            html.Div(id="recommendations")
        ])
    ]),

    html.Hr(),
    html.Footer(
        "SuperStore Executive Dashboard | Data Visualisation Assignment"
    )
], fluid=True)

@app.callback(
    #OUTPUTS (what the dashboard updates)
    # KPI card showing total Sales value
    Output("sales_kpi", "children"),

    # KPI card showing total Profit value
    Output("profit_kpi", "children"),

    # KPI card showing Profit Margin value
    Output("margin_kpi", "children"),

    # KPI card showing total number of Orders
    Output("orders_kpi", "children"),

    # Scatter plot showing relationship between Sales and Profit
    Output("sales_profit_scatter", "figure"),

    # Line/area chart showing sales or profit over time (monthly trend)
    Output("monthly_trend", "figure"),

    # Chart showing relationship between Discount and Profit
    Output("discount_profit_chart", "figure"),

    # Chart showing performance by region (e.g., bar chart)
    Output("regional_chart", "figure"),

    # Text-based insights or recommendations generated from filtered data
    Output("recommendations", "children"),

    #INPUTS (what triggers the callbacks)
    # Dropdown filter for selecting a region (e.g., East, West, etc.)
    Input("region_filter", "value"),

    # Dropdown filter for selecting product category
    Input("category_filter", "value"),

    # Start date of the selected date range
    Input("date_filter", "start_date"),

    # End date of the selected date range
    Input("date_filter", "end_date")
)

def update_dashboard(region, category, start_date, end_date):

    '''
    Updates KPI cards and all dashboard visualisations
    based on selected filters. SHandles empty datasets gracefully and supports
    region, category and date filtering.
    '''

    filtered = df[
        (df["Order Date"] >= start_date) &
        (df["Order Date"] <= end_date)
    ]

    if region != "All":
        filtered = filtered[filtered["Region"] == region]

    if category != "All":
        filtered = filtered[filtered["Category"] == category]

    if filtered.empty:
        empty = go.Figure()
        return "0","0","0%","0",empty,empty,empty,empty,"No data available."

    sales = filtered["Sales"].sum()
    profit = filtered["Profit"].sum()
    margin = filtered["Profit_Margin"].mean()
    orders = filtered["Order ID"].nunique()

    #scatter plot
    scatter = px.scatter(
        filtered,
        x="Sales",
        y="Profit",
        color="Segment",
        size="Quantity",
        hover_data=[
            "Product Name",
            "Category",
            "Sub-Category",
            "Discount",
            "Region"
        ],
        title="Sales vs Profit Analysis",
        labels={"Sales":"Sales ($)","Profit":"Profit ($)"}
    )

    monthly = filtered.groupby("Year_Month")[["Sales","Profit"]].sum().reset_index()

    trend = go.Figure()
    trend.add_trace(go.Scatter(
        x=monthly["Year_Month"],
        y=monthly["Sales"],
        mode="lines+markers",
        name="Sales"
    ))
    trend.add_trace(go.Scatter(
        x=monthly["Year_Month"],
        y=monthly["Profit"],
        mode="lines+markers",
        name="Profit"
    ))

    trend.update_layout(
        title="Monthly Sales & Profit Trends",
        xaxis_title="Year-Month",
        yaxis_title="Amount ($)",
        xaxis=dict(
            rangeslider=dict(visible=True),
            rangeselector=dict(
                buttons=[
                    dict(count=6, label="6M", step="month"),
                    dict(count=12, label="12M", step="month"),
                    dict(step="all", label="All Time")
                ]
            )
        )
    )

    discount_chart = px.scatter(
        filtered,
        x="Discount",
        y="Profit",
        color="Category",
        title="Discount vs Profit",
        labels={"Discount":"Discount","Profit":"Profit ($)"}
    )

    regional = filtered.groupby("Region")[["Sales","Profit"]].sum().reset_index()

    #Bar plot
    region_fig = px.bar(
        regional,
        x="Region",
        y=["Sales","Profit"],
        barmode="group",
        title="Regional Sales and Profit Comparison"
    )

    recommendations = html.Ul([
        html.Li("Review loss-making sub-categories."),
        html.Li("Reduce excessive discounting where margins are weak."),
        html.Li("Focus investment on high-profit regions."),
        html.Li("Monitor customer segments with low profitability.")
    ])

    return (
        f"${sales:,.0f}",
        f"${profit:,.0f}",
        f"{margin:.2f}%",
        f"{orders:,}",
        scatter,
        trend,
        discount_chart,
        region_fig,
        recommendations
    )

#Runs/Display Dashboard
if __name__ == "__main__":
    app.run(debug=True)
