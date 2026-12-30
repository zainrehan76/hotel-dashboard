"""Loading, cleaning and filtering. Works with any CSV placed in data/."""
from pathlib import Path
import numpy as np
import pandas as pd

def load_raw():
    files = sorted(Path(__file__).parent.joinpath("data").glob("*.csv"))
    if not files:
        raise FileNotFoundError("Put a CSV file in the data/ folder.")
    return pd.read_csv(files[0])

def clean(raw):
    df = raw.drop_duplicates().copy()
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    for c in df.select_dtypes(exclude=[np.number, "datetime"]):
        df[c] = df[c].astype("string").str.strip().replace(["NULL", "Undefined", ""], pd.NA)

    # Hotel data: build one date column from its three parts
    parts = ["arrival_date_year", "arrival_date_month", "arrival_date_day_of_month"]
    if set(parts) <= set(df.columns):
        text = df[parts].astype(str).agg("-".join, axis=1)
        df["arrival_date"] = pd.to_datetime(text, format="%Y-%B-%d")
        df = df.drop(columns=["arrival_date_year", "arrival_date_day_of_month"])
    if "adr" in df:  # negative rates and the single 5400 entry are errors
        df = df[df["adr"].between(0, 1000)]
    # ID codes are labels, not quantities; 0/1 flags become No/Yes
    for c in ["agent", "company"]:
        if c in df:
            df[c] = df[c].astype("string")
    for c in ["is_canceled", "is_repeated_guest"]:
        if c in df:
            df[c] = df[c].map({0: "No", 1: "Yes"})

    for c in df.columns:
        if "date" in c and not pd.api.types.is_numeric_dtype(df[c]) and c != "arrival_date_month":
            df[c] = pd.to_datetime(df[c], errors="coerce")
        elif pd.api.types.is_numeric_dtype(df[c]):
            df[c] = df[c].fillna(df[c].median())
        else:
            df[c] = df[c].fillna("Unknown").astype(str)
    return df.reset_index(drop=True)

def column_types(df):
    num = df.select_dtypes(include=np.number).columns.tolist()
    date = df.select_dtypes(include="datetime").columns.tolist()
    cat = [c for c in df.columns if c not in num + date]
    return num, cat, date

def apply_filters(df, date_col=None, dates=None, selections=None,
                  num_col=None, num_range=None, search=""):
    mask = pd.Series(True, index=df.index)
    if date_col and dates and len(dates) == 2:
        mask &= df[date_col].dt.date.between(*dates)
    for col, values in (selections or []):
        if values:
            mask &= df[col].isin(values)
    if num_col and num_range:
        mask &= df[num_col].between(*num_range)
    if search:
        hit = pd.Series(False, index=df.index)
        for c in column_types(df)[1]:
            hit |= df[c].str.contains(search, case=False, regex=False)
        mask &= hit
    return df[mask]
