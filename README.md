# Tourism Experience Analyses:

**[Live Demo](https://ishank-tourism.vercel.app/)** · [API and database health](https://ishank-tourism.vercel.app/api/health)

The API ranks attractions through SQL joins on aggregate visitor overlap. The database contains no visitor identifiers. Run `python hosted/index_catalog.py` from the project root to build `hosted/visits.db` from `demo/data.js` before deployment. Source files for the Streamlit rating and visit classifiers are separate. Include that generated database in the release. No credentials are required.

## Full-stack setup

Use Python 3.12. From `hosted/`, run `python -m pip install -r requirements.txt uvicorn`, then `python -m uvicorn main:app --no-access-log`. Deploy only the prepared `hosted/` directory. The FastAPI client and API use the same origin. Keep credentials outside Git.

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work and release criteria

1. **Hardening.** Test overlap thresholds, duplicate attraction names and empty recommendation sets.
2. **Infrastructure and CI/CD.** Build and validate a fresh aggregate SQLite artifact before promoting the API.
3. **Observability and benchmarks.** Compare three ranking modes using coverage, recommendation quality and response time.
4. **Feature expansion.** Add evidence for each recommendation and evaluate opt-in itinerary feedback.

## Earlier static edition and development notes

The Pages address redirects to the hosted service. Run the offline edition locally using the instructions below.

**Local offline edition**

Explore recommendations based on shared visitors and attraction type. Run `python build_demo.py` to refresh the aggregate catalog from the local CSV. The local Streamlit app adds rating prediction and visit-mode classification.

Run the browser demo from the repository root with `python -m http.server 8080 --directory demo` and open [localhost:8080](http://localhost:8080). It uses HTML, CSS and JavaScript without a build step, server credentials or uploads.

For the Python 3.11 and Streamlit app, start in a clean virtual environment.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

No environment variables are required. The Python app requires the CSVs and trusted model artifacts in `models/`. The hosted API reads aggregate statistics only.

Classification, prediction, and recommendation system for tourism data — an end-to-end supervised learning project covering rating regression, visit-mode classification, and a hybrid recommender, deployed as an interactive Streamlit application.

![Python](https://img.shields.io/badge/python-3.11-blue)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-orange)
![Streamlit](https://img.shields.io/badge/streamlit-1.56-red)
![Regression R²](https://img.shields.io/badge/regression%20R%C2%B2-0.7482-brightgreen)
![Classification F1](https://img.shields.io/badge/classification%20weighted%20F1-0.4527-yellow)
![Recommender Recall@5](https://img.shields.io/badge/recommender%20Recall%405-0.7310-blueviolet)

---

## Overview

This project analyses a multi-table tourism dataset spanning 9 relational Excel tables, 52,930 transactions, 33,530 unique users, and 30 curated attractions across 5 continents, to deliver three production-ready modules:

1. **Predict attraction ratings** (1–5) from traveller demographics, visit context, and engineered behavioural aggregates — the best of 11 regression algorithms reaches **R² = 0.748** (RMSE 0.487).
2. **Predict visit mode** — Business, Couples, Family, Friends, or Solo — with full probability breakdowns across all five classes, using a Random Forest classifier selected for deployment.
3. **Recommend personalised attractions** via item-based collaborative filtering (cosine similarity on the user–item matrix), TF-IDF content-based filtering, and a hybrid weighted blend of both signals.

All three modules are served through a Streamlit app with six pages, interactive EDA with live filters, a full model leaderboard, and a custom dark/light theme.

### Key capabilities

- Full data pipeline from 9 raw Excel tables to a modelling-ready master dataset with engineered behavioural features
- 11 regression and 9 classification algorithms trained under identical, documented conditions
- Per-user and per-attraction behavioural aggregates (rating tendency, engagement, historical quality, popularity)
- Item-based collaborative filtering + TF-IDF content-based filtering + tunable hybrid recommender
- Offline recommender evaluation (leave-one-out, Precision@5 / Recall@5 / coverage)
- Six business-style SQL queries (CTEs, window functions, CASE segmentation) via in-memory SQLite
- SHAP explainability for both supervised models
- Interactive Streamlit app: EDA explorer, two predictors with probability/gauge outputs, recommendation engine, and model leaderboard
- All trained artifacts persisted with joblib and shipped in `models/`

---

## Architecture

### End-to-end pipeline

```mermaid
flowchart TD
    A[9 raw Excel tables] --> B[Notebook: merge + clean + decode FKs]
    B --> C[master_df - 52,930 x 30]
    C --> D[Feature engineering: Season, Quarter, user + attraction aggregates]
    D --> E[Regression - 11 models]
    D --> F[Classification - 9 models]
    D --> G[Recommender - collab + content]
    E --> H[LightGBM - RMSE 0.487 / R2 0.748]
    F --> I[Random Forest - weighted F1 0.453]
    G --> J[Hybrid recommender - Recall@5 0.731]
    H & I & J --> K[models/ artifacts via joblib]
    K --> L[Streamlit app - 6 pages]
```

### Recommendation pipeline

```mermaid
flowchart LR
    A[User-item rating matrix 33,530 x 30] --> B[Transpose + cosine similarity]
    B --> C[Item-based collaborative scores]
    D[Attraction name, type, city] --> E[TF-IDF vectors + cosine similarity]
    E --> F[Content-based scores]
    C --> G["Hybrid: α × CF + (1 − α) × content"]
    F --> G
    G --> H[Top-N unvisited attractions]
```

---

## Repository structure

```
Tourism-Experience-Analytics-System/
├── app.py                               Streamlit application (6 pages, dark/light theme)
├── tourism_experience_analytics.ipynb   Full pipeline: EDA, SQL, modelling, explainability, export
├── models/
│   ├── best_regression_model.pkl        LightGBM regressor (0.56 MB)
│   ├── best_classification_model.pkl    Random Forest classifier (38 MB)
│   ├── regression_scaler.pkl            StandardScaler for the regression feature space
│   ├── classification_scaler.pkl        StandardScaler for the classification feature space
│   ├── use_sc_reg.pkl / use_sc_clf.pkl  Flags: whether each model expects scaled input
│   ├── label_encoder_mode.pkl           Visit-mode label encoder (5 classes)
│   ├── collab_similarity.pkl            Item-item cosine similarity (collaborative)
│   ├── content_similarity.pkl           Item-item TF-IDF similarity (content-based)
│   ├── user_item_matrix.pkl             33,530 × 30 user-item rating matrix
│   ├── feature_meta.pkl                 Feature order, encodings, and all benchmark results
│   ├── master_df.csv                    Cleaned master dataset (52,930 × 30)
│   └── df_item.csv                      Attraction catalogue (30 rows)
├── requirements.txt
├── .gitignore
└── README.md                            Project documentation (this file)
```

---

## Dataset

The raw dataset spans 9 relational Excel tables — Transaction, User, City, Country, Region, Continent, Item, Mode, Type. The Transaction table is the analytical core; every other table is decoded via foreign-key joins.

| Step | Action |
|---|---|
| 1 | Loaded all 9 Excel tables and joined lookup tables to the transaction core |
| 2 | Removed rows where `VisitMode = 0` (unknown travel mode — no classification target) |
| 3 | Decoded all foreign-key IDs to human-readable labels; unresolved lookups filled with `"Unknown"` |
| 4 | Coerced `CityId` from float64 (NaN artifacts from Excel) to int before joining |
| 5 | Engineered `Season` (meteorological) and `Quarter` from `VisitMonth` |
| 6 | Computed user-level aggregates: `UserAvgRating`, `UserVisitCount` |
| 7 | Computed attraction-level aggregates: `AttractionAvgRating`, `AttractionVisitCount` |
| 8 | Label-encoded `VisitModeLabel`, `Season`, and `Quarter` for modelling |

**Result: a 52,930 × 30 master dataset with 14 model features.**

### Visit-mode class distribution

The classification target is heavily imbalanced — a defining constraint on achievable accuracy:

| Class | Transactions | Share |
|---|---|---|
| Business | 623 | 1.2% |
| Couples | 21,620 | 40.8% |
| Family | 15,217 | 28.7% |
| Friends | 10,945 | 20.7% |
| Solo | 4,525 | 8.5% |

---

## SQL-Based Exploration

Six production-style queries were run via Python's built-in `sqlite3` module on an in-memory database loaded from the master DataFrame:

| Query | Business Question Answered |
|---|---|
| Q1 | Top 10 attractions by average rating (minimum 100 visits, `HAVING` clause) |
| Q2 | Visit mode % distribution by continent (window function `PARTITION BY`) |
| Q3 | Monthly seasonality — visit volume and average rating by month (`CASE WHEN`) |
| Q4 | User segmentation by visit frequency: Power, Regular, Occasional, One-time (subquery + `CASE`) |
| Q5 | Year-over-year visit growth with percentage change (`WITH CTE` + `LEFT JOIN` lag) |
| Q6 | Attraction type × visit mode cross-tabulation (`GROUP BY` + pivot) |

---

## Regression — Predicting Attraction Ratings

### Feature selection

14 features span temporal, geographic, attraction identity, and behavioural aggregates. Correlation analysis shows `UserAvgRating` (r = 0.854 with the target) and `AttractionAvgRating` (r = 0.302) are the two strongest signals — capturing rater bias and historical attraction quality respectively.

### Model comparison

Eleven regression algorithms were trained and evaluated on an 80/20 train-test split. Distance-based and linear models used `StandardScaler`; tree-based models used raw features.

| Model | RMSE ↓ | MAE ↓ | R² ↑ |
|---|---|---|---|
| **LightGBM** | **0.4870** | **0.2596** | **0.7482** |
| Gradient Boosting | 0.4881 | 0.2604 | 0.7470 |
| XGBoost | 0.4904 | 0.2608 | 0.7447 |
| Linear Regression | 0.4959 | 0.2804 | 0.7389 |
| Ridge | 0.4959 | 0.2804 | 0.7389 |
| ElasticNet | 0.4965 | 0.2812 | 0.7382 |
| Lasso | 0.4969 | 0.2805 | 0.7379 |
| Random Forest | 0.5092 | 0.2636 | 0.7247 |
| Decision Tree | 0.5103 | 0.2628 | 0.7235 |
| KNN | 0.5429 | 0.3322 | 0.6870 |
| Extra Trees | 0.5663 | 0.2809 | 0.6595 |

**LightGBM was selected as the final regression model** — lowest RMSE and highest R² among all candidates. Learning curves confirmed no significant overfitting; residuals are approximately normally distributed around zero, validated by Q-Q plot inspection.

---

## Classification — Predicting Visit Mode

### Model comparison

Nine classification algorithms were trained on the same 14-feature set (with `Rating` added as an input), using a stratified 80/20 split. Tree-based models used `class_weight="balanced"` to correct for the severe mode imbalance (Business is only 1.2% of transactions).

| Model | Accuracy ↑ | Precision ↑ | Recall ↑ | F1 (Weighted) ↑ |
|---|---|---|---|---|
| **Extra Trees** | **0.4575** | 0.4543 | **0.4575** | **0.4556** |
| Random Forest | 0.4401 | **0.4741** | 0.4401 | 0.4527 |
| Gradient Boosting | 0.4937 | 0.5006 | 0.4937 | 0.4449 |
| XGBoost | 0.4943 | 0.5013 | 0.4943 | 0.4433 |
| KNN | 0.4519 | 0.4253 | 0.4519 | 0.4221 |
| LightGBM | 0.3899 | 0.4593 | 0.3899 | 0.4141 |
| Naive Bayes | 0.4434 | 0.4001 | 0.4434 | 0.3994 |
| Decision Tree | 0.3254 | 0.4169 | 0.3254 | 0.3546 |
| Logistic Regression | 0.3025 | 0.3994 | 0.3025 | 0.3306 |

**Random Forest was selected for deployment.** Extra Trees posts the best benchmark F1 (0.4556), but Random Forest is a close second (0.4527) while avoiding a much larger serialized artifact — the practical trade-off for a deployed app. The app's Model Performance page shows both.

The classification task is intrinsically harder than regression: the same demographic profile can correspond to any visit mode depending on trip purpose and context outside the dataset, and 40.8% of transactions are a single class. Per-class results for the deployed model make this concrete:

| Mode | Precision | Recall | F1 | Support |
|---|---|---|---|---|
| Business | 0.10 | 0.44 | 0.16 | 125 |
| Couples | 0.55 | 0.51 | 0.53 | 4,324 |
| Family | 0.54 | 0.46 | 0.50 | 3,043 |
| Friends | 0.36 | 0.32 | 0.34 | 2,189 |
| Solo | 0.20 | 0.34 | 0.25 | 905 |

### 5-Fold Cross-Validation (Random Forest)

| Fold | F1 (Weighted) |
|---|---|
| 1 | 0.4468 |
| 2 | 0.4465 |
| 3 | 0.4436 |
| 4 | 0.4511 |
| 5 | 0.4512 |
| **Mean** | **0.4479** |
| **Std** | **0.0030** |

Low variance across folds confirms stable generalisation with no significant data-ordering effects.

---

## Recommendation System

Built as **item-based collaborative filtering**: the user–attraction rating matrix (33,530 users × 30 attractions) is transposed so each attraction is represented by its rating pattern across users, and cosine similarity is computed between attractions. Given a user ID, the top-N unvisited attractions most similar to their visited history are returned, weighted by the user's own ratings. A secondary TF-IDF content-based recommender (over attraction name, type, and city) covers cold-start users, and a tunable hybrid (α × collaborative + (1 − α) × content) combines both signals — the α slider is exposed directly in the app.

### Offline Evaluation (Leave-One-Out, K=5)

One visited attraction per eligible user was held out and the recommender was asked to recover it within its Top-5:

| Metric | Value |
|---|---|
| Precision@5 | 0.1462 |
| Recall@5 | **0.7310** |
| Coverage | 76.7% (23 / 30 attractions) |

Evaluated on 1,000 randomly sampled users with 2+ visits in their history. A Recall@5 of 0.731 means the recommender surfaces the held-out attraction in the top five for roughly three out of four test cases — strong signal for a curated 30-item catalogue, where each user has relatively few visited items to learn from.

---

## Model Explainability

- **Regression:** LightGBM feature importances confirm the behavioural aggregates dominate — `UserAvgRating` and `AttractionAvgRating` carry most of the predictive weight, consistent with the correlation analysis.
- **Classification:** permutation importance and SHAP (beeswarm, bar, and waterfall plots) show `Rating`, `UserAvgRating`, and attraction identity features drive mode predictions.
- SHAP analysis includes a permutation-importance fallback for models where TreeExplainer is unavailable.

---

## Streamlit Application

Six pages, all served from a single `app.py`:

| Page | What it does |
|---|---|
| **Home** | Dataset KPIs, module overview, and visit-mode reference cards |
| **EDA Explorer** | Interactive exploration with continent / type / year filters — ratings, visit modes, geography, and temporal tabs, all updating live |
| **Rating Predictor** | Traveller + attraction inputs → predicted rating with gauge, star display, and the prediction placed on the dataset's user-average scatter |
| **Mode Predictor** | Trip context → predicted visit mode with confidence gauge, full probability breakdown, and mode description |
| **Recommendations** | Hybrid user-based recommendations (tunable α) and content-based similar-attraction lookup, with CSV export and visit-history drill-down |
| **Model Performance** | Full regression and classification leaderboards, metric charts, and radar comparison of the top classifiers |

The app resolves all artifacts relative to its own location (not the launch directory), degrades gracefully with clear empty states when the notebook hasn't been run, and ships with a custom dark/light theme built on CSS variables.

---

## Installation

```bash
git clone https://github.com/Ishank2301/Tourism-Experience-Analytics-System.git
cd Tourism-Experience-Analytics-System

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Data and model artifacts

The trained artifacts are shipped in `models/`, so the app runs out of the box:

```bash
streamlit run app.py
```

To rebuild everything from scratch, extract the Tourism Dataset zip into a `Tourism Dataset/` folder at the project root and run the notebook end-to-end:

```bash
jupyter notebook tourism_experience_analytics.ipynb
```

This regenerates every file in `models/` plus all EDA charts.

> **Note:** the pickled models were produced with scikit-learn 1.9. Loading them under a different scikit-learn version emits an `InconsistentVersionWarning` — the app still works, but for production use, match the training version.

---

## Configuration

All feature ordering, label encodings, and benchmark results are centralised in `models/feature_meta.pkl`, and the app mirrors the notebook's encodings exactly:

| Setting | Value |
|---|---|
| Regression features | 14 — temporal, geographic, attraction identity, behavioural aggregates |
| Classification features | Same 14, with `Rating` added as an input |
| Season encoding | Alphabetical (LabelEncoder): Autumn=0, Spring=1, Summer=2, Winter=3 |
| Quarter encoding | Q1=0, Q2=1, Q3=2, Q4=3 |
| Visit-mode encoding | Business=0, Couples=1, Family=2, Friends=3, Solo=4 |
| Train/test split | 80/20, stratified for classification |
| Seed | 42 |

---

## Tech Stack

- **Data / ML:** pandas, numpy, scikit-learn (Random Forest, Extra Trees, Gradient Boosting, and 6 more), LightGBM, XGBoost, scipy
- **SQL Exploration:** sqlite3 (in-memory database, 6 business queries with CTEs and window functions)
- **Recommendation:** cosine similarity (item-based collaborative filtering), TF-IDF (content-based), hybrid weighted blend
- **Explainability:** SHAP (beeswarm, bar, waterfall), permutation importance fallback
- **Visualization:** matplotlib, seaborn (notebook) · Plotly (app)
- **App:** Streamlit (custom dark/light theme, CSS-variable design system)
- **Model persistence:** joblib

---

# Author

**Ishank Mishra — AI/ML Developer**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/Ishank2301)
[![GitHub](https://img.shields.io/badge/GitHub-121011?style=flat-square&logo=github&logoColor=white)](https://github.com/Ishank2301)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=flat-square&logo=kaggle&logoColor=white)](https://www.kaggle.com/ishank2905)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat-square&logo=gmail&logoColor=white)](mailto:ishankmishra579@gmail.com)

---

*If this project was useful, a ⭐ on the repository is appreciated.*

</div>

## Container and delivery

Build the public catalog with `python hosted/index_catalog.py` and `python package_api.py ../release`. The approved snapshot has 30 places and 172 edges. The browser profile runs with `docker compose run --rm browser`. No source visitor files enter the build.

Run `docker compose up --build --wait api` then `python check_release.py http://127.0.0.1:8000`. Set `APP_PORT` to change the loopback port. The API runs as UID 10001 with a read-only filesystem. `docker compose down` keeps named volumes.

The Verified delivery workflow runs checks on pull requests and the default branch. Only the allowlisted release is archived. To enable the gated deployment job, configure repository variables `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID` and the production environment secret `VERCEL_TOKEN`. Leave them unset for CLI releases. Never put provider credentials in the image or build artifact.

Use the workflow's downloaded release directory for CLI deployment. Run `vercel deploy` there, verify the preview and deploy the same files with `vercel deploy --prod` to use production settings. For rollback, select the previous verified production deployment in Vercel and restore the entire release. Do not mix assets across versions.
