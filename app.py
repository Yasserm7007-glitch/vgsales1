from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="Video Game Sales | Analytics",
    page_icon="🎮",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "vgsales.csv"

SALES_COLUMNS = ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales", "Global_Sales"]
NUMERIC_COLUMNS = ["Year", *SALES_COLUMNS]


@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    """Load and lightly clean the source CSV without changing the original file."""
    df = pd.read_csv(path)
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.replace(" ", "_", regex=False)
    )

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remove exact duplicate records, preserving the source CSV.
    df = df.drop_duplicates().copy()

    # Keep rows with a usable global-sales value for sales-based KPIs/charts.
    if "Global_Sales" in df.columns:
        df = df[df["Global_Sales"].notna()].copy()

    if "Year" in df.columns:
        df["Year"] = df["Year"].round().astype("Int64")

    for col in ["Platform", "Genre", "Publisher"]:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str).str.strip()
            df.loc[df[col].eq(""), col] = "Unknown"

    return df


def format_number(value: float) -> str:
    return f"{value:,.2f}"


st.title("🎮 Video Game Sales Analytics")
st.caption(
    "An interactive exploration of video game sales by year, platform, genre, "
    "publisher, and region."
)

if not DATA_PATH.exists():
    st.error(
        "Could not find `vgsales.csv`. Place the dataset in the same folder as `app.py`."
    )
    st.stop()

try:
    data = load_data(str(DATA_PATH))
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

if data.empty:
    st.warning("The dataset has no usable rows after loading and cleaning.")
    st.stop()

required_for_dashboard = ["Global_Sales"]
missing_required = [c for c in required_for_dashboard if c not in data.columns]
if missing_required:
    st.error(f"Missing required column(s): {', '.join(missing_required)}")
    st.stop()

st.sidebar.header("Dashboard filters")
st.sidebar.caption("Choose one or more values. Clear a selection to include all values.")

filtered = data.copy()

if "Year" in data.columns and data["Year"].notna().any():
    year_values = data["Year"].dropna().astype(int)
    min_year, max_year = int(year_values.min()), int(year_values.max())
    if min_year < max_year:
        year_range = st.sidebar.slider(
            "Release year",
            min_value=min_year,
            max_value=max_year,
            value=(min_year, max_year),
        )
        filtered = filtered[
            filtered["Year"].between(year_range[0], year_range[1])
            | filtered["Year"].isna()
        ]

for column, label in [
    ("Platform", "Platform"),
    ("Genre", "Genre"),
    ("Publisher", "Publisher"),
]:
    if column in filtered.columns:
        options = sorted(filtered[column].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect(
            label,
            options=options,
            default=[],
            help="Leave empty to include all values.",
        )
        if selected:
            filtered = filtered[filtered[column].isin(selected)]

if filtered.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

st.caption(
    f"Showing **{len(filtered):,}** of **{len(data):,}** records after the selected filters."
)

# KPI row
total_sales = float(filtered["Global_Sales"].sum())
game_count = len(filtered)
platform_count = (
    filtered["Platform"].nunique() if "Platform" in filtered.columns else 0
)
publisher_count = (
    filtered["Publisher"].nunique() if "Publisher" in filtered.columns else 0
)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Games / records", f"{game_count:,}")
k2.metric("Global sales", format_number(total_sales))
k3.metric("Platforms", f"{platform_count:,}")
k4.metric("Publishers", f"{publisher_count:,}")

overview_tab, market_tab, data_tab = st.tabs(
    ["📊 Overview", "🌍 Market insights", "🧾 Data explorer"]
)

with overview_tab:
    left, right = st.columns(2)

    with left:
        if {"Year", "Global_Sales"}.issubset(filtered.columns):
            by_year = (
                filtered.dropna(subset=["Year"])
                .groupby("Year", as_index=False)["Global_Sales"]
                .sum()
                .sort_values("Year")
            )
            fig = px.line(
                by_year,
                x="Year",
                y="Global_Sales",
                markers=True,
                title="Global sales over time",
                labels={"Year": "Release year", "Global_Sales": "Global sales (dataset units)"},
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Year and Global_Sales columns are needed for the time trend.")

    with right:
        if {"Platform", "Global_Sales"}.issubset(filtered.columns):
            by_platform = (
                filtered.groupby("Platform", as_index=False)["Global_Sales"]
                .sum()
                .nlargest(10, "Global_Sales")
                .sort_values("Global_Sales")
            )
            fig = px.bar(
                by_platform,
                x="Global_Sales",
                y="Platform",
                orientation="h",
                title="Top 10 platforms by global sales",
                labels={"Platform": "Platform", "Global_Sales": "Global sales (dataset units)"},
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Platform and Global_Sales columns are needed for this chart.")

    if {"Genre", "Global_Sales"}.issubset(filtered.columns):
        by_genre = (
            filtered.groupby("Genre", as_index=False)["Global_Sales"]
            .sum()
            .sort_values("Global_Sales", ascending=False)
        )
        fig = px.bar(
            by_genre,
            x="Genre",
            y="Global_Sales",
            title="Global sales by genre",
            labels={"Global_Sales": "Global sales (dataset units)"},
        )
        fig.update_layout(xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)

with market_tab:
    region_columns = [
        c for c in ["NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales"]
        if c in filtered.columns
    ]

    if region_columns:
        regional = filtered[region_columns].sum().rename_axis("Region").reset_index(name="Sales")
        regional["Region"] = regional["Region"].str.replace("_Sales", "", regex=False)
        regional = regional.sort_values("Sales", ascending=False)
        fig = px.bar(
            regional,
            x="Region",
            y="Sales",
            title="Sales by region",
            labels={"Sales": "Sales (dataset units)"},
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(regional, use_container_width=True, hide_index=True)
    else:
        st.info("Regional sales columns were not found in this dataset.")

    if {"Publisher", "Global_Sales"}.issubset(filtered.columns):
        top_publishers = (
            filtered.groupby("Publisher", as_index=False)["Global_Sales"]
            .sum()
            .nlargest(10, "Global_Sales")
            .sort_values("Global_Sales")
        )
        fig = px.bar(
            top_publishers,
            x="Global_Sales",
            y="Publisher",
            orientation="h",
            title="Top 10 publishers by global sales",
            labels={"Global_Sales": "Global sales (dataset units)"},
        )
        st.plotly_chart(fig, use_container_width=True)

with data_tab:
    st.subheader("Filtered dataset")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

    csv_bytes = filtered.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=csv_bytes,
        file_name="filtered_video_game_sales.csv",
        mime="text/csv",
    )

    st.subheader("Data quality snapshot")
    quality = pd.DataFrame(
        {
            "Column": data.columns,
            "Missing values": [int(data[c].isna().sum()) for c in data.columns],
            "Data type": [str(data[c].dtype) for c in data.columns],
        }
    )
    st.dataframe(quality, use_container_width=True, hide_index=True)

st.divider()
st.caption(
    "Note: sales figures are displayed in the units supplied by the source dataset. "
    "Confirm the dataset's original documentation before interpreting or publishing units."
)
