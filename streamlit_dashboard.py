import re
from pathlib import Path

import pandas as pd
import streamlit as st


DATA_FILE = "agadir_data.csv"


def clean_price(price):
    """Convert prices like '6 500 DH' to 6500. Non-numeric prices become NA."""
    if pd.isna(price):
        return pd.NA

    digits = re.sub(r"[^\d]", "", str(price))
    if not digits:
        return pd.NA

    return int(digits)


@st.cache_data
def load_data():
    if not Path(DATA_FILE).exists():
        st.error(f"Data file not found: {DATA_FILE}")
        st.stop()

    df = pd.read_csv(DATA_FILE)

    if "Date posted" in df.columns and "Date" not in df.columns:
        df = df.rename(columns={"Date posted": "Date"})

    required_columns = {"Title", "Price", "Location"}
    missing_columns = required_columns.difference(df.columns)
    if missing_columns:
        st.error("Missing required columns: " + ", ".join(sorted(missing_columns)))
        st.stop()

    df["Price_numeric"] = df["Price"].apply(clean_price)
    return df


st.set_page_config(page_title="Agadir Rentals Dashboard", layout="wide")

st.title("Agadir Apartment Rentals Dashboard")

df = load_data()

average_price = df["Price_numeric"].dropna().mean()
st.metric(
    label="Average Price",
    value="N/A" if pd.isna(average_price) else f"{average_price:,.0f} DH".replace(",", " "),
)

st.subheader("Listings per Location")
location_counts = (
    df["Location"]
    .fillna("Unknown")
    .value_counts()
    .rename_axis("Location")
    .reset_index(name="Listings")
)
st.bar_chart(location_counts, x="Location", y="Listings")

st.subheader("Raw Data")
display_columns = [column for column in ["Title", "Price", "Location", "Date"] if column in df.columns]
st.dataframe(df[display_columns], use_container_width=True)
