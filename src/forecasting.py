import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def prepare_monthly_series(grand_total: pd.DataFrame) -> pd.Series:
    """
    Prepare a monthly time series from the grand total visitor arrivals dataset.
    """
    df = grand_total.copy()
    df["date"] = pd.to_datetime(df["date"])

    monthly_series = (
        df.sort_values("date")
        .set_index("date")["visitor_arrivals"]
        .asfreq("MS")
    )

    return monthly_series


def forecast_visitors(grand_total: pd.DataFrame, months_ahead: int = 12) -> pd.DataFrame:
    """
    Forecast future visitor arrivals using Holt-Winters Exponential Smoothing.
    """
    series = prepare_monthly_series(grand_total)

    # On entraîne surtout sur la période récente post-COVID pour éviter que 2020-2021 écrase la prévision
    training_series = series[series.index >= "2022-01-01"].dropna()

    model = ExponentialSmoothing(
        training_series,
        trend="add",
        seasonal="add",
        seasonal_periods=12
    )

    fitted_model = model.fit(optimized=True)
    forecast_values = fitted_model.forecast(months_ahead)

    forecast_df = pd.DataFrame({
        "date": forecast_values.index,
        "forecast_visitor_arrivals": forecast_values.values
    })

    forecast_df["year"] = forecast_df["date"].dt.year
    forecast_df["month"] = forecast_df["date"].dt.month

    return forecast_df
