from io import BytesIO
import pandas as pd
import streamlit as st
from utils.analysis import quality_report, descriptive_stats
from utils.reports import build_pdf_report


def render_export():
    st.title("Export & Download")
    df = st.session_state["cleaned_df"]
    filename = st.session_state.get("file_name", "Uploaded dataset")
    st.write(f"Current cleaned dataset: **{len(df):,} rows × {len(df.columns)} columns**")
    st.download_button("Download cleaned dataset (CSV)", df.to_csv(index=False).encode("utf-8-sig"),
                       "cleaned_dataset.csv", "text/csv", use_container_width=True)

    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Cleaned Data")
        quality_report(df).to_excel(writer, index=False, sheet_name="Data Quality")
        descriptive_stats(df).to_excel(writer, sheet_name="Descriptive Stats")
    st.download_button("Download cleaned dataset (Excel)", excel_buffer.getvalue(), "cleaned_dataset.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

    st.divider()
    st.subheader("Generated visualization")
    chart_html = st.session_state.get("last_chart_html")
    chart_png = st.session_state.get("last_chart_png")
    if chart_html:
        c1, c2 = st.columns(2)
        c1.download_button("Download chart (HTML)", chart_html,
                           st.session_state.get("last_chart_name", "visualization.html"), "text/html", use_container_width=True)
        if chart_png:
            c2.download_button("Download chart (PNG)", chart_png,
                               st.session_state.get("last_chart_name", "visualization.html").rsplit(".", 1)[0] + ".png",
                               "image/png", use_container_width=True)
        else:
            st.warning("PNG is not available in this environment. Install the Kaleido dependency from requirements.txt and restart Streamlit.")
    else:
        st.info("Create a chart in the Visualization section first; it will appear here for download.")

    st.divider()
    st.subheader("PDF analysis report")
    try:
        pdf_bytes = build_pdf_report(df, filename, original_df=st.session_state.get("original_df", df),
                                     cleaning_log=st.session_state.get("cleaning_log", []))
        st.download_button("Download analysis report (PDF)", pdf_bytes, "data_analysis_report.pdf",
                           "application/pdf", use_container_width=True)
    except Exception as exc:
        st.error(f"Could not generate PDF report: {exc}")
