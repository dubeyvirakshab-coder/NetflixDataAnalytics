
import pandas as pd

# Load cleaned dataset
df = pd.read_csv("Dataset/netflix_cleaned.csv")

print("========== DATA QUALITY REPORT ==========")

# 1. Dataset dimensions
print("\nDataset Shape:", df.shape)

# 2. Check duplicate records
print("\nDuplicate Records:", df.duplicated().sum())

# 3. Check missing values
print("\nMissing Values:")
print(df.isnull().sum())

# 4. Check data types
print("\nColumn Data Types:")
print(df.dtypes)

# 5. Check unique values
print("\nUnique Content Types:")
print(df["type"].unique())

# 6. Check release year range
print("\nRelease Year Range:")
print(df["release_year"].min(), "-", df["release_year"].max())

# 7. Check date_added conversion
df["date_added"] = pd.to_datetime(
    df["date_added"],
    errors="coerce"
)

print("\nInvalid or Missing Dates:", df["date_added"].isnull().sum())

print("\n========== VALIDATION COMPLETED ==========")
