from pathlib import Path
import numpy as np
import pandas as pd


WORD_TO_NUMBER = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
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

CITY_MAP = {
    "mumabi": "Mumbai",
    "mumbai": "Mumbai",
    "pune": "Pune",
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "new delhi": "Delhi",
    "delhi": "Delhi",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad",
}

ZONE_MAP = {
    "Mumbai": "West",
    "Pune": "West",
    "Bengaluru": "South",
    "Hyderabad": "South",
    "Delhi": "North",
}


def normalize_payment(value):
    if pd.isna(value) or str(value).strip() == "":
        return "Unknown"
    key = str(value).strip().lower()
    if key in PAYMENT_MAP:
        return PAYMENT_MAP[key]
    return str(value).strip().title()


def normalize_city(value):
    if pd.isna(value) or str(value).strip() == "":
        return np.nan
    key = str(value).strip().lower()
    if key in CITY_MAP:
        return CITY_MAP[key]
    return str(value).strip().title()


def normalize_segment(value):
    if pd.isna(value) or str(value).strip() == "":
        return "Regular"
    cleaned = str(value).strip().lower()
    if cleaned == "vip":
        return "VIP"
    return cleaned.title()


def parse_quantity(value):
    if pd.isna(value):
        return np.nan
    text = str(value).strip().lower()
    if text in WORD_TO_NUMBER:
        return float(WORD_TO_NUMBER[text])
    try:
        return float(text)
    except ValueError:
        return np.nan


def parse_price(value):
    if pd.isna(value):
        return np.nan
    cleaned = str(value).replace("$", "").replace(",", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return np.nan


def parse_delivery_days(value):
    if pd.isna(value):
        return np.nan
    cleaned = str(value).strip().lower().replace("days", "").replace("day", "").strip()
    try:
        return float(cleaned)
    except ValueError:
        return np.nan


def parse_discount(value):
    if pd.isna(value) or str(value).strip() == "":
        return 0.0
    text = str(value).strip()
    if text.endswith("%"):
        try:
            rate = float(text[:-1].strip()) / 100.0
        except ValueError:
            return 0.0
    else:
        try:
            rate = float(text)
        except ValueError:
            return 0.0
        if rate > 1.0:
            rate = rate / 100.0

    if rate < 0.0 or rate > 0.80:
        return 0.0
    return round(rate, 4)