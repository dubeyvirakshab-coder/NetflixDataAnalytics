
import os
import mysql.connector
import pandas as pd
import streamlit as st
import plotly.express as px
from dotenv import load_dotenv
import sys
from pathlib import Path

# Add project root to Python search path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Python.report_generator import generate_pdf_report


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Netflix Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM CSS
# ============================================================

st.markdown("""
<style>

    .stApp {
        background-color: #111111;
    }

    h1, h2, h3 {
        color: #E50914;
    }

    [data-testid="stMetric"] {
        background-color: #202020;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #383838;
    }

    [data-testid="stMetricValue"] {
        color: #FFFFFF;
        font-size: 30px;
    }

    [data-testid="stMetricLabel"] {
        color: #BBBBBB;
    }

    [data-testid="stSidebar"] {
        background-color: #1C1C1C;
    }

    .main-title {
        font-size: 38px;
        font-weight: bold;
        color: #E50914;
    }

    .subtitle {
        font-size: 17px;
        color: #AAAAAA;
    }

    .section-title {
        font-size: 23px;
        font-weight: bold;
        color: #FFFFFF;
    }

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


# ============================================================
# 4. MYSQL DATABASE CONNECTION
# ============================================================

@st.cache_data(ttl=300)
def load_data():

    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

    try:

        query = """
            SELECT *
            FROM netflix_titles
        """

        df = pd.read_sql(query, connection)

        return df

    finally:
        connection.close()


# ============================================================
# 5. LOAD DATASET
# ============================================================

st.markdown(
    '<div class="main-title">🎬 NETFLIX ANALYTICS DASHBOARD</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Explore Netflix Movies, TV Shows and Content Trends'
    '</div>',
    unsafe_allow_html=True
)

st.markdown("---")

try:

    with st.spinner("Connecting to MySQL database..."):

        df = load_data()

except Exception as error:

    st.error(f"Database connection failed: {error}")

    st.info(
        "Check your MySQL server, database name and .env configuration."
    )

    st.stop()


if df.empty:

    st.warning("No records found in the Netflix database.")
    st.stop()


# ============================================================
# 6. DATA PREPARATION
# ============================================================

df["type"] = df["type"].astype("string").str.strip()

df["release_year"] = pd.to_numeric(
    df["release_year"],
    errors="coerce"
)

df["year_added"] = pd.to_numeric(
    df["year_added"],
    errors="coerce"
)

df["date_added"] = pd.to_datetime(
    df["date_added"],
    errors="coerce"
)

df["duration_minutes"] = pd.to_numeric(
    df["duration_minutes"],
    errors="coerce"
)

df["duration_seasons"] = pd.to_numeric(
    df["duration_seasons"],
    errors="coerce"
)

# Extract numeric duration from original duration column

duration_extracted = pd.to_numeric(
    df["duration"].astype("string").str.extract(
        r"(\d+)"
    )[0],
    errors="coerce"
)

# Recover missing movie durations

movie_mask = df["type"] == "Movie"

df.loc[movie_mask, "duration_minutes"] = (
    df.loc[movie_mask, "duration_minutes"]
    .fillna(duration_extracted[movie_mask])
)

# Recover missing TV season values

tv_mask = df["type"] == "TV Show"

df.loc[tv_mask, "duration_seasons"] = (
    df.loc[tv_mask, "duration_seasons"]
    .fillna(duration_extracted[tv_mask])
)


# ============================================================
# 7. SIDEBAR FILTERS
# ============================================================

st.sidebar.title("🎛️ Dashboard Filters")

st.sidebar.markdown("---")

# Content type

content_types = sorted(
    df["type"].dropna().unique().tolist()
)

selected_types = st.sidebar.multiselect(
    "Select Content Type",
    options=content_types,
    default=content_types,
    key="content_type_filter_v2"
)

# Release year

valid_years = df["release_year"].dropna()

if valid_years.empty:

    st.sidebar.warning("No release-year data available.")

    selected_years = None

else:

    min_year = int(valid_years.min())
    max_year = int(valid_years.max())

    selected_years = st.sidebar.slider(
        "Select Release Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key="release_year_filter_v2"
    )

# Country

country_series = (
    df["country"]
    .dropna()
    .astype(str)
    .str.split(",")
    .explode()
    .str.strip()
)

all_countries = sorted(
    country_series[
        country_series != "Not Available"
    ].dropna().unique().tolist()
)

selected_countries = st.sidebar.multiselect(
    "Select Countries",
    options=all_countries,
    key="country_filter_v2"
)

# Rating

all_ratings = sorted(
    df["rating"].dropna().unique().tolist()
)

selected_ratings = st.sidebar.multiselect(
    "Select Ratings",
    options=all_ratings,
    key="rating_filter_v2"
)

# Refresh button

if st.sidebar.button(
    "🔄 Refresh Dashboard",
    use_container_width=True
):

    st.cache_data.clear()
    st.rerun()


# ============================================================
# 8. APPLY FILTERS
# ============================================================

filtered_df = df.copy()

# Content type filter
# Empty selection means all content types.

if selected_types:

    filtered_df = filtered_df[
        filtered_df["type"].isin(selected_types)
    ]

# Release year filter

if selected_years is not None:

    filtered_df = filtered_df[
        filtered_df["release_year"].between(
            selected_years[0],
            selected_years[1]
        )
    ]

# Country filter

if selected_countries:

    selected_country_set = set(selected_countries)

    filtered_df = filtered_df[
        filtered_df["country"].fillna("").apply(
            lambda value: bool(
                selected_country_set.intersection(
                    item.strip()
                    for item in value.split(",")
                )
            )
        )
    ]

# Rating filter

if selected_ratings:

    filtered_df = filtered_df[
        filtered_df["rating"].isin(selected_ratings)
    ]


# ============================================================
# 9. FILTER DIAGNOSTICS
# ============================================================

st.sidebar.markdown("---")

st.sidebar.subheader("📊 Data Status")

st.sidebar.caption(
    f"Database Records: {len(df):,}"
)

st.sidebar.caption(
    f"Filtered Records: {len(filtered_df):,}"
)


# ============================================================
# 10. KPI METRICS
# ============================================================

st.markdown("## 📌 Netflix Overview")

total_titles = len(filtered_df)

total_movies = int(
    (filtered_df["type"] == "Movie").sum()
)

total_tv_shows = int(
    (filtered_df["type"] == "TV Show").sum()
)

average_duration = filtered_df.loc[
    filtered_df["type"] == "Movie",
    "duration_minutes"
].mean()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Titles",
    f"{total_titles:,}"
)

col2.metric(
    "Movies",
    f"{total_movies:,}"
)

col3.metric(
    "TV Shows",
    f"{total_tv_shows:,}"
)

col4.metric(
    "Average Movie Duration",
    f"{average_duration:.2f} min"
    if pd.notna(average_duration)
    else "N/A"
)

st.markdown("---")


# ============================================================
# 11. DASHBOARD TABS
# ============================================================

tab1, tab2, tab3 = st.tabs([
    "📊 Overview",
    "🌍 Content Insights",
    "⭐ Ratings & Duration"
])


# ============================================================
# TAB 1: OVERVIEW
# ============================================================

with tab1:

    st.subheader("🎬 Movies vs TV Shows")

    if not filtered_df.empty:

        type_counts = (
            filtered_df["type"]
            .value_counts()
            .rename_axis("type")
            .reset_index(name="count")
        )

        fig1 = px.pie(
            type_counts,
            names="type",
            values="count",
            hole=0.45,
            title="Content Distribution",
            color="type",
            color_discrete_map={
                "Movie": "#E50914",
                "TV Show": "#777777"
            }
        )

        fig1.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111111",
            plot_bgcolor="#111111"
        )

        st.plotly_chart(
            fig1,
            use_container_width=True
        )

    else:

        st.warning("No data available for the selected filters.")

    # Yearly content additions

    st.subheader("📈 Yearly Content Additions")

    yearly = (
        filtered_df.dropna(subset=["year_added"])
        .groupby("year_added")
        .size()
        .reset_index(name="total_titles")
        .sort_values("year_added")
    )

    if not yearly.empty:

        fig2 = px.line(
            yearly,
            x="year_added",
            y="total_titles",
            markers=True,
            title="Netflix Content Added Each Year",
            labels={
                "year_added": "Year",
                "total_titles": "Number of Titles"
            }
        )

        fig2.update_traces(
            line_color="#E50914",
            marker_color="#FFFFFF"
        )

        fig2.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111111",
            plot_bgcolor="#111111"
        )

        st.plotly_chart(
            fig2,
            use_container_width=True
        )

    else:

        st.info("No yearly addition data available.")


# ============================================================
# TAB 2: CONTENT INSIGHTS
# ============================================================

with tab2:

    left, right = st.columns(2)

    # --------------------------------------------------------
    # TOP COUNTRIES
    # --------------------------------------------------------

    with left:

        st.subheader("🌍 Top 10 Countries")

        countries = (
            filtered_df["country"]
            .dropna()
            .astype(str)
            .str.split(",")
            .explode()
            .str.strip()
        )

        countries = countries[
            countries != "Not Available"
        ]

        top_countries = (
            countries.value_counts()
            .head(10)
            .rename_axis("country")
            .reset_index(name="count")
        )

        if not top_countries.empty:

            fig3 = px.bar(
                top_countries,
                x="count",
                y="country",
                orientation="h",
                title="Top Countries by Titles",
                color="count",
                color_continuous_scale="reds"
            )

            fig3.update_layout(
                template="plotly_dark",
                yaxis={
                    "categoryorder": "total ascending"
                },
                paper_bgcolor="#111111",
                plot_bgcolor="#111111"
            )

            st.plotly_chart(
                fig3,
                use_container_width=True
            )

        else:

            st.info("No country data available.")

    # --------------------------------------------------------
    # TOP GENRES
    # --------------------------------------------------------

    with right:

        st.subheader("🎭 Top 10 Genres")

        genres = (
            filtered_df["listed_in"]
            .dropna()
            .astype(str)
            .str.split(",")
            .explode()
            .str.strip()
        )

        top_genres = (
            genres.value_counts()
            .head(10)
            .rename_axis("genre")
            .reset_index(name="count")
        )

        if not top_genres.empty:

            fig4 = px.bar(
                top_genres,
                x="count",
                y="genre",
                orientation="h",
                title="Most Popular Genres",
                color="count",
                color_continuous_scale="reds"
            )

            fig4.update_layout(
                template="plotly_dark",
                yaxis={
                    "categoryorder": "total ascending"
                },
                paper_bgcolor="#111111",
                plot_bgcolor="#111111"
            )

            st.plotly_chart(
                fig4,
                use_container_width=True
            )

        else:

            st.info("No genre data available.")


# ============================================================
# TAB 3: RATINGS AND DURATION
# ============================================================

with tab3:

    left, right = st.columns(2)

    # --------------------------------------------------------
    # RATING DISTRIBUTION
    # --------------------------------------------------------

    with left:

        st.subheader("⭐ Content Ratings")

        ratings = (
            filtered_df["rating"]
            .dropna()
            .value_counts()
            .rename_axis("rating")
            .reset_index(name="count")
        )

        if not ratings.empty:

            fig5 = px.bar(
                ratings,
                x="rating",
                y="count",
                title="Rating Distribution",
                color="count",
                color_continuous_scale="reds"
            )

            fig5.update_layout(
                template="plotly_dark",
                paper_bgcolor="#111111",
                plot_bgcolor="#111111"
            )

            st.plotly_chart(
                fig5,
                use_container_width=True
            )

        else:

            st.info("No rating data available.")

    # --------------------------------------------------------
    # MOVIE DURATION
    # --------------------------------------------------------

    with right:

        st.subheader("⏱️ Movie Duration")

        movie_data = filtered_df[
            filtered_df["type"] == "Movie"
        ].dropna(subset=["duration_minutes"])

        if not movie_data.empty:

            fig6 = px.histogram(
                movie_data,
                x="duration_minutes",
                nbins=30,
                title="Movie Duration Distribution",
                labels={
                    "duration_minutes": "Duration (Minutes)"
                },
                color_discrete_sequence=["#E50914"]
            )

            fig6.update_layout(
                template="plotly_dark",
                paper_bgcolor="#111111",
                plot_bgcolor="#111111"
            )

            st.plotly_chart(
                fig6,
                use_container_width=True
            )

        else:

            st.info("No movie duration data available.")

    # --------------------------------------------------------
    # TV SHOW SEASONS
    # --------------------------------------------------------

    st.subheader("📺 TV Show Seasons Distribution")

    tv_data = filtered_df[
        filtered_df["type"] == "TV Show"
    ].dropna(subset=["duration_seasons"])

    if not tv_data.empty:

        season_counts = (
            tv_data["duration_seasons"]
            .value_counts()
            .sort_index()
            .rename_axis("seasons")
            .reset_index(name="count")
        )

        fig7 = px.bar(
            season_counts,
            x="seasons",
            y="count",
            title="Number of Seasons",
            labels={
                "seasons": "Number of Seasons",
                "count": "Number of TV Shows"
            },
            color_discrete_sequence=["#E50914"]
        )

        fig7.update_layout(
            template="plotly_dark",
            paper_bgcolor="#111111",
            plot_bgcolor="#111111"
        )

        st.plotly_chart(
            fig7,
            use_container_width=True
        )

    else:

        st.info("No TV show season data available.")


# ============================================================
# 12. DATASET EXPLORER
# ============================================================

st.markdown("---")

st.subheader("📋 Netflix Dataset Explorer")

st.caption(
    "Explore records retrieved directly from your MySQL database."
)

if not filtered_df.empty:

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )

    # Download filtered records

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download Filtered Dataset",
        data=csv_data,
        file_name="netflix_filtered_data.csv",
        mime="text/csv"
    )

else:

    st.warning("No records match your selected filters.")

# =====================================================
# PDF ANALYTICS REPORT
# =====================================================

st.markdown("---")

st.subheader("📄 Download Analytics Report")

st.write(
    "Generate a professional PDF report based on "
    "your currently selected dashboard filters."
)

pdf_report = generate_pdf_report(filtered_df)

st.download_button(
    label="📥 Download PDF Analytics Report",
    data=pdf_report,
    file_name="Netflix_Analytics_Report.pdf",
    mime="application/pdf"
)


# ============================================================
# 13. FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style="text-align:center; color:#888888;">

        <h4 style="color:#E50914;">
            NETFLIX ANALYTICS
        </h4>

        Built using Python | Streamlit | Plotly | MySQL

        <br><br>

        Data Analytics Project

    </div>
    """,
    unsafe_allow_html=True
)
