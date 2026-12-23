import streamlit as st
from utils.data_loader import dataset_profile
from utils.analysis import quality_report

def render_dashboard(df):
    st.title("Dashboard")
    st.caption("A live overview of the uploaded dataset.")
    p = dataset_profile(df)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Rows", f"{p['rows']:,}")
    c2.metric("Columns", f"{p['columns']:,}")
    c3.metric("Missing cells", f"{p['missing_total']:,}")
    c4.metric("Duplicate rows", f"{p['duplicate_rows']:,}")
    st.subheader("Dataset preview")
    st.dataframe(df.head(10), use_container_width=True)
    left,right = st.columns(2)
    with left:
        st.subheader("Column types")
        st.write({"Numerical": len(p["numeric"]), "Categorical / Other": len(p["categorical"])})
        st.write("**Numerical columns**")
        st.write(p["numeric"] or "None detected")
    with right:
        st.subheader("Dataset quality")
        st.dataframe(quality_report(df), use_container_width=True, hide_index=True)
