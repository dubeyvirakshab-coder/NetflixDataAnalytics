
import pandas as pd
import numpy as np
 
# 1. LOAD FEATURE-ENGINEERED DATASET 

df = pd.read_csv("Dataset/netflix_featured.csv")

print("=" * 60)
print("          NETFLIX EXPLORATORY DATA ANALYSIS")
print("=" * 60)

print("\nDataset loaded successfully!")
print("Dataset Shape:", df.shape)

 
# 2. MOVIES VS TV SHOWS ANALYSIS 

print("\n\n1. MOVIES VS TV SHOWS ANALYSIS")
print("-" * 40)

content_distribution = df["type"].value_counts()

print("\nContent Distribution:")
print(content_distribution)

content_percentage = (
    df["type"].value_counts(normalize=True) * 100
)

print("\nContent Percentage:")
print(content_percentage.round(2))

 
# 3. TOP 10 CONTENT-PRODUCING COUNTRIES 

print("\n\n2. TOP 10 COUNTRIES ANALYSIS")
print("-" * 40)

countries = (
    df["country"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
)

countries = countries[countries != "Not Available"]

top_countries = countries.value_counts().head(10)

print("\nTop 10 Countries:")
print(top_countries)

 
# 4. TOP 10 NETFLIX GENRES 

print("\n\n3. TOP 10 GENRES ANALYSIS")
print("-" * 40)

genres = (
    df["listed_in"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
)

top_genres = genres.value_counts().head(10)

print("\nTop 10 Genres:")
print(top_genres)

 
# 5. YEARLY CONTENT ADDITION TRENDS 

print("\n\n4. YEARLY CONTENT ADDITION ANALYSIS")
print("-" * 40)

df["date_added"] = pd.to_datetime(
    df["date_added"],
    errors="coerce"
)

df["year_added"] = df["date_added"].dt.year

yearly_content = (
    df["year_added"]
    .dropna()
    .value_counts()
    .sort_index()
)

print("\nYearly Content Additions:")
print(yearly_content)

if not yearly_content.empty:
    print(
        "\nYear with Highest Content Addition:",
        yearly_content.idxmax()
    )

    print(
        "Maximum Content Added:",
        yearly_content.max()
    )

 
# 6. CONTENT RATING ANALYSIS 

print("\n\n5. CONTENT RATING ANALYSIS")
print("-" * 40)

rating_distribution = df["rating"].value_counts()

print("\nContent Rating Distribution:")
print(rating_distribution)

print(
    "\nMissing Ratings:",
    df["rating"].isnull().sum()
)



# 7. MOVIE DURATION ANALYSIS


print("\n\n6. MOVIE DURATION ANALYSIS")
print("-" * 40)

movies = df[df["type"] == "Movie"].copy()

average_duration = movies["duration_minutes"].mean()

median_duration = movies["duration_minutes"].median()

maximum_duration = movies["duration_minutes"].max()

minimum_duration = movies["duration_minutes"].min()

print("\nTotal Movies:", len(movies))

print(
    "Average Movie Duration:",
    round(average_duration, 2),
    "minutes"
)

print(
    "Median Movie Duration:",
    median_duration,
    "minutes"
)

print(
    "Longest Movie:",
    maximum_duration,
    "minutes"
)

print(
    "Shortest Movie:",
    minimum_duration,
    "minutes"
)


 
print("\n\n7. TV SHOW SEASON ANALYSIS")
print("-" * 40)

tv_shows = df[df["type"] == "TV Show"].copy()

average_seasons = tv_shows["duration_seasons"].mean()

print("\nTotal TV Shows:", len(tv_shows))

print(
    "Average Number of Seasons:",
    round(average_seasons, 2)
)

print(
    "Maximum Seasons:",
    tv_shows["duration_seasons"].max()
)

 

print("\n\n" + "=" * 60)
print("             EDA ANALYSIS COMPLETED")
print("=" * 60)

print("\nTotal Netflix Titles:", len(df))

print("Total Movies:", len(movies))

print("Total TV Shows:", len(tv_shows))

print("Total Columns:", len(df.columns))

print("\nAll analyses executed successfully!")
