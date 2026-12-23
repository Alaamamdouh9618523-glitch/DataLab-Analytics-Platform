import re
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from utils.analysis import numeric_columns, numeric_frame, numeric_series


def _is_id_column(series, name):
    """Identify explicit identifier columns without discarding valid high-cardinality data."""
    name_clean = re.sub(r"[^a-z0-9]", "", str(name).lower())
    return (
        name_clean in {"id", "responseid", "respondentid", "userid", "recordid"}
        or name_clean.endswith("id")
    )


def _column_groups(df):
    """Detect numeric and categorical columns, including numeric values stored as text."""
    id_cols = [c for c in df.columns if _is_id_column(df[c], c)]

    numeric_cols = numeric_columns(df)
    categorical_cols = [
        c for c in df.columns
        if c not in id_cols and c not in numeric_cols and df[c].nunique(dropna=True) > 1
    ]

    pie_cols = [c for c in categorical_cols if df[c].nunique(dropna=True) >= 2]
    return id_cols, numeric_cols, categorical_cols, pie_cols

def _clean_category(series):
    return series.astype("string").fillna("Missing").str.strip().replace("", "Missing")


def _frequency_data(df, col, top_n):
    values = _clean_category(df[col])
    # Expand semicolon-separated multi-select values into individual categories.
    if values.str.contains(";", regex=False).mean() > 0.2:
        values = values.str.split(";").explode().str.strip()
        values = values[values.ne("")]
    counts = values.value_counts(dropna=False)
    if len(counts) > top_n:
        top = counts.iloc[:top_n]
        other_count = int(counts.iloc[top_n:].sum())
        counts = pd.concat([top, pd.Series({"Other": other_count})])
    return counts.rename_axis("Category").reset_index(name="Responses")


def _render_chart(fig, filename="visualization.html"):
    fig.update_layout(
        template="plotly_white",
        height=520,
        margin=dict(l=35, r=35, t=75, b=45),
        font=dict(family="Arial", size=13, color="#18324B"),
        title=dict(x=0.02, xanchor="left", font=dict(size=20, color="#102A43")),
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=False, linecolor="#D9E2EC")
    fig.update_yaxes(gridcolor="#EAF0F6", zeroline=False)
    st.plotly_chart(fig, use_container_width=True)
    html = fig.to_html(include_plotlyjs="cdn", full_html=True)
    st.session_state["last_chart_html"] = html
    st.session_state["last_chart_name"] = filename
    st.session_state["last_chart_png"] = None
    try:
        st.session_state["last_chart_png"] = fig.to_image(format="png", width=1400, height=850, scale=2)
    except Exception:
        # HTML remains available if the optional static-image engine is unavailable.
        pass
    st.session_state["last_chart_figure_json"] = fig.to_json()
    st.download_button(
        "Download interactive chart (HTML)",
        html,
        file_name=filename,
        mime="text/html"
    )
    png = st.session_state.get("last_chart_png")
    if png:
        st.download_button("Download chart as PNG", png, filename.rsplit(".", 1)[0] + ".png", "image/png")
    else:
        st.caption("PNG export needs the Kaleido image engine. Install the project requirements and restart the app; HTML export is still available.")


def render_visualization(df):
    st.title("Data Visualization")
    st.caption("Choose a chart that matches the selected data. Identifier columns are excluded automatically.")

    if df is None or df.empty:
        st.warning("The dataset is empty. Upload a dataset or check the cleaning results.")
        return

    id_cols, numeric, categorical, pie_candidates = _column_groups(df)

    with st.expander("Charting guidance", expanded=False):
        st.write("• Pie: shows the most common categories and groups the rest as Other.")
        st.write("• Bar: compare category frequencies.")
        st.write("• Histogram: inspect a numerical distribution.")
        st.write("• Box: compare numerical spread and outliers.")
        st.write("• Scatter: inspect relationships between two numerical variables.")
        st.write("• Line: show an aggregated trend across an ordered category or date.")
        if id_cols:
            st.caption("Excluded identifier columns: " + ", ".join(map(str, id_cols[:12])))

    chart = st.selectbox(
        "Chart type",
        ["Bar Chart", "Pie Chart", "Histogram", "Box Plot", "Scatter Plot", "Line Chart", "Correlation Heatmap"],
        key="visual_chart_type"
    )

    try:
        fig = None

        if chart == "Bar Chart":
            if not categorical:
                st.info("No suitable categorical columns were detected. Bar charts need categories, not unique IDs.")
                return
            col = st.selectbox("Category", categorical, key="bar_category")
            top_n = st.slider("Number of categories to show", 5, 25, 12, key="bar_top_n")
            data = _frequency_data(df, col, top_n)
            fig = px.bar(
                data, x="Category", y="Responses",
                title=f"Responses by {col}",
                text="Responses"
            )
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(xaxis_title=col, yaxis_title="Number of responses")

        elif chart == "Pie Chart":
            if not pie_candidates:
                st.info("No categorical column with at least two distinct values was found. Check the selected dataset or use a numerical chart.")
                return
            col = st.selectbox("Category (top 7 + Other)", pie_candidates, key="pie_category")
            counts = _frequency_data(df, col, 7).set_index("Category")["Responses"]
            fig = px.pie(
                names=counts.index.astype(str),
                values=counts.values,
                title=f"Share of responses by {col}",
                hole=0.42
            )
            fig.update_traces(textposition="inside", textinfo="percent+label", sort=True)

        elif chart == "Histogram":
            if not numeric:
                st.info("No meaningful numerical columns were detected. ID columns are intentionally excluded.")
                return
            col = st.selectbox("Numerical variable", numeric, key="hist_numeric")
            bins = st.slider("Number of bins", 5, 60, 25, key="hist_bins")
            values = pd.to_numeric(df[col], errors="coerce").dropna()
            if values.empty:
                st.warning("This column has no usable numerical values.")
                return
            fig = px.histogram(
                x=values, nbins=bins,
                title=f"Distribution of {col}",
                labels={"x": col, "y": "Number of records"}
            )

        elif chart == "Box Plot":
            if not numeric:
                st.info("No meaningful numerical columns were detected. ID columns are intentionally excluded.")
                return
            col = st.selectbox("Numerical variable", numeric, key="box_numeric")
            box_values = numeric_series(df[col]).dropna()
            if box_values.empty:
                st.warning("This column has no usable numerical values.")
                return
            fig = px.box(y=box_values, points="outliers", title=f"Spread and outliers in {col}")
            fig.update_layout(yaxis_title=col)

        elif chart == "Scatter Plot":
            if len(numeric) < 2:
                st.info("Scatter Plot requires at least two meaningful numerical columns. The selected columns may not contain enough numeric variation.")
                return
            xcol = st.selectbox("X-axis", numeric, key="scatter_x")
            y_options = [c for c in numeric if c != xcol]
            ycol = st.selectbox("Y-axis", y_options, key="scatter_y")
            color_options = ["None"] + [c for c in categorical if df[c].nunique(dropna=True) <= 12]
            color_col = st.selectbox("Color by (optional)", color_options, key="scatter_color")
            plot_df = df[[xcol, ycol] + ([] if color_col == "None" else [color_col])].copy()
            plot_df[xcol] = pd.to_numeric(plot_df[xcol], errors="coerce")
            plot_df[ycol] = pd.to_numeric(plot_df[ycol], errors="coerce")
            plot_df = plot_df.dropna(subset=[xcol, ycol])
            if len(plot_df) > 5000:
                plot_df = plot_df.sample(5000, random_state=42)
                st.caption("Showing a random sample of 5,000 rows for performance.")
            fig = px.scatter(
                plot_df, x=xcol, y=ycol,
                color=None if color_col == "None" else color_col,
                opacity=0.65,
                title=f"{ycol} vs {xcol}"
            )

        elif chart == "Line Chart":
            if not numeric:
                st.info("Line Chart needs a numerical value to aggregate. No suitable numerical columns were detected.")
                return
            x_candidates = categorical + [
                c for c in df.columns
                if pd.api.types.is_datetime64_any_dtype(df[c])
            ]
            if not x_candidates:
                st.info("No suitable category/date column was found for the trend axis.")
                return
            xcol = st.selectbox("Group / time axis", x_candidates, key="line_x")
            ycol = st.selectbox("Numerical value", numeric, key="line_y")
            agg = st.selectbox("Aggregation", ["mean", "median", "sum", "count"], key="line_agg")
            temp = df[[xcol, ycol]].copy()
            temp[ycol] = pd.to_numeric(temp[ycol], errors="coerce")
            grouped = temp.groupby(xcol, dropna=False)[ycol].agg(agg).reset_index()
            grouped[xcol] = grouped[xcol].astype("string").fillna("Missing")
            if len(grouped) > 500:
                st.warning("This trend contains more than 500 groups. Select a date range or a lower-cardinality column to keep the chart readable.")
                return
            # Preserve every group; for dates sort chronologically, otherwise use the natural label order.
            if pd.api.types.is_datetime64_any_dtype(df[xcol]):
                grouped[xcol] = pd.to_datetime(grouped[xcol], errors="coerce")
                grouped = grouped.sort_values(xcol)
            else:
                grouped = grouped.sort_values(xcol, key=lambda values: values.astype(str))
            fig = px.line(
                grouped,
                x=xcol, y=ycol, markers=True,
                title=f"{agg.title()} {ycol} by {xcol}"
            )
            fig.update_layout(xaxis_title=xcol, yaxis_title=f"{agg.title()} of {ycol}")

        elif chart == "Correlation Heatmap":
            if len(numeric) < 2:
                st.info("Correlation Heatmap requires at least two meaningful numerical columns. Unique identifiers are excluded.")
                return
            corr = numeric_frame(df, numeric).corr(method="pearson")
            fig = px.imshow(
                corr, text_auto=".2f", aspect="auto",
                color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                title="Correlation between numerical variables"
            )

        if fig is not None:
            _render_chart(fig, f"{chart.lower().replace(' ', '_')}.html")
            with st.expander("Data used in this chart"):
                st.dataframe(df.head(30), use_container_width=True)

    except Exception as exc:
        st.error(f"Could not create this chart: {exc}")
        st.caption("Try another column or chart type. The original dataset has not been changed.")
