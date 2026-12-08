# Data

Telecom churn datasets used in every part of the project.

| File | What it is | Created by |
|---|---|---|
| `telco_churn_dirty.csv` | Raw data: 5,500 rows and 12 columns, with duplicates, outliers, missing values and text in number columns | Source data |
| `telco_churn_cleaned.csv` | Cleaned data: 5,463 rows and 12 columns | Part 1 (EDA) |
| `telco_features.csv` | Model-ready data: 5,463 rows and 15 columns (14 inputs and the target `ChurnFlag`), all numbers | Part 3 (Feature Engineering) |

The notebooks read these files with relative paths such as `../Data/`, so keep this folder name and its place next to the part folders.
