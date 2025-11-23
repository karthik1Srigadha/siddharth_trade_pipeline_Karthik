# trade_pipeline.py
import re
import pandas as pd
import sqlite3
from datetime import datetime

# --------- CONFIG ----------
INPUT_XLSX = "../data/raw/Sample_Data_2.xlsx"

SHEET_NAME = 0
OUT_SQLITE = "trade_cleaned.db"
OUT_CSV = "../data/processed/trade_cleaned.csv"

# --------- LOAD EXCEL ----------
df = pd.read_excel(INPUT_XLSX, sheet_name=SHEET_NAME, dtype=str)

df = pd.read_csv('../data/processed/trade_cleaned.csv')
print(df.shape)
print(df['Year'].min(), df['Year'].max())
print(df[['Total Value (INR)','Duty Paid (INR)']].sum())
  # rows needing review


# Remove duplicate Excel columns
df = df.loc[:, ~df.columns.duplicated()]

# ---------- CLEAN & SELECT ONLY REQUIRED COLUMNS ----------
# Columns to keep (your dataset’s actual columns)
# --- Add Year and Month ---
df['Date of Shipment'] = pd.to_datetime(df['Date of Shipment'], errors='coerce')
df['Year'] = df['Date of Shipment'].dt.year
df['Month'] = df['Date of Shipment'].dt.month

keep_cols = {
    'Date of Shipment': 'Date of Shipment',
    'HSN Code': 'HSN Code',
    'Goods Description': 'Goods Description',
    'Quantity': 'Quantity',
    'Unit': 'Unit',
    'Unit Price (INR)': 'Unit Price (INR)',
    'Total Value (INR)': 'Total Value (INR)',
    'Duty Paid (INR)': 'Duty Paid (INR)',
    'Year': 'Year',
    'Month': 'Month'
}

clean_df = pd.DataFrame()

for old_name, new_name in keep_cols.items():
    clean_df[new_name] = df[old_name]

df = clean_df  # final cleaned df

# --------- PARSE / TYPE CLEANING ----------
df['Date of Shipment'] = pd.to_datetime(df['Date of Shipment'], dayfirst=True, errors='coerce')

# Numeric conversions
for c in ['Unit Price (INR)', 'Total Value (INR)', 'Duty Paid (INR)', 'Quantity']:
    df[c] = pd.to_numeric(df[c].astype(str).str.replace(",", ""), errors='coerce')

# --------- TEXT EXTRACTION HELPERS ----------
def clean_unit(u):
    if pd.isna(u): 
        return None
    s = str(u).strip().lower()
    mapping = {
        'pcs':'pcs','nos':'pcs','pieces':'pcs','piece':'pcs',
        'kg':'kg','kgs':'kg','kilogram':'kg',
        'mt':'mt','ton':'mt','tons':'mt'
    }
    for k,v in mapping.items():
        if k in s: return v
    return s

def extract_model(desc):
    labels = re.findall(r'(?:model|model no|model number|mfg)\s*[:\-]?\s*([A-Z0-9\-\/]+)', desc, flags=re.I)
    if labels: return labels[0]
    tokens = re.findall(r'\b([A-Za-z]{2,}\-?\d{1,}[A-Za-z\d\-]*)\b', desc)
    if tokens: return tokens[0]
    return None

def extract_capacity(desc):
    pattern = r'(\d+(?:[\.,]\d+)?\s?(?:ml|l|kg|g|mm|cm|m|hp|kw|ton|t))'
    m = re.search(pattern, desc, flags=re.I)
    return m.group(1).replace(" ", "") if m else None

def extract_embedded_qty(desc):
    m = re.search(r'(?:qty|quantity|qnty)\s*[:\-]?\s*(\d+)', desc, flags=re.I)
    if m: return int(m.group(1))
    m2 = re.search(r'\b(\d+)\s*(?:pcs|nos|pieces)\b', desc, flags=re.I)
    return int(m2.group(1)) if m2 else None

def extract_unit_price_usd(desc):
    m = re.search(r'\$\s*([0-9]+(?:[.,][0-9]+)?)', desc)
    if m: return float(m.group(1))
    m2 = re.search(r'USD\s*[:\-]?\s*([0-9]+(?:[.,][0-9]+)?)', desc, flags=re.I)
    if m2: return float(m2.group(1))
    return None

# --------- APPLY PARSING ----------
parsed_rows = []
for idx, row in df.iterrows():
    desc = str(row['Goods Description'] or "")
    parsed_rows.append({
        **row.to_dict(),
        'Model': extract_model(desc),
        'Capacity': extract_capacity(desc),
        'Embedded_Quantity': extract_embedded_qty(desc),
        'Unit_Price_USD': extract_unit_price_usd(desc),
        'Unit_std': clean_unit(row['Unit'])
    })

df_parsed = pd.DataFrame(parsed_rows)

# --------- FEATURE ENGINEERING ----------
df_parsed['Grand Total (INR)'] = df_parsed['Total Value (INR)'] + df_parsed['Duty Paid (INR)']

def qty_for_cost(row):
    if row['Embedded_Quantity'] not in (None, 0):
        return row['Embedded_Quantity']
    return row['Quantity']

df_parsed['Qty_for_Cost'] = df_parsed.apply(qty_for_cost, axis=1)

df_parsed['Landed_Cost_Per_Unit'] = df_parsed.apply(
    lambda r: (r['Grand Total (INR)'] / r['Qty_for_Cost']) if r['Qty_for_Cost'] else None,
    axis=1
)

df_parsed['Year'] = df_parsed['Date of Shipment'].dt.year

# Remove any duplicate columns
df_parsed = df_parsed.loc[:, ~df_parsed.columns.duplicated()]

# --------- EXPORT ----------
df_parsed.to_csv(OUT_CSV, index=False)

conn = sqlite3.connect(OUT_SQLITE)
df_parsed.to_sql('shipments', conn, if_exists='replace', index=False)

print("Done. Wrote:", OUT_CSV, OUT_SQLITE)
