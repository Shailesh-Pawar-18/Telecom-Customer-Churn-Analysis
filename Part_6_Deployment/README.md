# Part 6: Deployment (Streamlit)

Live app: _add your Streamlit Cloud link here_

Run locally from the repo root:
```bash
pip install -r Part_6_Deployment/requirements.txt
streamlit run Part_6_Deployment/app.py
```
The app loads `Model/churn_pipeline.pkl`, `Model/threshold.pkl` and `Model/feature_columns.pkl`.
Use the same scikit-learn version that trained the model (`pip show scikit-learn`).
