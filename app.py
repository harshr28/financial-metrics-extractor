```python
import streamlit as st
import PyPDF2
import re
import pandas as pd
import pdfplumber
from io import BytesIO

def extract_financial_metrics(file, tables):
    patterns = {
        "Revenue": re.compile(r"Revenue.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "EBITDA": re.compile(r"EBITDA.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "EBIT": re.compile(r"EBIT.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "Net Income": re.compile(r"Net Income.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "Gross Profit": re.compile(r"Gross Profits?.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "Profit": re.compile(r"Profit?.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "Depreciation and Amortization": re.compile(r"Depreciation & Amortisation.*?[\$]\s?([\d,]+(\.\d+)?)", re.IGNORECASE),
        "YoY Revenue Growth": re.compile(r"YoY\s*Revenue\s*Growth.*?([\d,]+(\.\d+)?)\s?%", re.IGNORECASE),
    }

    quarter_pattern = re.compile(r"Q\d\sFY’?\d{2}", re.IGNORECASE)
    financial_year_pattern = re.compile(r"FY’?\d{2}", re.IGNORECASE)

    reader = PyPDF2.PdfReader(file)
    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() or ""

    extracted_metrics = {}
    for table in tables:
        df = pd.DataFrame(table)
        for metric in patterns.keys():
            for col in df.columns:
                if isinstance(col, str) and metric.lower() in col.lower():
                    usd_match = patterns[metric].search(str(df.iloc[0, df.columns.get_loc(col)]))
                    if usd_match:
                        extracted_metrics[metric] = usd_match.group(1)
                    break

    for metric, pattern in patterns.items():
        if metric not in extracted_metrics:
            match = pattern.search(full_text)
            if match:
                extracted_metrics[metric] = match.group(1)

    quarter_match = quarter_pattern.search(full_text)
    financial_year_match = financial_year_pattern.search(full_text)
    extracted_metrics["Quarter"] = quarter_match.group(0) if quarter_match else None
    extracted_metrics["Financial Year"] = financial_year_match.group(0) if financial_year_match else None

    return extracted_metrics

def extract_tables(file):
    tables = []
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_tables = page.extract_tables()
            for table in page_tables:
                if table:
                    tables.append(pd.DataFrame(table))
    return tables

def save_to_excel(metrics, tables):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        ordered_metrics = {}

        if "Financial Year" in metrics:
            ordered_metrics["Financial Year"] = metrics["Financial Year"]
        if "Quarter" in metrics:
            ordered_metrics["Quarter"] = metrics["Quarter"]

        for metric, value in metrics.items():
            if metric not in ordered_metrics:
                ordered_metrics[metric] = value

        metrics_data = [{"Metric": key, "Value": value} for key, value in ordered_metrics.items()]
        metrics_df = pd.DataFrame(metrics_data)
        metrics_df.to_excel(writer, index=False, sheet_name="Metrics")

        for i, table in enumerate(tables):
            table.to_excel(writer, index=False, sheet_name=f"Table_{i+1}")

    output.seek(0)
    return output

st.title("📄 Financial Metrics and Table Extractor")
st.write("Upload a PDF to extract financial metrics and tables, then download as an Excel file.")

uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

if uploaded_file is not None:
    tables = extract_tables(uploaded_file)
    metrics = extract_financial_metrics(uploaded_file, tables)

    ordered_metrics = {}

    if "Financial Year" in metrics:
        ordered_metrics["Financial Year"] = metrics["Financial Year"]
    if "Quarter" in metrics:
        ordered_metrics["Quarter"] = metrics["Quarter"]

    for metric, value in metrics.items():
        if metric not in ordered_metrics:
            ordered_metrics[metric] = value

    st.write("### Extracted Metrics:")
    st.write(ordered_metrics)

    st.write("### Extracted Tables:")
    for i, table in enumerate(tables):
        st.write(f"#### Table {i+1}")
        st.write(table)

    excel_file = save_to_excel(ordered_metrics, tables)

    st.download_button(
        label="📥 Download Excel File",
        data=excel_file,
        file_name="financial_metrics_and_tables.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
