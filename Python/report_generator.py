
import pandas as pd
from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def generate_pdf_report(df):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    # Custom styles

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=23,
        textColor=colors.HexColor("#E50914"),
        alignment=TA_CENTER,
        spaceAfter=10
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.HexColor("#E50914"),
        spaceBefore=15,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    # --------------------------------------------------
    # 1. REPORT HEADER
    # --------------------------------------------------

    story.append(
        Paragraph("NETFLIX ANALYTICS REPORT", title_style)
    )

    story.append(
        Paragraph(
            "Interactive Data Analytics Project",
            ParagraphStyle(
                "Subtitle",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.grey
            )
        )
    )

    story.append(Spacer(1, 15))

    generated_date = datetime.now().strftime(
        "%d %B %Y, %I:%M %p"
    )

    story.append(
        Paragraph(
            f"<b>Report Generated:</b> {generated_date}",
            normal_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Total Records Analyzed:</b> {len(df):,}",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------------------------
    # 2. KPI SUMMARY
    # --------------------------------------------------

    story.append(
        Paragraph("1. EXECUTIVE SUMMARY", heading_style)
    )

    total_titles = len(df)

    total_movies = int(
        (df["type"] == "Movie").sum()
    )

    total_tv_shows = int(
        (df["type"] == "TV Show").sum()
    )

    average_duration = df.loc[
        df["type"] == "Movie",
        "duration_minutes"
    ].mean()

    kpi_data = [
        ["Metric", "Value"],
        ["Total Titles", f"{total_titles:,}"],
        ["Movies", f"{total_movies:,}"],
        ["TV Shows", f"{total_tv_shows:,}"],
        [
            "Average Movie Duration",
            f"{average_duration:.2f} minutes"
            if pd.notna(average_duration)
            else "N/A"
        ]
    ]

    kpi_table = Table(
        kpi_data,
        colWidths=[3.2 * inch, 2.5 * inch]
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#E50914")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#F5F5F5")),
        ("PADDING", (0, 0), (-1, -1), 9)
    ]))

    story.append(kpi_table)

    # --------------------------------------------------
    # 3. CONTENT DISTRIBUTION
    # --------------------------------------------------

    story.append(
        Paragraph("2. CONTENT DISTRIBUTION", heading_style)
    )

    type_counts = df["type"].value_counts()

    distribution_data = [
        ["Content Type", "Total Titles", "Percentage"]
    ]

    for content_type, count in type_counts.items():

        percentage = (
            count / total_titles * 100
            if total_titles else 0
        )

        distribution_data.append([
            content_type,
            f"{count:,}",
            f"{percentage:.2f}%"
        ])

    distribution_table = Table(
        distribution_data,
        colWidths=[2.2 * inch, 1.7 * inch, 1.8 * inch]
    )

    distribution_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#E50914")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#F5F5F5"))
    ]))

    story.append(distribution_table)

    # --------------------------------------------------
    # 4. TOP COUNTRIES
    # --------------------------------------------------

    story.append(
        Paragraph("3. TOP 10 COUNTRIES", heading_style)
    )

    countries = (
        df["country"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    countries = countries[
        countries != "Not Available"
    ]

    top_countries = countries.value_counts().head(10)

    country_data = [
        ["Rank", "Country", "Number of Titles"]
    ]

    for rank, (country, count) in enumerate(
        top_countries.items(), start=1
    ):

        country_data.append([
            rank,
            country,
            f"{count:,}"
        ])

    country_table = Table(
        country_data,
        colWidths=[0.8 * inch, 3.2 * inch, 1.7 * inch]
    )

    country_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#E50914")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#F5F5F5"))
    ]))

    story.append(country_table)

    # --------------------------------------------------
    # 5. TOP GENRES
    # --------------------------------------------------

    story.append(
        Paragraph("4. TOP 10 GENRES", heading_style)
    )

    genres = (
        df["listed_in"]
        .dropna()
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )

    top_genres = genres.value_counts().head(10)

    genre_data = [
        ["Rank", "Genre", "Number of Titles"]
    ]

    for rank, (genre, count) in enumerate(
        top_genres.items(), start=1
    ):

        genre_data.append([
            rank,
            genre,
            f"{count:,}"
        ])

    genre_table = Table(
        genre_data,
        colWidths=[0.8 * inch, 3.2 * inch, 1.7 * inch]
    )

    genre_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#E50914")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("BACKGROUND", (0, 1), (-1, -1),
         colors.HexColor("#F5F5F5"))
    ]))

    story.append(genre_table)

    # --------------------------------------------------
    # 6. YEARLY CONTENT ADDITIONS
    # --------------------------------------------------

    story.append(
        Paragraph("5. YEARLY CONTENT ADDITIONS", heading_style)
    )

    if "year_added" in df.columns:

        yearly = (
            df.dropna(subset=["year_added"])
            .groupby("year_added")
            .size()
            .sort_values(ascending=False)
        )

        yearly_data = [
            ["Year", "Titles Added"]
        ]

        for year, count in yearly.head(10).items():

            yearly_data.append([
                int(year),
                f"{count:,}"
            ])

        yearly_table = Table(
            yearly_data,
            colWidths=[2.5 * inch, 2.5 * inch]
        )

        yearly_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#E50914")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F5F5F5"))
        ]))

        story.append(yearly_table)

    # --------------------------------------------------
    # 7. DURATION ANALYSIS
    # --------------------------------------------------

    story.append(
        Paragraph("6. DURATION ANALYSIS", heading_style)
    )

    movie_durations = df.loc[
        df["type"] == "Movie",
        "duration_minutes"
    ].dropna()

    if not movie_durations.empty:

        duration_data = [
            ["Metric", "Value"],
            [
                "Average Movie Duration",
                f"{movie_durations.mean():.2f} minutes"
            ],
            [
                "Median Movie Duration",
                f"{movie_durations.median():.2f} minutes"
            ],
            [
                "Longest Movie",
                f"{movie_durations.max():.0f} minutes"
            ],
            [
                "Shortest Movie",
                f"{movie_durations.min():.0f} minutes"
            ]
        ]

        duration_table = Table(
            duration_data,
            colWidths=[3.2 * inch, 2.5 * inch]
        )

        duration_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#E50914")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 8),
            ("BACKGROUND", (0, 1), (-1, -1),
             colors.HexColor("#F5F5F5"))
        ]))

        story.append(duration_table)

    # --------------------------------------------------
    # 8. FOOTER / DISCLAIMER
    # --------------------------------------------------

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            "<b>Project:</b> Netflix Data Analytics",
            normal_style
        )
    )

    story.append(
        Paragraph(
            "Technology: Python, Pandas, MySQL, Streamlit and Plotly.",
            normal_style
        )
    )

    story.append(
        Paragraph(
            "Note: This report analyzes Netflix catalogue metadata. "
            "It does not represent actual viewing figures, revenue "
            "or audience engagement.",
            normal_style
        )
    )

    # --------------------------------------------------
    # 9. BUILD PDF
    # --------------------------------------------------

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()
