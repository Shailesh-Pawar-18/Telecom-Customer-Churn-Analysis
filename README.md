# 📉 Telecom Customer Churn: End-to-End Data Science Pipeline

One dataset, seven stages: **EDA → SQL → Feature Engineering → Machine Learning → Deep Learning → Deployment & Report → Dashboard**.

I am taking a single messy telecom dataset through the full data lifecycle, so each skill builds on the last. Every part has its own folder, notebook or SQL files, slides and results.

> 🚀 **Live app:** _add your Streamlit Cloud link here_ · Try the final model in your browser (Part 6).

## 🛣️ Project Roadmap

| Part | Stage | Tools | Status |
|------|-------|-------|--------|
| 1 | [Exploratory Data Analysis](Part_1_EDA/) | Python, Pandas, Seaborn | ✅ Complete |
| 2 | [SQL Analysis](Part_2_SQL/) | MySQL, JOIN, GROUP BY, CASE | ✅ Complete |
| 3 | [Feature Engineering](Part_3_Feature_Engineering/) | Python, Pandas | ✅ Complete |
| 4 | [Machine Learning](Part_4_Machine_Learning/) | scikit-learn, XGBoost | ✅ Complete |
| 5 | [Deep Learning](Part_5_Deep_Learning/) | TensorFlow / Keras | ✅ Complete |
| 6 | [Deployment and Final Report](Part_6_Deployment/) | Streamlit | ✅ Complete |
| 7 | Interactive Dashboard | Power BI | 🔜 Next |

## 🎯 The Business Problem
A telecom company loses about **1 in 4 customers**. Each lost customer takes a monthly bill with them, and the retention team does not know where the churn comes from or who to save first. This project answers three questions:
1. **Where** does churn come from?
2. **How much money** does it cost?
3. **Who** should the company try to keep first?

## 📊 Headline Results

| Metric | Value |
|---|---|
| Customers analysed | 5,463 (after cleaning 5,500 raw records) |
| Overall churn rate | **22.7%** (1,238 customers)* |
| Monthly revenue lost to churn | **$86,284** (about $1.04M a year) |
| Month-to-Month vs Two-Year churn | 27.6% vs 14.7% |
| Fiber Optic vs DSL churn | 29.5% vs 18.0% |
| **High-risk segment** (Month-to-Month + Fiber Optic + Electronic Check) | **335 customers, 39.1% churn** vs 21.6% for everyone else |
| Monthly revenue in the high-risk segment | $27,974 ($17,138 still active and savable) |
| **Final model** | Logistic Regression (balanced, tuned), ROC-AUC **0.69** |
| Churners caught by the final model | **188 of 248** test churners (recall 76%), with 419 false alarms |
| **Deployed as** | Streamlit app with single-customer and batch (CSV) scoring |

\* The Part 1 slides show 22.6% because 22.66% was truncated. Rounded to one decimal, it is 22.7%.

---

## 📌 Part 1: Exploratory Data Analysis
**Goal:** clean a messy dataset end to end, find the drivers of churn, and turn findings into revenue-at-risk figures.

- **Data:** 5,500 raw records and 12 columns, reduced to 5,463 after cleaning. Target: `Churn` (Yes/No).
- **Cleaning (10+ issues):** 37 duplicate rows removed; tenure outliers (-3, 150, 999) capped to 0-72; currency text ("$18.00") converted to numbers; blank strings in `TotalCharges` fixed; casing and null-like strings standardised; missing values imputed with mode or median.
- **Findings:** Month-to-Month contracts churn about twice as much as Two-Year contracts. Fiber Optic users churn most (about 29%). Electronic Check payers churn more than auto-pay customers. The combined high-risk segment churns at 39.1%.
- **Business impact:** $86,284 a month already lost; $27,974 a month sits in a segment that is only about 6% of customers.

📁 Notebook, data and slides are in [`Part_1_EDA/`](Part_1_EDA/).

## 📌 Part 2: SQL Analysis
**Goal:** answer the business questions with SQL only, and turn the answers into an action plan.

- **Database:** 4 linked tables (`customers`, `services`, `contracts`, `billing`) built from the cleaned CSV through a staging table, with an ER diagram from MySQL Workbench.
- **Data quality checks first:** found that `TechSupport` contradicts `InternetService` for 1,824 customers.
- **10 business questions** using `JOIN`, `GROUP BY`, `CASE` and a subquery.
- **Findings:** 33% of customers leave in their first year. Tech Support has no effect on churn. Month-to-Month + Fiber loses $42,601 a month (about half of all lost revenue). SQL finds the same 39.1% high-risk segment as Python, and produces a retention call list.

📁 SQL files, ER diagram, slides and results are in [`Part_2_SQL/`](Part_2_SQL/).

## 📌 Part 3: Feature Engineering
**Goal:** turn the EDA and SQL findings into features for the models, and prepare the data for machine learning.

- **New feature used in the model:** `HighRiskSegment` (Month-to-Month + Fiber Optic + Electronic Check), the 39.1% churn group.
- **Features tested and not used:** `TenureGroup` (made from tenure, so it repeats the same information) and `AvgMonthlySpend` (correlation 0.97 with `MonthlyCharges`, so it adds almost nothing).
- **Dropped columns:** `CustomerID` (just a label) and `TechSupport` (contradicts `InternetService` and has no effect on churn in SQL).
- **Encoding:** two-value columns to 0/1, and one-hot encoding for contract, internet service and payment method.
- **Output:** `telco_features.csv` with 5,463 rows and 15 columns (14 inputs and the target).

📁 Notebook is in [`Part_3_Feature_Engineering/`](Part_3_Feature_Engineering/).

## 📌 Part 4: Machine Learning
**Goal:** predict which customers will churn, compare models fairly, and choose a final model.

- **Setup:** 80/20 stratified train-test split, scaling that learns from the train data only (inside a Pipeline when tuning), and evaluation with Precision, Recall, F1 and ROC-AUC, because accuracy alone can fool us when only 22.7% of customers churn.
- **Class imbalance:** the plain Logistic Regression caught only 16 of 248 churners (recall 6.5%) with 77% accuracy, which is no better than guessing "nobody churns". Class weights raised recall to about 66%.
- **Six models compared:** Logistic Regression (plain and balanced), Random Forest, Gradient Boosting, XGBoost and SVM. All balanced models reach about the same level (ROC-AUC 0.67 to 0.69), so the limit is the signal in the data and not the algorithm.
- **Tuning:** GridSearchCV on Logistic Regression and Gradient Boosting. The simple model stayed best.
- **Threshold tuning:** a threshold of 0.45, chosen on the train data, catches **188 of 248** churners (recall 76%) with 419 false alarms. This trade-off only makes sense if a retention call is cheap compared with the revenue lost from a customer who leaves.
- **What drives churn (model coefficients):** Two-Year and One-Year contracts and longer tenure push customers toward staying. Fiber Optic, Electronic Check and higher monthly charges push toward churn. Gender and SeniorCitizen do not matter.

📁 Notebook is in [`Part_4_Machine_Learning/`](Part_4_Machine_Learning/). The saved model is in [`MODEL/`](MODEL/).

## 📌 Part 5: Deep Learning
**Goal:** check whether a neural network can beat the simple model.

- **Network:** small Keras network (2 hidden layers, dropout, 1,025 weights) with class weights and early stopping on a validation set.
- **Result:** test ROC-AUC **0.683**, against **0.690** for the tuned Logistic Regression. The two ROC curves are almost the same.
- **Conclusion:** deep learning adds nothing on this small dataset, so the **final model stays Logistic Regression**. It is simpler and easy to explain through its coefficients.

📁 Notebook is in [`Part_5_Deep_Learning/`](Part_5_Deep_Learning/).

## 📌 Part 6: Deployment (Streamlit)
**Goal:** put the final model in a live app, so anyone can score a customer without opening a notebook.

- **Model choice:** Logistic Regression (balanced, tuned), the same model and 0.45 decision threshold from Part 4. It is explainable, the app is faster, and it is easier to maintain than the neural network.
- **Fair comparison (same data, same 80/20 split, 1,093 held-out customers, default 0.5 threshold):**

  | Model | Type | ROC-AUC | Recall | F1 |
  |---|---|---|---|---|
  | **Logistic Regression (balanced)** | ML | **0.690** | 65.7% | 0.443 |
  | Neural Network (Keras) | Deep Learning | 0.683 | 68.1% | 0.440 |
  | Random Forest (balanced) | ML | 0.682 | 67.7% | 0.457 |
  | SVM (balanced) | ML | 0.676 | 67.3% | 0.448 |

  Every model lands within 0.02 ROC-AUC of the others, so the limit is the signal in the data, not the algorithm.
- **Why not the neural network:** on 5,463 rows it adds nothing. At the tuned threshold it catches 192 churners against 188, but with 425 false alarms against 419.
- **The app has three tabs:**
  - **Single customer:** enter one customer's details (gender, senior citizen, tenure, contract, payment method, charges) and get a churn prediction.
  - **Batch scoring (CSV):** upload a file of customers and score them all at once.
  - **About the model:** which model is running, and its threshold.
- **Live app:** _add your Streamlit Cloud link here_

📁 App code, requirements and the Part 6 slides are in [`Part_6_Deployment/`](Part_6_Deployment/).

## 📂 Repository Structure
```
Telecom-Customer-Churn-Analysis/
│
├── README.md
├── LICENSE
├── requirements.txt
│
├── Data/
│   ├── telco_churn_dirty.csv
│   ├── telco_churn_cleaned.csv
│   └── telco_features.csv
│
├── Part_1_EDA/
│   ├── EDA_Project.ipynb
│   └── (report and slides)
│
├── Part_2_SQL/
│   ├── README.md
│   ├── 01_create_tables.sql
│   ├── 02_data_quality_checks.sql
│   ├── 03_business_questions.sql
│   ├── ER_Model.mwb
│   ├── schema_diagram.png
│   └── Telecom_Churn_SQL_Project.pptx
│
├── Part_3_Feature_Engineering/
│   ├── Part_3_Feature_engineering.ipynb
│   └── Telecom_Churn_Part3_Feature_Engineering.pptx
│
├── Part_4_Machine_Learning/
│   ├── Part_4_Machine_Learning.ipynb
│   └── Telecom_Churn_Part4_Machine_Learning.pptx
│
├── Part_5_Deep_Learning/
│   ├── Part_5_Deep_Learning.ipynb
│   └── Telecom_Churn_Part5_Deep_Learning.pptx
│
├── Part_6_Deployment/
│   ├── README.md
│   ├── app.py
│   ├── requirements.txt
│   └── Telecom_Churn_Part6_Deployment_Video.pptx
│
└── MODEL/
    ├── churn_pipeline.pkl
    ├── threshold.pkl
    ├── feature_columns.pkl
    ├── churn_nn.keras
    ├── nn_scaler.pkl
    ├── nn_threshold.pkl
    └── nn_feature_columns.pkl
```
Part 7 will be added as a new folder.

## ▶️ How to Run

```bash
git clone https://github.com/Shailesh-Pawar-18/Telecom-Customer-Churn-Analysis.git
cd Telecom-Customer-Churn-Analysis
pip install -r requirements.txt
```

**Parts 1, 3, 4 and 5 (Python):** open each notebook from its own folder and run it from top to bottom. The notebooks read files with relative paths such as `../Data/`, so they must stay inside their part folders. Run them in order: Part 3 creates `telco_features.csv`, Part 4 creates the model in `MODEL/`, and Part 5 loads that model to compare with it.

**Part 2 (MySQL 8.0+):** open MySQL Workbench, load `Data/telco_churn_cleaned.csv` into the staging table, then run the three files in `Part_2_SQL/` in order. Full steps are in [`Part_2_SQL/README.md`](Part_2_SQL/README.md).

**Part 6 (Streamlit app):** run it from the repo root, so the app can find the saved model in `MODEL/`.

```bash
streamlit run Part_6_Deployment/app.py
```

## 🛠️ Tech Stack
Python · Pandas · NumPy · Matplotlib · Seaborn · scikit-learn · XGBoost · TensorFlow / Keras · Streamlit · Jupyter Notebook · MySQL · MySQL Workbench

## ⚠️ Notes and Limitations
- Revenue lost means the monthly bill of customers who churned. It is an estimate, not accounting revenue.
- All findings are patterns in the data, not proven causes.
- The signal in this data is moderate (ROC-AUC about 0.69). The model finds churners better than random, but not perfectly.
- In Part 1, missing values were filled and outliers were capped on the full data before the train-test split, which can leak a small amount of information into the test set.
- The models were compared on one test set, and the differences between them are very small.
- The chosen threshold rests on an assumed cost of a retention call, not on real cost data.
- The live app is a demo built on this one dataset. It is not connected to real customer data.

---

## 👤 Author
**Shailesh Pawar**
🔗 [LinkedIn](https://linkedin.com/in/shaileshpawar-cse) · 💻 [GitHub](https://github.com/Shailesh-Pawar-18)
