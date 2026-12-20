from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "googleplaystore.csv"
OUTPUT_FILE = BASE_DIR / "googleplaystore_processed.csv"
PLOTS_DIR = BASE_DIR / "plots"

sns.set_theme(style="whitegrid")


def parse_installs(value):
    if pd.isna(value):
        return pd.NA
    text = str(value).replace(",", "").replace("+", "").strip()
    return pd.to_numeric(text, errors="coerce")


def parse_size(value):
    if pd.isna(value):
        return pd.NA
    text = str(value).strip()
    if text.endswith("M"):
        return pd.to_numeric(text[:-1], errors="coerce")
    if text.endswith("k"):
        return pd.to_numeric(text[:-1], errors="coerce") / 1024
    if text.lower() == "varies with device":
        return pd.NA
    return pd.NA


def rating_band(rating):
    if pd.isna(rating):
        return "Unknown"
    if rating < 3:
        return "Below 3"
    if rating < 4:
        return "3 to 4"
    if rating < 4.5:
        return "4 to 4.5"
    return "4.5 and above"


def popularity_tier(installs):
    if pd.isna(installs):
        return "Unknown"
    if installs >= 100_000_000:
        return "100M+"
    if installs >= 10_000_000:
        return "10M-100M"
    if installs >= 1_000_000:
        return "1M-10M"
    if installs >= 100_000:
        return "100K-1M"
    return "Below 100K"


def clean_dataset(df):
    cleaning = {}
    cleaning["initial_rows"] = len(df)

    df = df.copy()
    df.columns = [column.strip() for column in df.columns]

    text_columns = [
        "App", "Category", "Type", "Price", "Content Rating",
        "Genres", "Current Ver", "Android Ver",
    ]
    for column in text_columns:
        if column in df.columns:
            df[column] = df[column].astype("string").str.strip()

    cleaning["missing_before"] = int(df.isna().sum().sum())
    cleaning["exact_duplicates_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    df["Rating"] = pd.to_numeric(df["Rating"], errors="coerce")
    df["Reviews"] = pd.to_numeric(df["Reviews"], errors="coerce")
    df["Installs_numeric"] = df["Installs"].map(parse_installs)
    df["Price_numeric"] = df["Price"].map(
        lambda value: pd.to_numeric(str(value).replace("$", "").strip(), errors="coerce")
        if pd.notna(value) else pd.NA
    )
    df["Size_MB"] = df["Size"].map(parse_size)

    df["Last Updated"] = pd.to_datetime(df["Last Updated"], errors="coerce")
    df["Rating"] = df["Rating"].where(df["Rating"].between(1, 5), pd.NA)
    df["Reviews"] = df["Reviews"].where(df["Reviews"] >= 0, pd.NA)
    df["Installs_numeric"] = df["Installs_numeric"].where(df["Installs_numeric"] >= 0, pd.NA)
    df["Price_numeric"] = df["Price_numeric"].where(df["Price_numeric"] >= 0, pd.NA)
    df["Size_MB"] = df["Size_MB"].where(df["Size_MB"] >= 0, pd.NA)

    cleaning["invalid_numeric_rows"] = int(
        df[["Rating", "Reviews", "Installs_numeric", "Price_numeric"]].isna().any(axis=1).sum()
    )
    cleaning["missing_after_numeric_parsing"] = int(df.isna().sum().sum())
    cleaning["final_rows"] = len(df)
    return df, cleaning


def engineer_features(df):
    df = df.copy()

    # Core numeric transformations
    df["Log_Reviews"] = df["Reviews"].apply(lambda value: pd.NA if pd.isna(value) else np.log1p(value))
    df["Log_Installs"] = df["Installs_numeric"].apply(
        lambda value: pd.NA if pd.isna(value) else np.log1p(value)
    )
    df["Reviews_per_Install"] = (
        df["Reviews"] / df["Installs_numeric"].replace(0, pd.NA)
    ).where(df["Installs_numeric"].gt(0))
    df["Paid_App"] = df["Type"].str.casefold().eq("paid")
    df["Is_Free"] = df["Type"].str.casefold().eq("free")

    # Date features
    df["Update_Year"] = df["Last Updated"].dt.year
    df["Update_Month"] = df["Last Updated"].dt.month
    df["Update_Month_Name"] = df["Last Updated"].dt.month_name()
    df["Update_Weekday"] = df["Last Updated"].dt.day_name()

    # Categorical and text features
    df["Rating_Band"] = df["Rating"].map(rating_band)
    df["Popularity_Tier"] = df["Installs_numeric"].map(popularity_tier)
    df["Primary_Genre"] = df["Genres"].astype("string").str.split(";").str[0]
    df["App_Name_Length"] = df["App"].astype("string").str.len()

    # Aggregation features without target leakage
    df["Category_Median_Rating"] = df.groupby("Category", dropna=True)["Rating"].transform("median")
    df["Category_Median_Installs"] = df.groupby("Category", dropna=True)["Installs_numeric"].transform("median")
    df["Rating_vs_Category_Median"] = df["Rating"] - df["Category_Median_Rating"]

    return df


def save_eda_plots(df):
    PLOTS_DIR.mkdir(exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(df["Rating"].dropna(), bins=30, kde=True, ax=ax)
    ax.set(title="Distribution of App Ratings", xlabel="Rating", ylabel="Count")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "rating_distribution.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    top_categories = df["Category"].value_counts().head(15).index
    sns.countplot(data=df[df["Category"].isin(top_categories)], y="Category",
                  order=top_categories, ax=ax)
    ax.set(title="Top 15 App Categories", xlabel="App Count", ylabel="Category")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "top_categories.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    category_ratings = df.groupby("Category")["Rating"].median().nlargest(15)
    category_ratings.plot(kind="bar", ax=ax)
    ax.set(title="Top 15 Categories by Median Rating", xlabel="Category", ylabel="Median Rating")
    ax.tick_params(axis="x", rotation=75)
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "category_median_ratings.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(data=df[df["Type"].isin(["Free", "Paid"])], x="Type", y="Rating", ax=ax)
    ax.set(title="Rating Distribution by App Type", xlabel="Type", ylabel="Rating")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "rating_by_type.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    valid_installs = df[df["Installs_numeric"].notna() & df["Installs_numeric"].gt(0)]
    sns.scatterplot(data=valid_installs, x="Reviews", y="Installs_numeric",
                    alpha=0.25, ax=ax)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set(title="Reviews versus Installs", xlabel="Reviews (log scale)",
           ylabel="Installs (log scale)")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "reviews_vs_installs.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    free_paid_data = df[
        df["Price_numeric"].notna()
        & df["Price_numeric"].le(50)
        & df["Paid_App"].notna()
    ].copy()
    free_paid_data["Paid_App"] = free_paid_data["Paid_App"].astype(bool)
    sns.boxplot(data=free_paid_data, x="Paid_App", y="Rating", ax=ax)
    ax.set(title="Rating for Free versus Paid Apps", xlabel="Paid App",
           ylabel="Rating")
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Free", "Paid"])
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "free_vs_paid_rating.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    content_counts = df["Content Rating"].value_counts().head(8)
    content_counts.plot(kind="bar", ax=ax)
    ax.set(title="App Counts by Content Rating", xlabel="Content Rating", ylabel="Count")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "content_ratings.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    size_rating = df[df["Size_MB"].notna()]
    sns.scatterplot(data=size_rating, x="Size_MB", y="Rating", alpha=0.25, ax=ax)
    ax.set(title="App Size versus Rating", xlabel="App Size (MB)", ylabel="Rating")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "size_vs_rating.png", dpi=150)
    plt.close(fig)

    numeric_columns = ["Rating", "Reviews", "Installs_numeric", "Price_numeric", "Size_MB"]
    numeric_for_correlation = df[numeric_columns].apply(
        lambda column: pd.to_numeric(column, errors="coerce")
    )
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(numeric_for_correlation.corr(), annot=True, fmt=".2f",
                cmap="coolwarm", center=0, ax=ax)
    ax.set(title="Correlation Heatmap")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "correlation_heatmap.png", dpi=150)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5))
    yearly = df.groupby("Update_Year").size().dropna()
    yearly.plot(kind="line", marker="o", ax=ax)
    ax.set(title="Apps by Update Year", xlabel="Update Year", ylabel="App Records")
    fig.tight_layout()
    fig.savefig(PLOTS_DIR / "updates_by_year.png", dpi=150)
    plt.close(fig)


def main():
    df = pd.read_csv(INPUT_FILE)
    print("=== Task 1: Dataset Understanding ===")
    print(f"Original shape: {df.shape}")
    print(f"Memory usage: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    print("Columns:", ", ".join(df.columns))

    cleaned, cleaning = clean_dataset(df)
    cleaned = engineer_features(cleaned)

    print("\n=== Task 2: Cleaning Summary ===")
    for key, value in cleaning.items():
        print(f"{key}: {value}")
    print("Missing values in engineered data:")
    print(cleaned.isna().sum()[cleaned.isna().sum() > 0].sort_values(ascending=False).head(15))

    print("\n=== Task 3: Descriptive Statistics ===")
    print(cleaned[["Rating", "Reviews", "Installs_numeric", "Price_numeric", "Size_MB"]].describe())

    save_eda_plots(cleaned)

    cleaned.to_csv(OUTPUT_FILE, index=False)
    print(f"\nProcessed dataset saved to {OUTPUT_FILE}")
    print(f"Final shape: {cleaned.shape}")


if __name__ == "__main__":
    main()
