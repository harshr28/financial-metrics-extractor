# financial-metrics-extractor
This Streamlit app extracts and structures key financial metrics and tables from PDF reports (typically quarterly earnings reports or annual financial statements) of **top IT sector companies in India**.

## Project Goal

Build a **comprehensive and structured database** from publicly available PDFs of Indian IT companies to:

- Enable financial metric comparison (Revenue, EBITDA, Net Income, etc.)
- Track performance over time (Quarter, Financial Year)
- Support visualizations and analysis in future iterations

##  Features

-  Upload any financial PDF report such as Investor summary for any IT company.
-  Automatically extract key financial metrics using smart pattern recognition.
-  Extract all tabular data from PDFs.
-  Export results into a well-structured Excel file with metrics and tables.
-  Focused on **Indian IT sector companies** like TCS, Infosys, Wipro, HCL Tech, Tech Mahindra, etc.

## 🛠 Setup Instructions

### 1. Clone this repo

```bash
git clone https://github.com/yourusername/financial-metrics-it-india.git
cd financial-metrics-it-india
```
### 2. Install dependencies
```bash
pip install -r requirements.txt
```
### 3. Run the Streamlit app
```bash
streamlit run app.py
