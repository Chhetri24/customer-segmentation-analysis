import pandas as pd

# Load dataset
df = pd.read_csv(
    r"C:\Users\nisha\Downloads\halwa\OnlineRetail.csv",
    encoding="latin1"
)

# Remove missing customers
df = df.dropna(subset=["CustomerID"])

# Create Revenue column
df["Revenue"] = df["Quantity"] * df["UnitPrice"]

# Convert date column
df["InvoiceDate"] = pd.to_datetime(
    df["InvoiceDate"],
    format="mixed"
)

# Snapshot date for Recency calculation
snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

# Create RFM table
rfm = df.groupby("CustomerID").agg({
    "InvoiceDate": lambda x: (snapshot_date - x.max()).days,
    "InvoiceNo": "nunique",
    "Revenue": "sum"
})

rfm.columns = ["Recency", "Frequency", "Monetary"]

# RFM Scores
rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5,4,3,2,1])
rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1,2,3,4,5]
)
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 5, labels=[1,2,3,4,5])

# Combined Score
rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str) +
    rfm["F_Score"].astype(str) +
    rfm["M_Score"].astype(str)
)

# Customer Segments
def segment(row):
    if row["RFM_Score"] in ["555", "554", "545", "544"]:
        return "VIP Customer"
    elif int(row["R_Score"]) >= 4 and int(row["F_Score"]) >= 4:
        return "Loyal Customer"
    elif int(row["R_Score"]) <= 2:
        return "At Risk"
    else:
        return "Regular Customer"

rfm["Segment"] = rfm.apply(segment, axis=1)

print(rfm.head())

print("\nCustomer Segments:")
print(rfm["Segment"].value_counts())
rfm.to_csv("rfm_customers.csv")
print("RFM CSV created successfully!")
