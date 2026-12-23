# DataLab – Automated Data Analysis & Visualization Platform

A dynamic web application built with **Python** and **Streamlit** that helps users upload, explore, clean, analyze, preprocess, visualize, and export tabular datasets through one interactive interface.

## Project Overview

DataLab is designed to reduce repetitive data-analysis work. Instead of writing a separate script for every dataset, users can upload a CSV or Excel file and use the platform's reusable analysis workflow. The application detects useful column types, presents data-quality information, supports configurable cleaning and preprocessing, and generates interactive visualizations and reports.

The project uses the **Stack Overflow Developer Survey 2026** as its main analysis context. General application features are intended to work with other compatible tabular datasets as well.

## Main Features

### 1. Dataset Upload & Exploration
- Upload CSV and Excel workbooks.
- Select an Excel worksheet.
- View dataset dimensions, column names, data types, and data previews.
- Inspect numerical and categorical columns and descriptive statistics.

### 2. Data Cleaning
- Detect and handle missing values using configurable strategies.
- Detect and remove exact duplicate rows.
- Review near-duplicate candidates before removal.
- Convert column data types.
- Standardize text values and common missing-value markers.
- Detect outliers using the Interquartile Range (IQR) method.

### 3. Exploratory Data Analysis (EDA)
- Descriptive statistics: mean, median, mode, standard deviation, minimum, and maximum.
- Frequency distributions.
- Group-by and aggregation analysis.
- Correlation analysis.
- Relationships between selected columns.

### 4. Interactive Data Visualization
The platform supports:
- Histogram
- Bar Chart
- Pie Chart
- Box Plot
- Scatter Plot
- Line Chart
- Correlation Heatmap

Charts are generated dynamically according to the selected columns and chart type.

### 5. Data Preprocessing
- Missing-data handling.
- Label Encoding.
- One-Hot Encoding.
- StandardScaler.
- MinMaxScaler.

Preprocessing is performed on a separate working copy so that the cleaned dataset is kept distinct.

### 6. Export & Reporting
- Download cleaned data as CSV or Excel.
- Export generated charts as HTML and, when the required image-export dependency is available, PNG.
- Generate a PDF analysis report.

### 7. Additional Capabilities
- Automatic data-quality summaries.
- Interactive data filtering.
- Automatic data-type detection.
- Modular code organization.
- User-facing error handling.
- Dataset-independent workflow for compatible tabular datasets.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Data loading, cleaning, and analysis |
| NumPy | Numerical operations |
| Plotly | Interactive visualizations |
| scikit-learn | Encoding and feature scaling |
| OpenPyXL / xlrd | Excel file support |
| ReportLab | PDF report generation |
| Kaleido | Static chart export (PNG) |

## Project Structure

```text
DataAnalysisPlatform_Updated/
├── app.py
├── requirements.txt
├── README.md
├── generate_report.py
├── .streamlit/
│   └── config.toml
├── test_data/
│   └── new_dataset_test.csv
├── utils/
│   ├── __init__.py
│   ├── analysis.py
│   ├── cleaning.py
│   ├── data_loader.py
│   ├── reports.py
│   └── state.py
└── views/
    ├── __init__.py
    ├── dashboard.py
    ├── data_explorer.py
    ├── data_cleaning.py
    ├── eda.py
    ├── visualization.py
    ├── preprocessing.py
    └── export.py
```

## Dataset

**Stack Overflow Developer Survey 2026**

The Stack Overflow Developer Survey 2026 workbook is provided separately and is used as the project dataset and analysis example.

[Open the project dataset](https://docs.google.com/spreadsheets/d/1QC-6LajemNdGmrfA7CM9FH0l-RlGrLJU/edit?usp=sharing)

A separate sample dataset is included in `test_data/` to verify that the application can also process data unrelated to the Stack Overflow survey.

The Stack Overflow survey analysis questions and their answers are documented in a separate Word reference file. This question-and-answer document is not part of the Streamlit application, and the application does not contain a Survey Questions page.

## Installation & Setup

### Requirements
- Python 3.10 or newer
- pip

### 1. Clone the repository

```bash
git clone https://github.com/Alaamamdouh9618523-glitch/DataLab-Analytics-Platform.git
cd DataLab-Analytics-Platform
```

### 2. (Recommended) Create a virtual environment

**Windows**
```powershell
py -m venv .venv
.venv\Scripts\activate
```

**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

On Windows, you can also use:

```powershell
py -m streamlit run app.py
```

Streamlit will display a local URL in the terminal. Open that URL in your browser.

## Typical Workflow

1. Upload a CSV file or an Excel workbook.
2. Select the worksheet if the uploaded file contains multiple sheets.
3. Review the Dashboard and Data Explorer.
4. Inspect data quality and apply the required cleaning operations.
5. Perform EDA and investigate relationships between columns.
6. Generate visualizations by selecting columns and chart types.
7. Apply encoding or scaling when needed.
8. Export the cleaned dataset, charts, and analysis report.

## Testing with a New Dataset

The `test_data/` directory contains a sample dataset for checking the platform's dataset-independent workflow.

For project validation, test the application with a dataset that was not used during development and verify:
- Upload and data profiling.
- Missing-value and duplicate handling.
- Type conversion and outlier detection.
- EDA and relationship analysis.
- Supported visualizations.
- Preprocessing operations.
- CSV, Excel, and report exports.

Record the results of the actual browser tests before describing them as passed.

## Notes & Limitations

- Some operations depend on the columns and data types available in the uploaded dataset.
- IQR outliers are statistical candidates and should be reviewed before removal.
- PNG chart export requires the compatible Kaleido image-export dependency; HTML export is an alternative.
- Large datasets may require additional memory and processing time.

## Project Deliverables

- Python source code.
- GitHub repository.
- Stack Overflow Developer Survey dataset (provided separately via the dataset link).
- Separate Word document containing the Stack Overflow survey analysis questions and answers.
- Functional Streamlit web application.
- Project documentation.
- Presentation slides.

## Team

**Project:** DataLab – Automated Data Analysis & Visualization Platform  
**Team Members:** Add team member names and student IDs here.  
**Course / Instructor:** Add course and instructor details here.

---

*Developed as an academic project to demonstrate practical data analysis, preprocessing, visualization, and web application development using Python.*
