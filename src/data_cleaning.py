import pandas as pd

# DATA EXTRACTION

df = pd.read_csv("data/raw/sales_dirty.csv")

# print(df)

print("\n --- ORIGINAL DATASET --- ")
print(f"Total Records: {len(df)}")

print(f"Dataset Shape: {df.shape}")


# MISSING VALUES

missing_values = df.isna().sum()

print("\n --- MISSING VALUES ---")
print(missing_values)


# DUPLICATE RECORDS

duplicate_count = df.duplicated().sum()

print("\n --- DUPLICATE RECORDS ---")
print(f"Duplicate Records: {duplicate_count}")

print(df.loc[df.duplicated()])


# DATA CLEANING

df = df.drop_duplicates().copy()

df["state"] = df["state"].str.strip()

df["state"] = df["state"].str.upper()

df["order_date"] = pd.to_datetime(
    df["order_date"],
    errors="coerce"
)

print("\n --- STANDARDIZED DATA ---")
print(df)


# DATA VALIDATION

valid_records = (
    df["order_id"].notna()
    & df["order_date"].notna()
    & df["product"].notna()
    & df["category"].notna()
    & df["state"].notna()
    & df["quantity"].notna()
    & df["unit_price"].notna()
    & (df["quantity"] > 0)
    & (df["unit_price"] > 0)
)

clean_df = df.loc[valid_records].copy()

reject_df = df.loc[~valid_records].copy()

print("\n --- DATA VALIDATION ---")
print(f"Valid Records: {len(clean_df)}")
print(f"Rejected Records: {len(reject_df)}")

print("\n --- REJECTED DATA ---")
print(reject_df)


# DATA TRANSFORMATION

clean_df["revenue"] = (
    clean_df["quantity"] * clean_df["unit_price"]
)

clean_revenue = clean_df["revenue"].sum()

print("\n --- CLEAN DATA REVENUE ---")
print(f"Total Revenue: ${clean_revenue:,.2f}")


# DATA EXPORT

clean_df.to_csv(
    "data/processed/sales_clean.csv",
    index=False
)

reject_df.to_csv(
    "data/processed/sales_rejected.csv",
    index=False
)

print("\n --- EXPORT COMPLETED ---")
print("Clean data exported successfully.")
print("Rejected data exported successfully.")