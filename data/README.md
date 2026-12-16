# Data

The datasets are not included in this repository. They are built from third-party sources
(Boligsiden, Vurderingsportalen, Datafordeler and DAWA) whose terms do not allow
redistribution, and the files exceed GitHub's size limits.

To rebuild them, run the scripts in [`../data_collection`](../data_collection) and then
[`../notebooks/01_dataset_preprocessing.ipynb`](../notebooks/01_dataset_preprocessing.ipynb).

| File | Rows | Columns | Description |
|---|---|---|---|
| `Dataset (raw).csv` | 295,265 | 53 | Merged data before cleaning |
| `Dataset (cleaned).csv` | 216,281 | 54 | Villa sales 2016–2021 after cleaning and feature engineering |
