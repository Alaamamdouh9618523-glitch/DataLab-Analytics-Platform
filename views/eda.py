import streamlit as st
import pandas as pd
from utils.analysis import (
    descriptive_stats, frequency_table, grouped_summary,
    numeric_columns, numeric_series, numeric_frame
)


def render_eda(df):
    st.title("Exploratory Data Analysis")
    if df.empty or len(df.columns) == 0:
        st.warning("The dataset has no rows or columns to analyze.")
        return

    numeric = numeric_columns(df)
    categorical = [c for c in df.columns if c not in numeric]

    st.subheader("Descriptive statistical analysis")
    stats = descriptive_stats(df)
    if stats.empty:
        st.info("No suitable numerical columns were detected. Numeric-looking text columns are checked automatically.")
    else:
        st.dataframe(stats, use_container_width=True)

    st.divider()
    st.subheader("Frequency distribution")
    col = st.selectbox("Select a column", df.columns.tolist(), key="freq_col")
    st.dataframe(frequency_table(df, col).head(100), use_container_width=True)

    st.divider()
    st.subheader("Group By and Aggregation")
    if categorical and numeric:
        group_col = st.selectbox("Group by", categorical, key="group_col")
        value_col = st.selectbox("Numeric value", numeric, key="group_value")
        agg = st.selectbox("Aggregation", ["mean", "sum", "median", "min", "max", "count", "std"])
        try:
            st.dataframe(grouped_summary(df, group_col, value_col, agg), use_container_width=True)
        except Exception as e:
            st.error(f"Could not calculate aggregation: {e}")
    else:
        st.info("Group By requires at least one categorical and one numerical column.")

    st.divider()
    st.subheader("Correlation analysis")
    numeric_df = numeric_frame(df, numeric)
    if numeric_df.shape[1] < 2:
        st.info("At least two suitable numerical columns are required for correlation.")
    else:
        st.dataframe(numeric_df.corr().style.format("{:.2f}"), use_container_width=True)

    st.divider()
    st.subheader("Relationship between selected columns")
    if len(df.columns) < 2:
        st.info("At least two columns are required.")
        return
    xcol, ycol = st.columns(2)
    x = xcol.selectbox("First column", df.columns.tolist(), key="rel_x")
    y = ycol.selectbox("Second column", [c for c in df.columns if c != x], key="rel_y")
    if x in numeric and y in numeric:
        pair = numeric_frame(df, [x, y]).dropna()
        if len(pair) > 1:
            st.write(f"Pearson correlation: **{pair[x].corr(pair[y]):.4f}**")
            st.scatter_chart(pair, x=x, y=y)
        else:
            st.info("Not enough valid numeric rows for this relationship.")
    elif x in numeric or y in numeric:
        group_col, value_col = (y, x) if x in numeric else (x, y)
        temp = pd.DataFrame({
            group_col: df[group_col],
            value_col: numeric_series(df[value_col])
        })
        summary = temp.groupby(group_col, dropna=False)[value_col].agg(["count", "mean", "median", "min", "max"])
        st.dataframe(summary, use_container_width=True)
    else:
        st.dataframe(pd.crosstab(df[x], df[y]).iloc[:30, :30], use_container_width=True)
