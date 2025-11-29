import pandas as pd
from sqlalchemy import create_engine
from tqdm import tqdm

df = pd.read_csv("../data/amazon_sales_report.csv")

connection_string = (
    "mssql+pyodbc://DANIL-PC\\SQLEXPRESS/AMAZON_SALES_REPORT?"
    "driver=ODBC Driver 17 for SQL Server&Trusted_Connection=yes"
)
engine = create_engine(connection_string, fast_executemany=True)

def parse_b2b(x):
    if pd.isna(x):
        return False
    s = str(x).strip().lower()
    if s in {"true", "t", "yes", "y", "1"}:
        return True
    if s in {"false", "f", "no", "n", "0"}:
        return False
    return False

orders_df = df[[
    "Order ID", "Date", "Status", "Fulfilment", "Sales Channel",
    "ship-service-level", "B2B", "fulfilled-by"
]].copy()

orders_df.rename(columns={
    "Order ID": "OrderID",
    "Sales Channel": "SalesChannel",
    "ship-service-level": "ShipServiceLevel",
    "fulfilled-by": "FulfilledBy"
}, inplace=True)

orders_df["Date"] = pd.to_datetime(
    orders_df["Date"],
    format="%m-%d-%y",
    errors="coerce"
)
orders_df["B2B"] = orders_df["B2B"].apply(parse_b2b).astype(bool)
orders_df = orders_df.drop_duplicates(subset=["OrderID"])

print("Loading Orders...")
for start in tqdm(range(0, len(orders_df), 1000), desc="Orders"):
    chunk = orders_df.iloc[start:start+1000]
    chunk.to_sql("Orders", engine, if_exists="append", index=False)
print("Orders loaded successfully")

products_df = df[["Order ID", "Category", "Size", "Qty", "Amount", "currency"]].copy()
products_df.rename(columns={"Order ID": "OrderID", "currency": "Currency"}, inplace=True)
products_df["Qty"] = pd.to_numeric(products_df["Qty"], errors="coerce")
products_df["Amount"] = pd.to_numeric(products_df["Amount"], errors="coerce")

print("Loading Products...")
for start in tqdm(range(0, len(products_df), 1000), desc="Products"):
    chunk = products_df.iloc[start:start+1000]
    chunk.to_sql("Products", engine, if_exists="append", index=False)
print("Products loaded successfully")

shipping_df = df[["Order ID", "Courier Status", "ship-city", "ship-state",
                  "ship-postal-code", "ship-country"]].copy()
shipping_df.rename(columns={
    "Order ID": "OrderID",
    "Courier Status": "CourierStatus",
    "ship-city": "ShipCity",
    "ship-state": "ShipState",
    "ship-postal-code": "ShipPostalCode",
    "ship-country": "ShipCountry"
}, inplace=True)

shipping_df = shipping_df.drop_duplicates(subset=["OrderID"])

print("Loading Shipping...")
for start in tqdm(range(0, len(shipping_df), 1000), desc="Shipping"):
    chunk = shipping_df.iloc[start:start+1000]
    chunk.to_sql("Shipping", engine, if_exists="append", index=False)
print("Shipping loaded successfully")