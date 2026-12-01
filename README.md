<div align="center">

# 🎬 CINEWISE AI

### Multi-Objective Movie Recommendation Intelligence Platform

*Discover Movies. Understand Taste. Experience Intelligence.*

![Python](https://img.shields.io/badge/Python-3.10%2B-7C5CFF?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-App-22D3EE?style=flat-square)
![Plotly](https://img.shields.io/badge/Plotly-Charts-A78BFA?style=flat-square)
![Pandas](https://img.shields.io/badge/Pandas-Data-38BDF8?style=flat-square)

</div>

---

## Overview

CineWise AI is an interactive analytics and recommendation dashboard that turns movie ratings into personalized, explainable recommendations. Upload your own movies and ratings files, explore user taste profiles, and generate recommendations that balance **accuracy**, **diversity** and **novelty**, with the balance controlled by you.

Everything in the app is calculated from the datasets you upload. No statistics are hardcoded.

---

## Features

### Premium Interface
- Dark cinematic theme with glassmorphism panels and violet/cyan accents
- Sticky glass navigation bar built into the header
- Space Grotesk and DM Sans typography, hover animations, responsive layout

### Overview Dashboard
- Live KPIs: movies, ratings, users, average rating, genres, recommendations generated
- Dataset status indicator and quick-action buttons
- Rating distribution and genre popularity charts

### Data Studio
- Upload **CSV, XLSX and XLS** files for movies and ratings
- Automatic column detection with manual re-mapping when headers differ
- Data quality report: rows read/kept, missing cells, duplicates removed, invalid rows dropped
- Dataset preview and download of cleaned data
- Clear, actionable errors for invalid files. Invalid uploads never silently fall back to sample data
- Optional bundled sample data, loaded only when you click the button

### User Insights
- Select any user from your uploaded ratings
- Total movies rated, average rating, top genre, genres explored
- Genre preference radar, genre distribution, rating histogram, activity over time
- Highest and lowest rated movies and a viewing profile summary

### Multi-Objective Recommendation Engine
- Three adjustable objectives (weights 0 to 2): **Accuracy, Diversity, Novelty**
- Choose how many recommendations to generate (3 to 30)
- Excludes movies the user has already rated and never repeats a movie
- Explanations generated from each movie's actual scores
- Search, genre filter and sorting on results
- Refresh for an alternative set, plus a downloadable watchlist
- Poster display when your movies file includes a `poster` column of image URLs

### Advanced Analytics
- Overall rating distribution and genre popularity
- Most-rated and highest-rated movies, with a minimum-ratings filter
- User engagement distribution and most active users
- Movie popularity distribution
- Recommendation objective comparison
- Genre diversity per user
- Filters for user, genre, rating range, movie title and date (when timestamps exist)

---

## How the Recommender Works

The engine is a transparent, rule-based scoring system. It does **not** use deep learning, reinforcement learning or SHAP.

| Objective | How it is calculated |
|---|---|
| **Accuracy** | 60% the user's genre affinity (smoothed average rating per genre) + 40% the movie's Bayesian-smoothed community rating |
| **Diversity** | Marginal genre gain: the share of a candidate's genres not yet covered by the list being built |
| **Novelty** | Low popularity plus genres the user has never rated, scaled by a quality gate |

**Final score** = `(wA × Accuracy + wD × Diversity + wN × Novelty) / (wA + wD + wN)`

Recommendations are built greedily, one pick at a time, so each new movie is scored against what is already in the list. This reduces genre repetition. Each card shows the objective that contributed most, with real numbers.

---

## Project Structure

```
cinewise_ai/
├── streamlit_app.py          # UI, navigation, pages, session state
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml           # Dark theme configuration
├── assets/
│   └── styles.css            # Premium styling
├── src/
│   ├── __init__.py
│   ├── data_loader.py        # File reading, column detection, cleaning, quality report
│   ├── recommender.py        # Multi-objective scoring engine
│   ├── visualizations.py     # Plotly chart builders
│   └── utils.py              # KPI cards and chart rendering helpers
└── data/
    └── sample_data/
        ├── generate.py       # Sample data generator
        ├── movies_sample.csv
        ├── movies_sample.xlsx
        └── ratings_sample.csv
```

---

## Installation

**Requirements:** Python 3.10 or newer

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO.git
cd YOUR_REPO

# 2. (Optional) create a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the app
streamlit run streamlit_app.py
```

The app opens at `http://localhost:8501`.

---

## Data Format

### Movies file

| Column | Required | Description |
|---|---|---|
| `movieId` | Yes | Unique movie identifier |
| `title` | Yes | Movie title |
| `genres` | Yes | Genres separated by `\|`, `,` or `;` (e.g. `Action\|Sci-Fi`) |
| `poster` | Optional | Image URL starting with `http` |
| `tags` | Optional | Free-text tags |

### Ratings file

| Column | Required | Description |
|---|---|---|
| `userId` | Yes | User identifier |
| `movieId` | Yes | Must match IDs in the movies file |
| `rating` | Yes | Numeric, on a **0 to 5** scale |
| `timestamp` | Optional | Unix seconds or a standard date format |

Common alternative headers (such as `user_id`, `movie_id`, `score`, `genre`, `date`) are detected automatically, and you can re-map any column manually in Data Studio.

---

## Usage Guide

1. Open **Data Studio** and upload your movies and ratings files, or click **Load bundled sample data**.
2. Review the data quality report and fix any errors shown.
3. Visit **Overview** to see your live KPIs and charts.
4. Open **User Insights**, pick a user and study their taste profile.
5. Go to **Recommendations**, choose a user, set the three weights and click **GENERATE MY RECOMMENDATIONS**.
6. Search, filter and sort the results, then save favorites to your watchlist.
7. Use **Analytics** to explore the full dataset with filters.

---

## Deployment

**Streamlit Community Cloud**
1. Push this project to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) and create a new app.
3. Select your repository, branch `main`, and main file `streamlit_app.py`.

---

## Tech Stack

- **Python**: core language
- **Streamlit**: web application framework
- **Pandas / NumPy**: data processing and scoring
- **Plotly**: interactive charts
- **OpenPyXL / xlrd**: Excel file support
- **CSS**: custom premium styling

---

## Known Limitations

- Ratings above 5 are rejected rather than rescaled. Rescale to 0 to 5 before uploading.
- Recommendations are heuristic and content-based (genres plus popularity). They do not use collaborative filtering or learned models.
- Very large datasets (hundreds of thousands of rows) may load slowly, because data is held in memory.

---

## Roadmap

- Collaborative filtering and matrix factorization
- Cold-start handling for new users
- Offline evaluation metrics (precision, coverage, intra-list diversity)
- Poster fetching through a movie metadata API

---

<div align="center">

**CINEWISE AI**

Multi-Objective Movie Recommendation Intelligence Platform

*Designed & Developed by **MOHAMED RIYAZ S***

</div>
