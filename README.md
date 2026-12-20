# Google Play Store EDA and Feature Engineering

**Repository:** `4SF25CI173_3C`

## Overview

This project performs Exploratory Data Analysis (EDA) and feature engineering on a Google Play Store app dataset. The dataset contains app names, categories, ratings, review counts, install counts, app sizes, prices, content ratings, genres, update dates, and Android requirements.

## Dataset Source

- Source: [Krishnaik06 Google Play Store Dataset](https://raw.githubusercontent.com/krishnaik06/playstore-Dataset/main/googleplaystore.csv)
- Format: CSV
- Original file: `googleplaystore.csv`
- Processed file: `googleplaystore_processed.csv`

## Objectives

- Assess missing values, duplicate records, invalid values, and inconsistent types.
- Perform univariate, bivariate, and multivariate EDA.
- Create meaningful features and validate them.
- Produce reproducible visualizations and a cleaned output dataset.

## Methodology

1. Inspected dimensions, columns, types, memory usage, and sample records.
2. Removed exact duplicate records and standardized text fields.
3. Parsed ratings, reviews, installs, prices, sizes, and update dates into numeric or datetime types.
4. Converted invalid ratings outside 1–5 and invalid negative numeric values to missing values.
5. Engineered date, text, numerical, categorical, and category-aggregation features.
6. Generated visualizations in the `plots/` directory.
7. Exported the final cleaned and transformed dataset.

## Engineered Features

| Feature | Logic | Relevance |
|---|---|---|
| `Log_Reviews` | Natural log of `Reviews + 1` | Compresses highly skewed review counts |
| `Log_Installs` | Natural log of `Installs_numeric + 1` | Makes install-count distributions easier to compare |
| `Reviews_per_Install` | Reviews divided by installs | Estimates user-review engagement |
| `Paid_App` | Boolean indicating a paid app | Separates paid and free app characteristics |
| `Is_Free` | Boolean indicating a free app | Useful for free-app analysis |
| `Update_Year` | Year extracted from update date | Identifies update trends |
| `Update_Month` | Numeric month extracted from update date | Supports seasonal analysis |
| `Update_Month_Name` | Month name extracted from update date | Human-readable monthly grouping |
| `Update_Weekday` | Weekday extracted from update date | Supports update timing patterns |
| `Rating_Band` | Rating grouped into rating ranges | Simplifies categorical rating comparisons |
| `Popularity_Tier` | Installs grouped into meaningful ranges | Summarizes market reach |
| `Primary_Genre` | Text before the first semicolon in `Genres` | Provides one consistent primary genre |
| `App_Name_Length` | Character count of app name | Tests whether naming length relates to outcomes |
| `Category_Median_Rating` | Median rating within category | Represents category-level rating baseline |
| `Category_Median_Installs` | Median installs within category | Represents category-level reach baseline |
| `Rating_vs_Category_Median` | Rating minus category median rating | Measures relative category performance |

## Key Visualizations

- `plots/rating_distribution.png`
- `plots/top_categories.png`
- `plots/category_median_ratings.png`
- `plots/rating_by_type.png`
- `plots/reviews_vs_installs.png`
- `plots/free_vs_paid_rating.png`
- `plots/content_ratings.png`
- `plots/size_vs_rating.png`
- `plots/correlation_heatmap.png`
- `plots/updates_by_year.png`

## Analysis Insights

The script output and generated plots support these findings:

1. The original dataset contains 10,841 rows and 13 columns; the final dataset contains 10,358 rows and 32 columns.
2. The original data contains 1,487 missing values across 13 columns before numeric parsing.
3. 483 exact duplicate rows were removed.
4. Ratings have a mean of 4.19 and range from 1.0 to 5.0.
5. The median app rating is 4.3, showing that ratings are concentrated toward the upper end of the scale.
6. Family is the largest category with 1,943 records, followed by Game with 1,121 and Tools with 843.
7. Books & Reference, Health & Fitness, and Events have the highest median category ratings at 4.5.
8. Paid apps have a median rating of 4.4 compared with 4.3 for free apps.
9. Reviews and installs have the strongest positive numerical relationship in the correlation analysis (0.635).
10. Rating has only weak correlations with installs (0.051), reviews (0.069), price (-0.022), and size (0.082).
11. Review and install distributions are highly right-skewed, with a maximum of 78.16 million reviews and 1 billion installs.
12. App size could not be parsed for 1,527 records because “Varies with device” or other nonnumeric values were treated as missing.

## Assumptions and Limitations

- “Varies with device” and unknown app sizes are treated as missing.
- Text such labels as `Free` and `Paid` are standardized by case-insensitive matching.
- Aggregate category features use data available in the full dataset and are descriptive; they should be recalculated inside training folds if used for predictive modeling.
- The data is a historical snapshot and may not reflect current Play Store values.
- Duplicate app entries may represent different app records or versions and require domain judgment.

## Run Instructions

```bash
pip install -r requirements.txt
python eda_feature_engineering.py
```

The script prints dataset dimensions, cleaning changes, and descriptive statistics, and writes:

- `googleplaystore_processed.csv`
- all PNG files in `plots/`
