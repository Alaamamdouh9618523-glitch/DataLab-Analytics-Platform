import pandas as pd
import streamlit as st
from sklearn.preprocessing import LabelEncoder, StandardScaler, MinMaxScaler
from utils.analysis import numeric_columns, numeric_series


def render_preprocessing(df):
    st.title("Data Preprocessing")
    st.caption("Configure operations and apply them to a separate preprocessing copy. The cleaned dataset remains unchanged.")
    work = df.copy()
    numeric = numeric_columns(work)
    categorical = [c for c in work.columns if c not in numeric]

    st.subheader("1. Missing data handling")
    missing_cols = work.columns[work.isna().any()].tolist()
    selected_missing = st.multiselect("Columns with missing values", missing_cols, default=missing_cols)
    missing_strategy = st.selectbox("Missing-value strategy", ["Median (numeric) / Mode (categorical)", "Drop rows with missing values", "Fill with constant"])
    constant = st.text_input("Constant value", "Unknown") if missing_strategy == "Fill with constant" else "Unknown"

    st.divider()
    st.subheader("2. Categorical encoding")
    encode_cols = st.multiselect("Columns to encode", categorical)
    encoding = st.radio("Encoding method", ["Label Encoding", "One-Hot Encoding"], horizontal=True)

    st.divider()
    st.subheader("3. Feature scaling")
    scale_cols = st.multiselect("Numerical columns to scale", numeric,
                                help="Numeric-looking text columns are included automatically. ID columns are excluded.")
    scaling = st.radio("Scaling method", ["StandardScaler", "MinMaxScaler"], horizontal=True)

    if st.button("Apply selected preprocessing", type="primary"):
        try:
            if selected_missing:
                if missing_strategy == "Drop rows with missing values":
                    work = work.dropna(subset=selected_missing)
                elif missing_strategy == "Fill with constant":
                    for col in selected_missing:
                        if isinstance(work[col].dtype, pd.CategoricalDtype) and constant not in work[col].cat.categories:
                            work[col] = work[col].astype(object)
                        work[col] = work[col].fillna(constant)
                else:
                    for col in selected_missing:
                        numeric_values = numeric_series(work[col])
                        if col in numeric and numeric_values.notna().any():
                            median = numeric_values.median()
                            work[col] = numeric_values.fillna(median)
                        else:
                            modes = work[col].mode(dropna=True)
                            if not modes.empty:
                                work[col] = work[col].fillna(modes.iloc[0])

            if encode_cols:
                if encoding == "Label Encoding":
                    for col in encode_cols:
                        non_missing = work[col].notna()
                        encoded = pd.Series(pd.NA, index=work.index, dtype="Int64")
                        if non_missing.any():
                            encoder = LabelEncoder()
                            encoded.loc[non_missing] = encoder.fit_transform(work.loc[non_missing, col].astype(str))
                        work[col] = encoded
                else:
                    work = pd.get_dummies(work, columns=encode_cols, dummy_na=False, dtype=int)

            valid_scale_cols = [c for c in scale_cols if c in work.columns]
            if valid_scale_cols:
                scale_frame = pd.DataFrame({c: numeric_series(work[c]) for c in valid_scale_cols}, index=work.index)
                for col in valid_scale_cols:
                    if scale_frame[col].isna().any():
                        scale_frame[col] = scale_frame[col].fillna(scale_frame[col].median())
                scaler = StandardScaler() if scaling == "StandardScaler" else MinMaxScaler()
                work[valid_scale_cols] = scaler.fit_transform(scale_frame)

            st.session_state["preprocessed_df"] = work
            st.success("Selected preprocessing operations applied.")
        except Exception as e:
            st.error(f"Preprocessing failed: {e}")

    result = st.session_state.get("preprocessed_df")
    if result is not None:
        st.subheader("Preprocessed dataset preview")
        st.write(f"Result: {len(result):,} rows × {len(result.columns)} columns")
        st.dataframe(result.head(30), use_container_width=True)
        st.download_button("Download preprocessed CSV", result.to_csv(index=False).encode("utf-8-sig"),
                           "preprocessed_dataset.csv", "text/csv")
        st.download_button("Download preprocessed Excel", _excel_bytes(result), "preprocessed_dataset.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


def _excel_bytes(df):
    from io import BytesIO
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Preprocessed Data")
    return buffer.getvalue()
