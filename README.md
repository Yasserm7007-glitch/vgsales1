# Video Game Sales Analysis
## 🚀 Live Dashboard

Try the interactive dashboard here:

👉 https://vgsales1-zpes4gaftgkfe8jbvvppkk.streamlit.app

The dashboard provides interactive filters, sales trends, platform comparisons, regional insights, and data exploration.

An interactive data analytics project exploring video game sales across release years, platforms, genres, publishers, and regions.

## Project overview

This project uses the `vgsales.csv` dataset to explore patterns in the video game market. It combines an exploratory Jupyter Notebook with a Streamlit dashboard so users can inspect the data and interact with selected dimensions.

## Project structure

```text
vgsales1/
├── vgsales.csv
├── Project_vgsales_yasser.ipynb
├── app.py
├── requirements.txt
└── README.md
```

## Dashboard features

- KPI cards for record count, total global sales, platform count, and publisher count.
- Filters for release year, platform, genre, and publisher.
- Global sales trend by release year.
- Top 10 platforms by global sales.
- Global sales by genre.
- Regional sales comparison.
- Top 10 publishers by global sales.
- Filtered data table with CSV download.
- Data-quality snapshot showing missing values and data types.

## Tools and technologies

- Python
- Pandas
- NumPy
- Matplotlib and Seaborn (exploratory notebook)
- Streamlit
- Plotly

## Run locally

1. Clone or download this repository.
2. Make sure `vgsales.csv` is in the same folder as `app.py`.
3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

## Data preparation

The dashboard:
- Removes exact duplicate rows in memory.
- Converts year and sales fields to numeric values where available.
- Keeps records with a valid `Global_Sales` value for sales-based analysis.
- Labels missing platform, genre, and publisher values as `Unknown`.
- Does not overwrite or modify the original CSV file.

The original notebook is retained as the exploratory analysis work. The dashboard performs its own lightweight preparation when it loads the CSV.

## Dataset fields

The dashboard expects the following fields where available:

| Field | Description |
|---|---|
| `Name` | Video game title |
| `Platform` | Platform associated with the game |
| `Year` | Release year |
| `Genre` | Game genre |
| `Publisher` | Publisher name |
| `NA_Sales` | Sales recorded for North America |
| `EU_Sales` | Sales recorded for Europe |
| `JP_Sales` | Sales recorded for Japan |
| `Other_Sales` | Sales recorded for other regions |
| `Global_Sales` | Global sales value |

Sales are shown in the units supplied by the dataset. Check the original dataset documentation before making claims about the unit or source methodology.

## Current scope and limitations

This is a descriptive analytics project. The dashboard summarizes and compares the supplied records; it does not establish causal relationships or forecast future sales. Missing values and the dataset's coverage may affect comparisons.

## Future improvements

- Add a documented source citation and data dictionary.
- Add deeper analysis of regional genre preferences.
- Add validation tests for data preparation.
- Add screenshots of the dashboard and key findings.
- Add a reproducible environment or pinned dependency versions.

## Author

Yasir Al-Ghamdi
