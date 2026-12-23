import streamlit as st
import pandas as pd
from utils.cleaning import (
    fill_missing, remove_duplicates, convert_column, handle_outliers,
    standardize_text, auto_convert_numeric_text, count_near_duplicates
)

def render_data_cleaning():
    st.title("Data Cleaning")
    df = st.session_state["cleaned_df"].copy()
    st.caption("Choose each operation explicitly, preview its effect, then apply it to the working dataset.")
    if df.empty or len(df.columns) == 0:
        st.warning("The current dataset has no rows or columns to clean. Upload a non-empty dataset or reset your cleaning changes.")
        if st.button("Reset to original dataset"):
            st.session_state["cleaned_df"] = st.session_state["original_df"].copy()
            st.session_state["cleaning_log"] = []
            st.rerun()
        return
    st.subheader("Text consistency and automatic type detection")
    near_count = count_near_duplicates(df)
    st.write(f"Near-duplicate candidates (ignoring ID columns): **{near_count:,}**")
    st.caption("Review candidate rows before removal. Rows are considered candidates when all non-ID fields match another row.")
    id_cols = [c for c in df.columns if str(c).strip().lower().replace("_", "").endswith("id")]
    compare_cols = [c for c in df.columns if c not in id_cols]
    if near_count:
        candidates = df.loc[df[compare_cols].duplicated(keep="first")].copy()
        candidates.insert(0, "Original row index", candidates.index)
        st.dataframe(candidates.head(200), use_container_width=True)
        st.caption(f"Showing up to 200 of {len(candidates):,} candidate duplicate rows.")
        remove_near = st.checkbox("I reviewed these rows and want to remove the candidate duplicates", key="confirm_near_duplicates")
        if st.button("Remove reviewed near duplicates", disabled=not remove_near):
            cleaned = df.drop_duplicates(subset=compare_cols, keep="first").copy()
            removed = len(df) - len(cleaned)
            st.session_state["cleaned_df"] = cleaned
            st.session_state["cleaning_log"].append(f"Removed {removed} reviewed near-duplicate rows (excluding ID columns)")
            st.success(f"Removed {removed:,} near-duplicate rows.")
            st.rerun()
    else:
        st.success("No near-duplicate candidates found.")
    text_col1, text_col2 = st.columns(2)
    with text_col1:
        if st.button("Standardize text values"):
            result = standardize_text(df)
            st.session_state["cleaned_df"] = result
            st.session_state["cleaning_log"].append("Standardized text, whitespace, casing and common missing markers")
            st.success("Text values standardized.")
            st.rerun()
    with text_col2:
        if st.button("Auto-convert numeric text columns"):
            result = auto_convert_numeric_text(df)
            changed = [c for c in df.columns if str(df[c].dtype) != str(result[c].dtype)]
            st.session_state["cleaned_df"] = result
            st.session_state["cleaning_log"].append("Auto-converted numeric text columns: " + (", ".join(changed) if changed else "none"))
            st.success("Automatic type detection completed.")
            st.rerun()
    st.divider()
    st.subheader("Missing values")
    missing = df.isna().sum()
    missing = missing[missing > 0]
    if missing.empty:
        st.success("No missing values detected.")
    else:
        st.dataframe(missing.rename("Missing values").to_frame(), use_container_width=True)
        cols = st.multiselect("Columns to handle", missing.index.tolist(), key="missing_cols")
        from utils.analysis import numeric_columns
        selected_are_numeric = bool(cols) and all(c in numeric_columns(df) for c in cols)
        strategies = (["Mean", "Median", "Mode", "Constant", "Drop rows"] if selected_are_numeric
                      else ["Mode", "Constant", "Drop rows"])
        strategy = st.selectbox("Handling strategy", strategies, key="missing_strategy")
        constant = st.text_input("Constant value", "Unknown", key="missing_constant") if strategy == "Constant" else None
        if st.button("Apply missing-value handling", type="primary", disabled=not cols):
            try:
                result = fill_missing(df, cols, strategy, constant)
                st.session_state["cleaned_df"] = result
                st.session_state["cleaning_log"].append(f"Missing values: {strategy} on {', '.join(cols)}")
                st.success("Missing-value operation applied.")
                st.rerun()
            except Exception as e: st.error(f"Operation failed: {e}")
    st.divider()
    st.subheader("Duplicate rows")
    dup_count = int(df.duplicated().sum())
    st.write(f"Detected duplicate rows: **{dup_count}**")
    if st.button("Remove duplicate rows", disabled=dup_count == 0):
        st.session_state["cleaned_df"] = remove_duplicates(df)
        st.session_state["cleaning_log"].append("Removed duplicate rows")
        st.success("Duplicates removed."); st.rerun()
    st.divider()
    st.subheader("Convert column data type")
    col = st.selectbox("Column", df.columns.tolist(), key="dtype_col")
    target = st.selectbox("Target type", ["Numeric", "Text", "Date/Time", "Category"], key="dtype_target")
    if st.button("Convert selected column"):
        try:
            st.session_state["cleaned_df"] = convert_column(df, col, target)
            st.session_state["cleaning_log"].append(f"Converted {col} to {target}")
            st.success(f"{col} converted."); st.rerun()
        except Exception as e: st.error(f"Conversion failed: {e}")
    st.divider()
    st.subheader("Outlier detection (IQR)")
    from utils.analysis import numeric_columns, numeric_series
    numeric_cols = numeric_columns(df)
    if not numeric_cols:
        st.info("No numerical columns available for IQR outlier detection.")
    else:
        out_col = st.selectbox("Numerical column", numeric_cols, key="outlier_col")
        vals = numeric_series(df[out_col]).dropna()
        if not vals.empty:
            q1, q3 = vals.quantile(.25), vals.quantile(.75)
            low, high = q1 - 1.5*(q3-q1), q3 + 1.5*(q3-q1)
            numeric_values = numeric_series(df[out_col])
            count = int(((numeric_values < low) | (numeric_values > high)).sum())
            st.write(f"IQR bounds: **{low:.3g} to {high:.3g}** · Outliers: **{count}**")
            method = st.radio("Outlier action", ["Remove rows", "Cap values"], horizontal=True)
            if st.button("Apply IQR operation", disabled=count == 0):
                working = df.copy()
                working[out_col] = numeric_series(working[out_col])
                result, n = handle_outliers(working, out_col, method)
                st.session_state["cleaned_df"] = result
                st.session_state["cleaning_log"].append(f"IQR {method}: {out_col} ({n} values)")
                st.success(f"Applied IQR operation to {out_col}."); st.rerun()
    st.divider()
    st.subheader("Cleaning history")
    if st.session_state["cleaning_log"]:
        for item in st.session_state["cleaning_log"]: st.write(f"• {item}")
    else: st.caption("No cleaning operations applied yet.")
    if st.button("Reset to original dataset"):
        st.session_state["cleaned_df"] = st.session_state["original_df"].copy()
        st.session_state["cleaning_log"] = []
        st.success("Dataset reset."); st.rerun()
