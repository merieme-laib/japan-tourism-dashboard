# Japan Tourism Analytics Dashboard 🇯🇵

An interactive data analytics dashboard that explores inbound tourism trends in Japan using historical visitor arrival data.

This project analyzes monthly visitor arrivals to Japan by country and region, highlights the impact of COVID-19, studies post-pandemic recovery, identifies seasonal patterns, and provides a simple tourism forecasting model.

## Project Overview

Japan's tourism industry has experienced major changes over the last decades, especially with the strong growth before 2020, the collapse during the COVID-19 pandemic, and the recovery after border restrictions were lifted.

The goal of this project is to answer questions such as:

* How has inbound tourism to Japan evolved over time?
* What was the impact of COVID-19 on visitor arrivals?
* Has tourism recovered compared to the 2019 pre-pandemic level?
* Which countries and regions send the most visitors to Japan?
* What are the strongest seasonal patterns?
* Can we forecast future visitor arrivals?

## Dashboard Preview

### Overview

![Dashboard Overview](images/dashboard_overview.png)

### COVID-19 Impact and Recovery

![COVID Recovery](images/covid_recovery.png)

### Country Explorer

![Country Explorer](images/country_explorer.png)

### Forecasting

![Forecasting](images/forecasting.png)

## Features

* Data cleaning with Python and pandas
* Exploratory data analysis in Jupyter Notebook
* Interactive dashboard built with Streamlit
* Long-term tourism trend analysis
* COVID-19 impact analysis
* Tourism recovery comparison against 2019
* Country-level visitor comparison
* Monthly seasonality analysis
* Visitor arrival forecasting using Holt-Winters Exponential Smoothing

## Dataset

The dataset comes from Japan Tourism Marketing / JNTO inbound tourism statistics.

The raw Excel file contains historical monthly inbound visitor arrivals to Japan from 1996 to 2026.

Because raw and processed data files can be large, they are not included directly in this repository.

To reproduce the project, download the raw Excel file and place it in:

```text
data/raw/japan_inbound_tourism_history.xlsx
```

Then run the cleaning script:

```bash
python3 src/data_cleaning.py
```

This will generate the cleaned CSV files in:

```text
data/processed/
```

The generated files are:

```text
japan_tourism_monthly_long.csv
japan_tourism_country_total.csv
japan_tourism_grand_total.csv
```

## Project Structure

```text
japan-tourism-dashboard/
│
├── app/
│   └── streamlit_app.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── images/
│   ├── dashboard_overview.png
│   ├── covid_recovery.png
│   ├── country_explorer.png
│   └── forecasting.png
│
├── notebooks/
│   └── 01_eda_japan_tourism.ipynb
│
├── src/
│   ├── data_cleaning.py
│   ├── visualization.py
│   └── forecasting.py
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Technologies Used

* Python
* pandas
* matplotlib
* seaborn
* plotly
* streamlit
* statsmodels
* openpyxl

## Exploratory Data Analysis

The notebook explores the cleaned tourism dataset through several analyses:

* Annual visitor arrivals to Japan
* COVID-19 impact between 2018 and 2024
* Recovery rate compared to 2019
* Average monthly seasonality
* Top visitor origins by country and region
* Country-level tourism trends over time

The main notebook is located in:

```text
notebooks/01_eda_japan_tourism.ipynb
```

## Forecasting

The dashboard includes a simple forecasting section based on Holt-Winters Exponential Smoothing.

The model is trained on recent post-COVID data in order to better reflect the current tourism recovery trend.

The forecasting module is located in:

```text
src/forecasting.py
```

## How to Run the Project

Clone the repository:

```bash
git clone https://github.com/merieme-laib/japan-tourism-dashboard.git
cd japan-tourism-dashboard
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Place the raw dataset in:

```text
data/raw/japan_inbound_tourism_history.xlsx
```

Run the data cleaning script:

```bash
python3 src/data_cleaning.py
```

Run the Streamlit dashboard:

```bash
streamlit run app/streamlit_app.py
```

## Main Insights

* Inbound tourism to Japan grew strongly before 2020.
* Visitor arrivals collapsed during the COVID-19 pandemic.
* Tourism started recovering after border restrictions were lifted.
* The 2019 level is a useful baseline for measuring post-pandemic recovery.
* Several Asian markets represent the largest visitor origins.
* Visitor arrivals show clear seasonal patterns across the year.
* Recent post-COVID trends can be used to build simple short-term tourism forecasts.

## Future Improvements

* Add an interactive world map of visitor origins
* Add country-level forecasting
* Compare tourism trends with exchange rate data
* Add tourism spending data by country
* Deploy the dashboard on Streamlit Cloud
* Improve the visual design of the dashboard
* Add model evaluation metrics for forecasting

## Author

Merieme Laib
