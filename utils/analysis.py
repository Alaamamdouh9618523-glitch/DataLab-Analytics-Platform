import re
import numpy as np
import pandas as pd


def is_id_column(df, column):
    name = re.sub(r"[^a-z0-9]", "", str(column).lower())
    return name in {"id", "responseid", "respondentid", "userid", "recordid"} or name.endswith("id")


def numeric_series(series):
    """Convert numeric-like text to numbers without changing the source dataframe."""
    return pd.to_numeric(series, errors="coerce")


def numeric_columns(df, threshold=0.85):
    """Find useful numeric columns, including numeric values stored as strings."""
    result = []
    for col in df.columns:
        if is_id_column(df, col):
            continue
        s = df[col]
        non_null = s.notna().sum()
        if non_null == 0:
            continue
        converted = numeric_series(s)
        ratio = converted.notna().sum() / non_null
        if ratio >= threshold and converted.nunique(dropna=True) > 1:
            result.append(col)
    return result


def numeric_frame(df, columns=None):
    cols = numeric_columns(df) if columns is None else list(columns)
    return pd.DataFrame({c: numeric_series(df[c]) for c in cols}, index=df.index)


def descriptive_stats(df):
    numeric = numeric_frame(df)
    if numeric.empty:
        return pd.DataFrame()
    result = numeric.describe().T
    result["median"] = numeric.median()
    modes = numeric.mode()
    result["mode"] = modes.iloc[0] if not modes.empty else np.nan
    return result


def frequency_table(df, column, top_n=None):
    values = df[column].dropna()
    # Expand semicolon-separated multi-select values when they appear frequently.
    if not values.empty and values.astype(str).str.contains(";", regex=False).mean() > 0.2:
        values = values.astype(str).str.split(";").explode().str.strip()
        values = values[values.ne("")]
    counts = values.astype(str).value_counts()
    if top_n is not None:
        counts = counts.head(top_n)
    return counts.rename_axis(column).reset_index(name="Count")


def grouped_summary(df, group_col, value_col, aggregation):
    temp = df[[group_col, value_col]].copy()
    temp[value_col] = numeric_series(temp[value_col])
    return temp.groupby(group_col, dropna=False)[value_col].agg(aggregation).reset_index()


def quality_report(df):
    rows = []
    for col in df.columns:
        rows.append({
            "Column": col,
            "Data Type": str(df[col].dtype),
            "Missing": int(df[col].isna().sum()),
            "Missing %": round(float(df[col].isna().mean() * 100), 2),
            "Unique Values": int(df[col].nunique(dropna=True))
        })
    return pd.DataFrame(rows)


