# 🏏 IPL Data Analytics Dashboard

An end-to-end exploratory data analysis app on IPL match data — season-wise
win/loss trends, top batsmen & bowlers, venue performance, toss impact, and
head-to-head team comparisons, all in an interactive Streamlit dashboard.

## Features

- **Season-wise Win/Loss Analysis** — stacked bar chart of wins per team per season
- **Top Batsmen & Bowlers** — leaderboards + individual strike rate explorer
- **Venue Performance Heatmap** — wins by team at each venue
- **Toss Impact Analysis** — does winning the toss actually help win the match?
- **Head-to-Head Comparison** (bonus) — pick any two teams and compare their record

## Tech Stack

Python, Pandas, Seaborn, Matplotlib, Streamlit

## Dataset

This app uses the standard Kaggle **"IPL Complete Dataset (2008–2020)"**:

👉 https://www.kaggle.com/datasets/patrickb1912/ipl-complete-csv-20082020

Download `matches.csv` and `deliveries.csv` and place them in a `data/`
folder in the project root:

```
ipl-data-analytics/
├── app.py
├── requirements.txt
├── README.md
└── data/
    ├── matches.csv
    └── deliveries.csv
```

## Setup & Run

```bash
# 1. Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

## Bonus Ideas Implemented / Possible Extensions

- [x] Head-to-head comparisons
- [ ] Player performance radar chart
- [ ] Match winner prediction model (scikit-learn classifier)
