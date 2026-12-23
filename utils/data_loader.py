import hashlib
from io import BytesIO

import pandas as pd


def file_fingerprint(uploaded_file):
    """Return a content-based fingerprint so same-name/same-size uploads are detected."""
    return hashlib.sha256(uploaded_file.getvalue()).hexdigest()


def get_excel_sheet_names(uploaded_file):
    raw = uploaded_file.getvalue()
    return pd.ExcelFile(BytesIO(raw)).sheet_names


def load_uploaded_file(uploaded_file, sheet_name=None):
    name = uploaded_file.name.lower()
    raw = uploaded_file.getvalue()
    if name.endswith(".csv"):
        try:
            df = pd.read_csv(BytesIO(raw), low_memory=False)
        except UnicodeDecodeError:
            df = pd.read_csv(BytesIO(raw), encoding="latin-1", low_memory=False)
        return normalize_columns(df), []
    if name.endswith((".xlsx", ".xls")):
        book = pd.ExcelFile(BytesIO(raw))
        sheet_names = book.sheet_names
        if sheet_name in sheet_names:
            selected_sheet = sheet_name
        else:
            # Prefer the actual dataset sheet and avoid metadata/question sheets.
            data_sheet = next((s for s in sheet_names if str(s).strip().casefold() == "data"), None)
            selected_sheet = data_sheet or sheet_names[0]
        df = pd.read_excel(book, sheet_name=selected_sheet)
        return normalize_columns(df), sheet_names
    raise ValueError("Unsupported file type. Upload CSV or Excel.")


def normalize_columns(df):
    df = df.copy()
    names = []
    used = set()
    for i, column in enumerate(df.columns):
        base = str(column).strip() or f"Unnamed_{i}"
        name = base
        suffix = 1
        while name in used:
            name = f"{base}_{suffix}"
            suffix += 1
        names.append(name)
        used.add(name)
    df.columns = names
    return df


def dataset_profile(df):
    # Include numeric-like text columns in the analytical numeric group.
    from utils.analysis import numeric_columns
    numeric = numeric_columns(df)
    categorical = [c for c in df.columns if c not in numeric]
    missing = df.isna().sum()
    return {
        "rows": len(df), "columns": len(df.columns),
        "numeric": numeric, "categorical": categorical,
        "missing_total": int(missing.sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024**2), 2)
    }
