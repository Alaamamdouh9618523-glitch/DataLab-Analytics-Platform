import pandas as pd
import streamlit as st
from utils.data_loader import dataset_profile
from utils.analysis import descriptive_stats, numeric_columns, numeric_series


def render_data_explorer(df):
    st.title("Data Explorer")
    p = dataset_profile(df)
    st.subheader("Dataset dimensions")
    st.write(f"**{p['rows']:,} rows × {p['columns']:,} columns** · Memory: {p['memory_mb']} MB")
    st.subheader("Column names and data types")
    types = pd.DataFrame({"Column": df.columns, "Data Type": df.dtypes.astype(str).values,
                          "Unique Values": [df[c].nunique(dropna=True) for c in df.columns]})
    st.dataframe(types, use_container_width=True, hide_index=True)
    a, b = st.columns(2)
    with a:
        st.subheader("First rows")
        st.dataframe(df.head(10), use_container_width=True)
    with b:
        st.subheader("Last rows")
        st.dataframe(df.tail(10), use_container_width=True)
    st.subheader("Column groups")
    x, y = st.columns(2)
    x.write("**Numerical**")
    x.write(p["numeric"] or "None")
    y.write("**Categorical / Other**")
    y.write(p["categorical"] or "None")
    st.subheader("Descriptive statistics")
    stats = descriptive_stats(df)
    if stats.empty:
        st.info("No numerical columns were detected.")
    else:
        st.dataframe(stats, use_container_width=True)

    st.divider()
    st.subheader("Advanced interactive filtering")
    filter_cols = st.multiselect("Choose columns to filter", df.columns.tolist(), key="explorer_filter_columns")
    filtered = df.copy()
    for i, col in enumerate(filter_cols):
        series = df[col]
        with st.expander(f"Filter: {col}", expanded=True):
            numeric = col in numeric_columns(df)
            if numeric:
                values = numeric_series(series).dropna()
                if values.empty:
                    st.caption("No valid numeric values available for this column.")
                    continue
                low, high = float(values.min()), float(values.max())
                if low < high:
                    selected = st.slider(f"Range for {col}", min_value=low, max_value=high,
                                         value=(low, high), key=f"filter_range_{i}_{col}")
                    converted = numeric_series(filtered[col])
                    filtered = filtered[converted.between(selected[0], selected[1]) | converted.isna()]
                else:
                    st.caption(f"All valid values are {low:g}.")
            elif pd.api.types.is_datetime64_any_dtype(series):
                dates = pd.to_datetime(series, errors="coerce").dropna()
                if not dates.empty:
                    start, end = st.date_input(f"Date range for {col}", value=(dates.min().date(), dates.max().date()), key=f"filter_date_{i}_{col}")
                    dates_filtered = pd.to_datetime(filtered[col], errors="coerce")
                    filtered = filtered[dates_filtered.isna() | dates_filtered.dt.date.between(start, end)]
            else:
                options = sorted(series.dropna().astype(str).unique().tolist())
                selected = st.multiselect(f"Values for {col}", options, default=options, key=f"filter_values_{i}_{col}")
                if selected:
                    filtered = filtered[filtered[col].astype(str).isin(selected) | filtered[col].isna()]
                else:
                    filtered = filtered.iloc[0:0]
    st.write(f"Filtered result: **{len(filtered):,} rows** out of {len(df):,}")
    st.dataframe(filtered.head(1000), use_container_width=True)
    st.download_button("Download filtered rows (CSV)", filtered.to_csv(index=False).encode("utf-8-sig"),
                       "filtered_dataset.csv", "text/csv", key="download_filtered")
