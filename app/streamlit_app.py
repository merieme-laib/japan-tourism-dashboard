from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st


st.set_page_config(
    page_title="Japan Tourism Analytics Dashboard",
    page_icon="🇯🇵",
    layout="wide"
)


@st.cache_data
def load_data():
    if Path("data/processed").exists():
        data_dir = Path("data/processed")
    elif Path("../data/processed").exists():
        data_dir = Path("../data/processed")
    else:
        raise FileNotFoundError("Cannot find data/processed folder.")

    grand_total = pd.read_csv(data_dir / "japan_tourism_grand_total.csv")
    country_total = pd.read_csv(data_dir / "japan_tourism_country_total.csv")
    monthly_long = pd.read_csv(data_dir / "japan_tourism_monthly_long.csv")

    for df in [grand_total, country_total, monthly_long]:
        df["date"] = pd.to_datetime(df["date"])

    return grand_total, country_total, monthly_long


grand_total, country_total, monthly_long = load_data()

months_per_year = grand_total.groupby("year")["month"].nunique()
complete_years = months_per_year[months_per_year == 12].index.tolist()
latest_complete_year = max(complete_years)

annual_visitors = (
    grand_total[grand_total["year"].isin(complete_years)]
    .groupby("year", as_index=False)["visitor_arrivals"]
    .sum()
)

st.title("🇯🇵 Japan Tourism Analytics Dashboard")

st.markdown(
    """
    This dashboard analyzes inbound tourism trends in Japan using historical visitor arrival data.
    It highlights long-term growth, COVID-19 impact, recovery patterns, seasonality, and country-level trends.
    """
)

st.sidebar.title("Filters")

min_year = int(min(complete_years))
max_year = int(max(complete_years))

selected_year_range = st.sidebar.slider(
    "Select year range",
    min_value=min_year,
    max_value=max_year,
    value=(2010, max_year)
)

filtered_annual = annual_visitors[
    annual_visitors["year"].between(selected_year_range[0], selected_year_range[1])
]

st.header("Overview")

total_visitors = int(filtered_annual["visitor_arrivals"].sum())
best_year_row = filtered_annual.loc[filtered_annual["visitor_arrivals"].idxmax()]
best_year = int(best_year_row["year"])
best_year_visitors = int(best_year_row["visitor_arrivals"])

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total visitors",
    f"{total_visitors:,}"
)

col2.metric(
    "Best year",
    str(best_year)
)

col3.metric(
    "Visitors in best year",
    f"{best_year_visitors:,}"
)

fig_annual = px.line(
    filtered_annual,
    x="year",
    y="visitor_arrivals",
    markers=True,
    title="Annual Visitor Arrivals to Japan"
)

fig_annual.update_layout(
    xaxis_title="Year",
    yaxis_title="Visitor Arrivals"
)

st.plotly_chart(fig_annual, use_container_width=True)


st.header("COVID-19 Impact and Recovery")

covid_data = annual_visitors[
    annual_visitors["year"].between(2018, latest_complete_year)
].copy()

covid_data["visitor_arrivals_millions"] = covid_data["visitor_arrivals"] / 1_000_000

fig_covid = px.bar(
    covid_data,
    x="year",
    y="visitor_arrivals_millions",
    title="COVID-19 Impact on Visitor Arrivals to Japan",
    text_auto=".2f"
)

fig_covid.update_layout(
    xaxis_title="Year",
    yaxis_title="Visitor Arrivals (millions)"
)

st.plotly_chart(fig_covid, use_container_width=True)


if 2019 in annual_visitors["year"].values:
    visitors_2019 = annual_visitors.loc[
        annual_visitors["year"] == 2019,
        "visitor_arrivals"
    ].iloc[0]

    recovery = annual_visitors[annual_visitors["year"] >= 2019].copy()
    recovery["recovery_rate_vs_2019"] = (
        recovery["visitor_arrivals"] / visitors_2019 * 100
    )

    fig_recovery = px.line(
        recovery,
        x="year",
        y="recovery_rate_vs_2019",
        markers=True,
        title="Tourism Recovery Compared to 2019"
    )

    fig_recovery.add_hline(
        y=100,
        line_dash="dash",
        annotation_text="2019 level"
    )

    fig_recovery.update_layout(
        xaxis_title="Year",
        yaxis_title="Recovery Rate (%)"
    )

    st.plotly_chart(fig_recovery, use_container_width=True)


st.header("Top Visitor Origins")

selected_top_year = st.selectbox(
    "Select a year for top countries",
    options=complete_years,
    index=len(complete_years) - 1
)

top_countries = (
    country_total[country_total["year"] == selected_top_year]
    .groupby("country_area", as_index=False)["visitor_arrivals"]
    .sum()
    .sort_values("visitor_arrivals", ascending=False)
    .head(10)
)

fig_top = px.bar(
    top_countries,
    x="visitor_arrivals",
    y="country_area",
    orientation="h",
    title=f"Top 10 Visitor Origins to Japan in {selected_top_year}",
    text_auto=True
)

fig_top.update_layout(
    xaxis_title="Visitor Arrivals",
    yaxis_title="Country / Area",
    yaxis={"categoryorder": "total ascending"}
)

st.plotly_chart(fig_top, use_container_width=True)


st.header("Country Explorer")

countries = sorted(country_total["country_area"].dropna().unique())

default_countries = [
    country for country in ["South Korea", "China", "Taiwan", "United States", "France"]
    if country in countries
]

selected_countries = st.multiselect(
    "Select countries / areas",
    options=countries,
    default=default_countries
)

if selected_countries:
    country_comparison = (
        country_total[
            (country_total["country_area"].isin(selected_countries))
            & (country_total["year"].isin(complete_years))
        ]
        .groupby(["year", "country_area"], as_index=False)["visitor_arrivals"]
        .sum()
    )

    fig_country = px.line(
        country_comparison,
        x="year",
        y="visitor_arrivals",
        color="country_area",
        markers=True,
        title="Visitor Arrivals to Japan by Country / Area"
    )

    fig_country.update_layout(
        xaxis_title="Year",
        yaxis_title="Visitor Arrivals"
    )

    st.plotly_chart(fig_country, use_container_width=True)
else:
    st.info("Select at least one country or area to display the chart.")


st.header("Seasonality")

seasonality = (
    grand_total[grand_total["year"].isin(complete_years)]
    .groupby("month", as_index=False)["visitor_arrivals"]
    .mean()
)

seasonality["visitor_arrivals_millions"] = seasonality["visitor_arrivals"] / 1_000_000

fig_seasonality = px.bar(
    seasonality,
    x="month",
    y="visitor_arrivals_millions",
    title="Average Monthly Seasonality of Visitor Arrivals to Japan",
    text_auto=".2f"
)

fig_seasonality.update_layout(
    xaxis_title="Month",
    yaxis_title="Average Visitor Arrivals (millions)"
)

st.plotly_chart(fig_seasonality, use_container_width=True)

st.header("Forecasting")

st.markdown(
    """
    This section estimates future visitor arrivals using a Holt-Winters time series model.
    The model is trained on recent post-COVID data to better reflect the current tourism recovery trend.
    """
)

try:
    import sys
    from pathlib import Path

    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.append(str(project_root))

    from src.forecasting import forecast_visitors

    months_ahead = st.slider(
        "Number of months to forecast",
        min_value=3,
        max_value=24,
        value=12
    )

    forecast_df = forecast_visitors(grand_total, months_ahead=months_ahead)

    recent_history = grand_total[
        grand_total["date"] >= "2022-01-01"
    ][["date", "visitor_arrivals"]].copy()

    recent_history["type"] = "Historical"
    recent_history = recent_history.rename(
        columns={"visitor_arrivals": "visitors"}
    )

    forecast_plot = forecast_df.rename(
        columns={"forecast_visitor_arrivals": "visitors"}
    )
    forecast_plot["type"] = "Forecast"

    combined_forecast = pd.concat(
        [
            recent_history[["date", "visitors", "type"]],
            forecast_plot[["date", "visitors", "type"]]
        ],
        ignore_index=True
    )

    fig_forecast = px.line(
        combined_forecast,
        x="date",
        y="visitors",
        color="type",
        markers=True,
        title="Visitor Arrivals Forecast"
    )

    fig_forecast.update_layout(
        xaxis_title="Date",
        yaxis_title="Visitor Arrivals"
    )

    st.plotly_chart(fig_forecast, use_container_width=True)

    st.dataframe(forecast_df)

except Exception as e:
    st.error(f"Forecasting section could not be loaded: {e}")

st.caption(
    "Data source: Japan Tourism Marketing / JNTO inbound tourism statistics. "
    "Processed with Python, pandas, Plotly and Streamlit."
)
