import os
import pandas as pd

# File paths
RAW_PATH = os.path.join("data", "raw_data.csv")
BRONZE_PATH = os.path.join("data", "bronze_data.csv")

# Mapping tables for standardizing text values
CITY_MAP = {
    "mumbai": "Mumbai",
    "mumabi": "Mumbai",
    "pune": "Pune",
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "delhi": "Delhi",
    "new delhi": "Delhi",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad",
}

ZONE_MAP = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North",
}

SEGMENT_MAP = {
    "vip": "VIP",
    "loyalty": "Loyalty",
    "regular": "Regular",
    "new": "New",
}

PAYMENT_MAP = {
    "cc": "Credit Card",
    "credit card": "Credit Card",
    "dc": "Debit Card",
    "debit card": "Debit Card",
    "wallet": "Digital Wallet",
    "digital wallet": "Digital Wallet",
    "upi": "UPI",
    "cash": "Cash",
}

WORD_NUMBERS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
}


def clean_discount(value):
    """Convert discount strings/numbers into a decimal between 0.0 and 0.80."""
    if pd.isna(value):
        return 0.0

    text = str(value).strip()
    if text == "":
        return 0.0

    has_percent = text.endswith("%")
    if has_percent:
        text = text[:-1].strip()

    try:
        num = float(text)
    except ValueError:
        return 0.0

    if has_percent or num > 1.0:
        num = num / 100.0

    if num < 0.0 or num > 0.80:
        return 0.0

    return round(num, 4)


def clean_text_columns(df):
    """Strip whitespace and standardize category, status, segment, city, and payment text."""
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].apply(lambda x: x.strip() if isinstance(x, str) else x)
        df[col] = df[col].replace("", pd.NA)

    df["Product_Category"] = df["Product_Category"].str.title()
    df["Order_Status"] = df["Order_Status"].str.title()

    df["Customer_Segment"] = (
        df["Customer_Segment"]
        .str.lower()
        .map(SEGMENT_MAP)
        .fillna(df["Customer_Segment"].str.title())
    )

    df["Store_City"] = (
        df["Store_City"]
        .str.lower()
        .map(CITY_MAP)
        .fillna(df["Store_City"].str.title())
    )

    df["Payment_Method"] = (
        df["Payment_Method"]
        .str.lower()
        .map(PAYMENT_MAP)
        .fillna("Unknown")
    )
    return df

