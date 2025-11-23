📌 Project Overview

This project builds a complete data ingestion → cleaning → analysis → visualization pipeline for international trade data (2017–2025).
It replaces manual Excel processes with automated workflows using Python, SQL, and Power BI.

The goal is to:

Parse unstructured trade descriptions

Clean and standardize data

Generate analytical metrics

Load into SQL

Build interactive dashboards for insights

📂 Project Structure
trade_project/
│
├── data/
│   ├── raw/
│   │   └── Sample_Data_2.xlsx
│   └── processed/
│       ├── trade_cleaned.csv
│       └── trade_cleaned.db
│
├── src/
│   └── trade_pipeline.py
│
├── sql/
│   ├── macro_trends.sql
│   ├── pareto_hsn.sql
│   └── supplier_analysis.sql
│
├── dashboards/
│   ├── trade_dashboard.pbix
│   └── trade_dashboard.pdf
│
└── docs/
    └── README.md

🧩 1. Data Pipeline
1.1 Raw Data

Input file:

data/raw/Sample_Data_2.xlsx


Contains shipment-level details including:

Date of Shipment

HSN Code

Goods Description (unstructured text)

Quantity / Unit

Unit/Total Value (INR and USD)

Duties

1.2 Cleaning & Parsing (trade_pipeline.py)
The pipeline performs:

✔ Load Excel
✔ Remove duplicate Excel header rows
✔ Convert Date of Shipment → datetime
✔ Create Year and Month columns
✔ Parse Goods Description (Model, Capacity, Unit Price USD)
✔ Compute engineered fields:

Grand Total (INR)

Landed Cost per Unit

Duty percentage

✔ Output final processed dataset to:

data/processed/trade_cleaned.csv
data/processed/trade_cleaned.db

🗄️ 2. SQL Analysis

Database file:

data/processed/trade_cleaned.db


Table:

shipments

2.1 Macro Trends (macro_trends.sql)

Calculates yearly:

Total Value (INR)

Total Duty Paid

Grand Total

YoY% growth

Works on SQLite.

2.2 Pareto Analysis (pareto_hsn.sql)

Finds:

Top 25 HSN codes

Their individual % contribution

Cumulative distribution (Pareto 80/20)

Works on SQLite.

2.3 Supplier Analysis (supplier_analysis.sql) ❗

⚠ IMPORTANT NOTE

The provided dataset does not contain any supplier name column, therefore supplier analysis cannot be performed.

So the SQL file contains:

SELECT 'Supplier data not available in the provided dataset' AS message;


This avoids SQL errors and documents the limitation clearly.

📊 3. Power BI Dashboard

Stored in:

dashboards/trade_dashboard.pbix
dashboards/trade_dashboard.pdf

Contains 5 dashboards:

1️⃣ Macro Dashboard

Total Imports

Duty Paid

YoY Growth

2️⃣ Category Drilldown

Based on parsed Model + Capacity

TreeMap / Sunburst hierarchy

3️⃣ Pareto HSN Dashboard

Top 25 HSN

Contribution %

Cumulative Pareto

4️⃣ Unit Economics Dashboard

Landed cost vs quantity

Scatter charts

5️⃣ Additional Insights

Multi-year performance

Category-wise comparisons

🧪 4. How to Run the Pipeline
Step 1 — Create virtual environment
cd trade_project
python -m venv .venv
.\.venv\Scripts\activate

Step 2 — Install required packages
pip install pandas openpyxl sqlite3

Step 3 — Run script
cd src
python trade_pipeline.py


Outputs are created into:

../data/processed/

🚀 5. Final Notes

The pipeline is fully automated.

All SQL queries tested in SQLite via VS Code SQLTools.

Dashboards designed according to assignment requirements.

Supplier analysis was skipped due to absence of supplier fields in data.

📧 Prepared by:

Karthik Srigadha