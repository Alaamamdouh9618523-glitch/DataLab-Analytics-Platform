import streamlit as st
import pandas as pd
from utils.data_loader import load_uploaded_file, dataset_profile, file_fingerprint, get_excel_sheet_names
from utils.state import init_state
from views.dashboard import render_dashboard
from views.data_explorer import render_data_explorer
from views.data_cleaning import render_data_cleaning
from views.eda import render_eda
from views.visualization import render_visualization
from views.preprocessing import render_preprocessing
from views.export import render_export

st.set_page_config(page_title="DataLab | Analytics Studio", page_icon="📊", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { --navy:#10243A; --blue:#2563EB; --ink:#172B4D; --muted:#64748B; --line:#E5EAF2; --surface:#FFFFFF; }
.stApp, [data-testid="stAppViewContainer"] { background:#F4F7FB !important; color:var(--ink) !important; }
[data-testid="stHeader"] { background:rgba(244,247,251,.92) !important; }
[data-testid="stMain"] * { color:var(--ink); }
.block-container { max-width:1440px; padding:2.1rem 2.4rem 3rem; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#10243A 0%,#173B5E 100%) !important; border-right:1px solid #203B58; }
[data-testid="stSidebar"] * { color:#F4F7FB !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] section { background:#1C3855; border:1px dashed #6D8AA8; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] small { color:#D7E3F0 !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label { background:rgba(255,255,255,.045); border-radius:9px; padding:7px 10px; margin:2px 0; }
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background:rgba(255,255,255,.12); }
h1,h2,h3 { color:#10243A !important; letter-spacing:-.025em; }
h1 { font-weight:800 !important; }
p, label, .stCaption { color:#52647A; }
div[data-testid="stMetric"] { background:#FFFFFF; border:1px solid #E4EAF2; border-radius:15px; padding:17px 19px; box-shadow:0 3px 12px rgba(16,36,58,.045); }
div[data-testid="stMetric"] label { color:#64748B !important; font-weight:600; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#10243A !important; font-weight:750; }
[data-testid="stDataFrame"], [data-testid="stTable"] { background:#FFFFFF; border:1px solid #E5EAF2; border-radius:12px; }
.stButton>button, .stDownloadButton>button { background:#2563EB; color:#FFFFFF !important; border:0; border-radius:9px; font-weight:650; padding:.55rem 1rem; }
.stButton>button:hover, .stDownloadButton>button:hover { background:#1D4ED8; color:#FFFFFF !important; }
[data-testid="stSelectbox"] div, [data-testid="stMultiSelect"] div, [data-testid="stTextInput"] input { border-radius:9px; }
[data-testid="stAlert"] { border-radius:11px; }
hr { border-color:#E3EAF2 !important; }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.18) !important; }
/* Keep labels readable when Streamlit's browser theme differs from the app theme. */
[data-testid="stWidgetLabel"] p, [data-testid="stMarkdownContainer"] p { color:inherit; }
</style>
""", unsafe_allow_html=True)

init_state()
st.sidebar.markdown("<div style='font-size:25px;font-weight:800;color:white;margin:4px 0 2px'>▦ DataLab</div><div style='font-size:12px;color:#C5D5E5;margin-bottom:22px'>ANALYTICS STUDIO</div>", unsafe_allow_html=True)
uploaded = st.sidebar.file_uploader("Upload CSV or Excel", type=["csv", "xlsx", "xls"])
if uploaded is not None:
    try:
        fingerprint = file_fingerprint(uploaded)
        selected_sheet = None
        if uploaded.name.lower().endswith((".xlsx", ".xls")):
            sheet_names = get_excel_sheet_names(uploaded)
            preferred = next((name for name in sheet_names if str(name).strip().casefold() == "data"), sheet_names[0])
            current_index = sheet_names.index(preferred)
            selected_sheet = st.sidebar.selectbox(
                "Excel worksheet", sheet_names, index=current_index, key=f"excel_sheet_{fingerprint[:12]}"
            )
        upload_token = (fingerprint, selected_sheet)
        if st.session_state.get("last_upload_token") != upload_token:
            df, sheet_names = load_uploaded_file(uploaded, sheet_name=selected_sheet)
            st.session_state["original_df"] = df.copy()
            st.session_state["cleaned_df"] = df.copy()
            st.session_state["active_df"] = df.copy()
            st.session_state["file_name"] = uploaded.name
            st.session_state["selected_sheet"] = selected_sheet
            st.session_state["sheet_names"] = sheet_names
            st.session_state["last_upload_token"] = upload_token
            st.session_state["cleaning_log"] = []
            st.session_state["preprocessed_df"] = None
            st.session_state["last_chart_html"] = None
            st.session_state["last_chart_png"] = None
            st.sidebar.success(f"Loaded: {uploaded.name}")
    except Exception as exc:
        st.sidebar.error(f"Could not read file: {exc}")

if st.session_state.get("original_df") is None:
    st.title("Automated Data Analysis & Visualization Platform")
    st.write("Upload a CSV or Excel dataset to begin. The application detects columns and adapts its analysis automatically.")
    st.info("Supported formats: CSV, XLSX and XLS. For Excel workbooks, choose the worksheet to analyze; the Data sheet is preselected when available.")
    st.markdown("### Included modules")
    cols = st.columns(4)
    for col, title, desc in zip(cols, ["Explore", "Clean", "Analyze", "Visualize"], ["Inspect rows and types", "Handle missing values and outliers", "Run statistics and correlations", "Build interactive charts"]):
        with col:
            st.subheader(title)
            st.caption(desc)
    st.stop()

df = st.session_state["cleaned_df"]
st.sidebar.divider()
st.sidebar.markdown("<div style='font-size:11px;font-weight:700;letter-spacing:1.4px;color:#AFC3D8;margin:4px 0 8px'>WORKSPACE</div>", unsafe_allow_html=True)
page = st.sidebar.radio("Navigation", [
    "Dashboard", "Data Explorer", "Data Cleaning", "Exploratory Data Analysis",
    "Visualization", "Data Preprocessing", "Export & Download"
])
st.sidebar.markdown(f"<div style='font-size:11px;color:#C5D5E5;margin-top:18px;overflow-wrap:anywhere'>CURRENT DATASET<br><b>{st.session_state.get('file_name', 'Uploaded data')}</b></div>", unsafe_allow_html=True)
if page == "Dashboard":
    render_dashboard(df)
elif page == "Data Explorer":
    render_data_explorer(df)
elif page == "Data Cleaning":
    render_data_cleaning()
elif page == "Exploratory Data Analysis":
    render_eda(df)
elif page == "Visualization":
    render_visualization(df)
elif page == "Data Preprocessing":
    render_preprocessing(df)
elif page == "Export & Download":
    render_export()
