
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================================
# 1. LOAD DATASET
# ==========================================================

df = pd.read_csv("Dataset/netflix_featured.csv")

print("=" * 60)
print("          NETFLIX DATA VISUALIZATION")
print("=" * 60)

print("\nDataset loaded successfully!")
print("Dataset Shape:", df.shape)


# ==========================================================
# 2. DATA QUALITY INVESTIGATION
# ==========================================================

print("\n\n1. INVESTIGATING INCORRECT RATINGS")
print("-" * 45)

# Netflix rating categories
valid_ratings = [
    "TV-MA", "TV-14", "TV-PG", "R", "PG-13",
    "TV-Y7", "TV-Y", "PG", "TV-G", "NR",
    "G", "TV-Y7-FV", "NC-17", "UR", "NC-17"
]

# Identify suspicious rating values
suspicious_ratings = df[
    ~df["rating"].isin(valid_ratings) & df["rating"].notna()
]

print("\nSuspicious rating records:")
print(suspicious_ratings[["show_id", "title", "type", "rating", "duration"]])

# Correct the misplaced duration values
for index, row in suspicious_ratings.iterrows():
    if pd.isna(row["duration"]):
        df.loc[index, "duration"] = row["rating"]

    df.loc[index, "rating"] = np.nan

print("\nSuspicious ratings corrected.")
print("Remaining missing ratings:", df["rating"].isna().sum())


# ==========================================================
# 3. VISUALIZATION SETTINGS
# ==========================================================

os.makedirs("Images", exist_ok=True)

sns.set_theme(style="whitegrid")

plt.rcParams["figure.figsize"] = (10, 6)
plt.rcParams["figure.dpi"] = 100

# ==========================================================
# 4. MOVIES VS TV SHOWS - PIE CHART
# ==========================================================

print("\n\n2. CREATING CONTENT DISTRIBUTION CHART")

content_counts = df["type"].value_counts()

plt.figure(figsize=(8, 8))

plt.pie(
    content_counts,
    labels=content_counts.index,
    autopct="%1.1f%%",
    startangle=90,
    explode=(0.05, 0),
    shadow=True
)

plt.title("Netflix Movies vs TV Shows Distribution",
          fontsize=15, fontweight="bold")

plt.savefig("Images/content_distribution.png",
            bbox_inches="tight")

plt.show()


# ==========================================================
# 5. TOP 10 COUNTRIES - BAR CHART
# ==========================================================

print("\n3. CREATING TOP COUNTRIES CHART")

countries = (
    df["country"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
)

countries = countries[countries != "Not Available"]

top_countries = countries.value_counts().head(10)

plt.figure(figsize=(12, 7))

sns.barplot(
    x=top_countries.values,
    y=top_countries.index
)

plt.title("Top 10 Countries by Netflix Titles",
          fontsize=15, fontweight="bold")

plt.xlabel("Number of Titles")
plt.ylabel("Country")

plt.tight_layout()

plt.savefig("Images/top_countries.png", bbox_inches="tight")
plt.show()


# ==========================================================
# 6. TOP 10 GENRES - BAR CHART
# ==========================================================

print("\n4. CREATING TOP GENRES CHART")

genres = (
    df["listed_in"]
    .dropna()
    .str.split(",")
    .explode()
    .str.strip()
)

top_genres = genres.value_counts().head(10)

plt.figure(figsize=(12, 7))

sns.barplot(
    x=top_genres.values,
    y=top_genres.index
)

plt.title("Top 10 Netflix Genres",
          fontsize=15, fontweight="bold")

plt.xlabel("Number of Titles")
plt.ylabel("Genre")

plt.tight_layout()

plt.savefig("Images/top_genres.png", bbox_inches="tight")
plt.show()


# ==========================================================
# 7. YEARLY CONTENT ADDITIONS - LINE CHART
# ==========================================================

print("\n5. CREATING YEARLY ADDITIONS CHART")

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

plt.figure(figsize=(12, 6))

sns.lineplot(
    x=yearly_content.index,
    y=yearly_content.values,
    marker="o",
    linewidth=2
)

plt.title("Netflix Content Added Each Year",
          fontsize=15, fontweight="bold")

plt.xlabel("Year")
plt.ylabel("Number of Titles")
plt.xticks(yearly_content.index.astype(int), rotation=45)

plt.tight_layout()

plt.savefig("Images/yearly_content_additions.png",
            bbox_inches="tight")

plt.show()


# ==========================================================
# 8. CONTENT RATINGS - BAR CHART
# ==========================================================

print("\n6. CREATING CONTENT RATINGS CHART")

rating_counts = df["rating"].value_counts()

plt.figure(figsize=(12, 7))

sns.barplot(
    x=rating_counts.values,
    y=rating_counts.index
)

plt.title("Netflix Content Rating Distribution",
          fontsize=15, fontweight="bold")

plt.xlabel("Number of Titles")
plt.ylabel("Rating")

plt.tight_layout()

plt.savefig("Images/content_ratings.png", bbox_inches="tight")
plt.show()


# ==========================================================
# 9. MOVIE DURATION - HISTOGRAM
# ==========================================================

print("\n7. CREATING MOVIE DURATION HISTOGRAM")

movies = df[df["type"] == "Movie"].copy()

# Extract numeric duration after correction
movies["duration_minutes"] = pd.to_numeric(
    movies["duration"].str.extract(r"(\d+)")[0],
    errors="coerce"
)

plt.figure(figsize=(12, 6))

sns.histplot(
    movies["duration_minutes"].dropna(),
    bins=30,
    kde=True
)

plt.title("Distribution of Netflix Movie Durations",
          fontsize=15, fontweight="bold")

plt.xlabel("Duration (Minutes)")
plt.ylabel("Number of Movies")

plt.tight_layout()

plt.savefig("Images/movie_duration_distribution.png",
            bbox_inches="tight")

plt.show()


# ==========================================================
# 10. SAVE CORRECTED DATASET
# ==========================================================

df.to_csv("Dataset/netflix_visualization_cleaned.csv",
          index=False)


# ==========================================================
# 11. COMPLETION REPORT
# ==========================================================

print("\n\n" + "=" * 60)
print("          VISUALIZATION COMPLETED")
print("=" * 60)

print("\nTotal Charts Created: 6")
print("Charts saved inside: Images/")
print("Corrected dataset saved:")
print("Dataset/netflix_visualization_cleaned.csv")

print("\nAll visualizations generated successfully!")
