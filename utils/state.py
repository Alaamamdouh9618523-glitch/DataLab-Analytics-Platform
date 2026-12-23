import streamlit as st

def init_state():
    defaults = {
        "original_df": None, "cleaned_df": None, "active_df": None,
        "file_name": "", "sheet_names": [], "last_chart_html": None,
        "last_chart_name": "visualization.html", "last_chart_png": None, "cleaning_log": [],
        "selected_sheet": None,
        "preprocessed_df": None
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
