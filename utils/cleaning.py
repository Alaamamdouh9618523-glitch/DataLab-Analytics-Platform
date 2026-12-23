import pandas as pd


def fill_missing(df, columns, strategy, custom_value=None):
    out = df.copy()
    for col in columns:
        if col not in out.columns:
            raise KeyError(f"Column not found: {col}")
        numeric_values = pd.to_numeric(out[col], errors="coerce")
        non_missing = out[col].notna().sum()
        is_numeric = pd.api.types.is_numeric_dtype(out[col]) or (non_missing > 0 and numeric_values.notna().sum() / non_missing >= 0.85)
        if strategy in ("Mean", "Median") and not is_numeric:
            raise ValueError(f"{strategy} can only be used with numerical columns. Choose Mode or Constant for '{col}'.")
        if strategy == "Mean":
            values = numeric_values if is_numeric else out[col]
            value = values.mean()
            if pd.notna(value): out[col] = values.fillna(value)
        elif strategy == "Median":
            values = numeric_values if is_numeric else out[col]
            value = values.median()
            if pd.notna(value): out[col] = values.fillna(value)
        elif strategy == "Mode":
            modes = out[col].mode(dropna=True)
            if not modes.empty: out[col] = out[col].fillna(modes.iloc[0])
        elif strategy == "Constant":
            value = custom_value if custom_value is not None else "Unknown"
            if isinstance(out[col].dtype, pd.CategoricalDtype) and value not in out[col].cat.categories:
                out[col] = out[col].astype(object)
            out[col] = out[col].fillna(value)
        elif strategy == "Drop rows":
            out = out.dropna(subset=[col])
        else:
            raise ValueError(f"Unknown missing-value strategy: {strategy}")
    return out


def remove_duplicates(df):
    return df.drop_duplicates().copy()


def convert_column(df, column, target_type):
    out = df.copy()
    if target_type == "Numeric":
        out[column] = pd.to_numeric(out[column], errors="coerce")
    elif target_type == "Text":
        out[column] = out[column].astype("string")
    elif target_type == "Date/Time":
        out[column] = pd.to_datetime(out[column], errors="coerce")
    elif target_type == "Category":
        out[column] = out[column].astype("category")
    else:
        raise ValueError(f"Unknown target type: {target_type}")
    return out


def iqr_bounds(series):
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty: return None, None
    q1, q3 = clean.quantile([0.25, 0.75])
    iqr = q3 - q1
    return q1 - 1.5 * iqr, q3 + 1.5 * iqr


def handle_outliers(df, column, method):
    out = df.copy()
    low, high = iqr_bounds(out[column])
    if low is None: return out, 0
    numeric = pd.to_numeric(out[column], errors="coerce")
    mask = (numeric < low) | (numeric > high)
    count = int(mask.sum())
    if method == "Remove rows":
        out = out.loc[~mask].copy()
    elif method == "Cap values":
        out[column] = numeric.clip(lower=low, upper=high)
    else:
        raise ValueError(f"Unknown outlier method: {method}")
    return out, count



def standardize_text(df):
    """Trim text, normalize casing variants, and convert common missing markers to NA."""
    out = df.copy()
    placeholders = {"", "unknown", "not specified", "n/a", "na", "none", "null", "?"}
    for col in out.select_dtypes(include=["object", "string"]).columns:
        series = out[col].astype("string").str.strip()
        series = series.mask(series.str.casefold().isin(placeholders))
        # Map case-only variants to the most frequent spelling.
        canonical = {}
        for value in series.dropna().value_counts().index:
            canonical.setdefault(value.casefold(), value)
        out[col] = series.map(lambda value: canonical.get(value.casefold(), value) if pd.notna(value) else pd.NA)
    return out


def auto_convert_numeric_text(df, threshold=0.90):
    """Convert text columns when at least threshold of non-missing values are numeric."""
    out = df.copy()
    for col in out.select_dtypes(include=["object", "string"]).columns:
        name = str(col).strip().lower().replace("_", "")
        if name.endswith("id") or name in {"id", "responseid", "userid"}:
            continue
        converted = pd.to_numeric(out[col], errors="coerce")
        non_missing = out[col].notna().sum()
        if non_missing and converted.notna().sum() / non_missing >= threshold:
            out[col] = converted
    return out


def count_near_duplicates(df):
    """Count rows identical after excluding obvious identifier columns; does not remove them."""
    id_cols = [
        c for c in df.columns
        if str(c).strip().lower().replace("_", "").endswith("id")
    ]
    compare = df.drop(columns=id_cols, errors="ignore")
    return int(compare.duplicated().sum())
