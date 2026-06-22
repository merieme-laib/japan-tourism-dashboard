from pathlib import Path
import re
import pandas as pd


RAW_FILE = Path("data/raw/japan_inbound_tourism_history.xlsx")
OUTPUT_DIR = Path("data/processed")

MONTHS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}

PURPOSES = {"Total", "Tourist", "Business", "Others", "Short Excursion"}


def normalize_text(value):
    """Clean text coming from the Excel file."""
    if pd.isna(value):
        return ""

    return (
        str(value)
        .replace("\u3000", " ")
        .replace("．", ".")
        .strip()
    )


def clean_number(value):
    """Convert Excel numeric values to integers."""
    if pd.isna(value):
        return None

    try:
        return int(float(str(value).replace(",", "")))
    except ValueError:
        return None


def parse_month_label(label, current_year):
    """
    Parse labels like:
    - '1996　Jan．'
    - 'Feb．'
    - 'Mar．'

    When the year is missing, we reuse the previous year.
    """
    text = normalize_text(label)

    if not text:
        return None, current_year

    match = re.search(
        r"(?:(\d{4})\s*)?(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)",
        text,
        flags=re.IGNORECASE,
    )

    if not match:
        return None, current_year

    year = int(match.group(1)) if match.group(1) else current_year
    month_abbr = match.group(2).title()

    if year is None:
        return None, current_year

    return (year, MONTHS[month_abbr]), year


def get_area_type(country_area):
    """Classify rows as real country/area or aggregate total."""
    name = str(country_area).lower()

    if "total" in name or "unclassified" in name or "grand total" in name:
        return "aggregate"

    if "stateless" in name:
        return "other"

    return "country_or_area"


def parse_grand_total_sheet(excel_path):
    """Parse the simple 'Grand Total' sheet."""
    df = pd.read_excel(excel_path, sheet_name="Grand Total", header=None)

    records = []
    current_year = None

    for _, row in df.iloc[3:].iterrows():
        parsed, current_year = parse_month_label(row.iloc[0], current_year)

        if parsed is None:
            continue

        year, month = parsed
        visitors = clean_number(row.iloc[1])

        if visitors is None:
            continue

        date = pd.Timestamp(year=year, month=month, day=1)

        records.append(
            {
                "date": date,
                "year": year,
                "month": month,
                "month_name": date.strftime("%b"),
                "region": "World",
                "country_area": "Grand Total",
                "purpose": "Total",
                "visitor_arrivals": visitors,
                "source_sheet": "Grand Total",
                "area_type": "aggregate",
            }
        )

    return pd.DataFrame(records)


def parse_region_sheet(excel_path, sheet_name):
    """
    Parse sheets with country blocks:
    - Asia
    - Europe
    - Others & Grand Total
    """
    raw = pd.read_excel(excel_path, sheet_name=sheet_name, header=None)

    region_row = raw.iloc[2]
    country_row = raw.iloc[3]
    purpose_row = raw.iloc[4]

    headers = []
    current_region = sheet_name
    current_country = None

    for col in range(2, raw.shape[1]):
        region_value = normalize_text(region_row.iloc[col])
        country_value = normalize_text(country_row.iloc[col])
        purpose = normalize_text(purpose_row.iloc[col])

        if region_value:
            current_region = region_value

        if country_value:
            current_country = country_value

        if purpose in PURPOSES and current_country:
            headers.append((col, current_region, current_country, purpose))

    records = []
    current_year = None

    for _, row in raw.iloc[5:].iterrows():
        parsed, current_year = parse_month_label(row.iloc[1], current_year)

        if parsed is None:
            continue

        year, month = parsed
        date = pd.Timestamp(year=year, month=month, day=1)

        for col, region, country_area, purpose in headers:
            visitors = clean_number(row.iloc[col])

            if visitors is None:
                continue

            if country_area == "Grand Total":
                region = "World"

            records.append(
                {
                    "date": date,
                    "year": year,
                    "month": month,
                    "month_name": date.strftime("%b"),
                    "region": region,
                    "country_area": country_area,
                    "purpose": purpose,
                    "visitor_arrivals": visitors,
                    "source_sheet": sheet_name,
                    "area_type": get_area_type(country_area),
                }
            )

    return pd.DataFrame(records)


def build_clean_dataset():
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"File not found: {RAW_FILE}\n"
            "Make sure the Excel file is inside data/raw/ "
            "and is named japan_inbound_tourism_history.xlsx"
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    frames = [
        parse_grand_total_sheet(RAW_FILE),
        parse_region_sheet(RAW_FILE, "Asia"),
        parse_region_sheet(RAW_FILE, "Europe"),
        parse_region_sheet(RAW_FILE, "Others & Grand Total"),
    ]

    data = pd.concat(frames, ignore_index=True)

    duplicate_grand_total = (
        (data["source_sheet"] == "Others & Grand Total")
        & (data["country_area"] == "Grand Total")
        & (data["purpose"] == "Total")
    )

    data = data.loc[~duplicate_grand_total].copy()

    data = data.drop_duplicates(
        subset=[
            "date",
            "region",
            "country_area",
            "purpose",
            "visitor_arrivals",
        ]
    )

    data = data.sort_values(
        by=["date", "country_area", "purpose"]
    ).reset_index(drop=True)

    country_total = data[
        (data["purpose"] == "Total")
        & (data["area_type"] == "country_or_area")
    ].copy()

    grand_total = data[
        (data["country_area"] == "Grand Total")
        & (data["purpose"] == "Total")
    ].copy()

    data.to_csv(OUTPUT_DIR / "japan_tourism_monthly_long.csv", index=False)
    country_total.to_csv(OUTPUT_DIR / "japan_tourism_country_total.csv", index=False)
    grand_total.to_csv(OUTPUT_DIR / "japan_tourism_grand_total.csv", index=False)

    print("Cleaning completed.")
    print(f"Full dataset rows: {len(data)}")
    print(f"Country total rows: {len(country_total)}")
    print(f"Grand total rows: {len(grand_total)}")
    print()
    print("Date range:")
    print(f"{data['date'].min()} -> {data['date'].max()}")
    print()
    print("Files created:")
    print("data/processed/japan_tourism_monthly_long.csv")
    print("data/processed/japan_tourism_country_total.csv")
    print("data/processed/japan_tourism_grand_total.csv")


if __name__ == "__main__":
    build_clean_dataset()
