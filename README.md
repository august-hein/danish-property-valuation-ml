# Property Valuation in the Age of Machine Learning

**Can machine learning value Danish homes more accurately than the official public property assessments?**

This repository contains the code for our master's thesis at Copenhagen Business School (MSc in Business Administration and Information Systems, 2025). We built a dataset of more than 200,000 Danish villa sales from four public and commercial APIs, trained and tuned six regression models, and compared the best model with the valuations of the Danish Property Assessment Agency (Vurderingsstyrelsen).

## Key results

| | MAE (DKK) | MAPE | MdAPE | R² |
|---|---|---|---|---|
| **Gradient Boosting** (held-out test set) | **400,695** | **32.0%** | **15.4%** | **0.87** |
| Vurderingsstyrelsen, public assessment (2022/2023)\* | 577,252 | 42.2% | 19.3% | 0.67 |

\* Scored on all sales in the cleaned dataset, not only the test split.

The tuned Gradient Boosting model cut the mean absolute error by about 30% compared with the public assessment. Location (city) was by far the most important feature, followed by weighted living area and building age.

| Predicted vs. actual price | Feature importance |
|---|---|
| ![Predicted vs actual](images/predicted_vs_actual_gb.png) | ![Feature importance](images/feature_importance_gb.png) |

![Model comparison](images/model_comparison.png)

## Approach

1. **Data collection** ([`data_collection/`](data_collection)): asynchronous scrapers built with `aiohttp` collect sales from Boligsiden, official assessments from Vurderingsportalen, plot areas from Datafordeler (Geodatastyrelsen) and municipalities from DAWA.
2. **Preprocessing and feature engineering** ([`01_dataset_preprocessing`](notebooks/01_dataset_preprocessing.ipynb)): merging on BFE number, handling missing and invalid values, outlier removal at city level, and geospatial features such as distance to coast, lakes, forests, railways, stations, roads and city centres.
3. **Modelling** ([`02_machine_learning`](notebooks/02_machine_learning.ipynb)): K-means location clusters, encoding, log-transformed target, a 60/20/20 train/validation/test split, and Linear Regression, Decision Tree, Random Forest, Gradient Boosting, KNN and XGBoost tuned with `RandomizedSearchCV`.
4. **Simulation of the official method** ([`03_simulation_gam`](notebooks/03_simulation_gam.ipynb)): a re-creation of the assessment agency's approach using the 15 nearest comparable sales and price adjustments with Generalized Additive Models (`pygam`), evaluated per municipality.
5. **Benchmark** ([`04_assessment_agency_comparison`](notebooks/04_assessment_agency_comparison.ipynb)): the official assessments scored against actual sale prices with the same metrics.

## Tech stack

Python, pandas, NumPy, scikit-learn, XGBoost, pyGAM, GeoPandas, geopy, Matplotlib, seaborn, aiohttp, asyncio.

## Running the code

```bash
pip install -r requirements.txt
export DATAFORDELER_USERNAME=...   # your own Datafordeler credentials,
export DATAFORDELER_PASSWORD=...   # see .env.example
```

The data is not included (see [`data/README.md`](data/README.md)). The notebooks were originally run in Google Colab, so file paths at the top of each notebook point to Google Drive and need to be changed for a local run.

## Authors

**August Hein** and **Magnus Bjerrum**, Copenhagen Business School, 2025.

Thesis: *Property Valuation in the Age of Machine Learning: Enhancing Public Assessments through Predictive Modelling.*
