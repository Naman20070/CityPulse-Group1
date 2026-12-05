from pathlib import Path
import numpy as np
import pandas as pd


DAY_ORDER = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

SEGMENT_ORDER = ["VIP", "Loyalty", "Regular", "New"]
DISCOUNT_TIER_ORDER = [
    "0% (Full Price)",
    "1%-10% (Low)",
    "11%-20% (Medium)",
    ">20% (Deep)",
]


def classify_discount_tier(discount_pct):
    if discount_pct == 0.0:
        return "0% (Full Price)"
    if discount_pct <= 0.10:
        return "1%-10% (Low)"
    if discount_pct <= 0.20:
        return "11%-20% (Medium)"
    return ">20% (Deep)"

