import pandas as pd
import numpy as np

# Load cleaned dataset
df = pd.read_csv("Dataset/netflix_cleaned.csv")

print("Dataset loaded successfully!")
# Convert date_added into datetime
df["date_added"] = pd.to_datetime(
    df["date_added"],
    errors="coerce"
)

# Extract year
df["year_added"] = df["date_added"].dt.year

# Extract month number
df["month_added"] = df["date_added"].dt.month

print(df[["date_added", "year_added", "month_added"]].head())
# Extract numerical duration
df["duration_value"] = pd.to_numeric(
    df["duration"].str.extract(r"(\d+)")[0],
    errors="coerce"
)

# Extract duration unit
df["duration_unit"] = df["duration"].str.extract(
    r"([A-Za-z]+)"
)

print(df[["title", "type", "duration",
    "duration_value", "duration_unit"]].head(10))
# Movie duration in minutes
df["duration_minutes"] = df["duration_value"].where(
    df["duration_unit"].str.lower() == "min"
)

# TV show duration in seasons
df["duration_seasons"] = df["duration_value"].where(
    df["duration_unit"].str.lower().str.contains("season", na=False)
)
# Save the new dataset
df.to_csv(
    "Dataset/netflix_featured.csv",
    index=False
)

print("\nFeature Engineering Completed!")
print("New Dataset Shape:", df.shape)