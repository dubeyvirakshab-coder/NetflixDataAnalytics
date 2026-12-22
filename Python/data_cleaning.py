
import pandas as pd
import numpy as np

# 1. Load original dataset
df = pd.read_csv("Dataset/netflix_titles.csv")

print("Original Dataset Shape:", df.shape)

# 2. Create a copy
df_clean = df.copy()

# 3. Check and remove duplicates
print("Duplicate Records:", df_clean.duplicated().sum())

df_clean.drop_duplicates(inplace=True)

# 4. Handle missing values
columns_to_fill = ["director", "cast", "country"]

for col in columns_to_fill:
    df_clean[col] = df_clean[col].fillna("Not Available")

# 5. Convert date_added into datetime
df_clean["date_added"] = pd.to_datetime(
    df_clean["date_added"].str.strip(),
    errors="coerce"
)

# 6. Remove unnecessary spaces
text_columns = df_clean.select_dtypes(
    include="object"
).columns

for col in text_columns:
    df_clean[col] = df_clean[col].str.strip()

# 7. Save cleaned dataset
df_clean.to_csv(
    "Dataset/netflix_cleaned.csv",
    index=False
)

# 8. Display results
print("\nData Cleaning Completed!")
print("Final Dataset Shape:", df_clean.shape)

print("\nRemaining Missing Values:")
print(df_clean.isnull().sum())
