"""Telecom Customer Churn Predictor (Part 6: Deployment)
Final model: tuned, class-balanced Logistic Regression (Pipeline) + threshold 0.45
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Telecom Churn Predictor", page_icon="📉", layout="wide")

# ---------------------------------------------------------------- load model
HERE = Path(__file__).resolve().parent
CANDIDATE_DIRS = [HERE / "Model", HERE.parent / "Model", HERE / "MODEL", HERE.parent / "MODEL"]


@st.cache_resource
def load_artifacts():
    for d in CANDIDATE_DIRS:
        if (d / "churn_pipeline.pkl").exists():
            return (
                joblib.load(d / "churn_pipeline.pkl"),
                float(joblib.load(d / "threshold.pkl")),
                list(joblib.load(d / "feature_columns.pkl")),
            )
    raise FileNotFoundError("Model files not found. Expected a Model/ folder with churn_pipeline.pkl, "
                            "threshold.pkl and feature_columns.pkl")


try:
    pipe, THRESHOLD, FEATURES = load_artifacts()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

CONTRACTS = ["Month-to-Month", "One Year", "Two Year"]
INTERNET = ["DSL", "Fiber Optic", "No"]
PAYMENTS = ["Bank Transfer", "Credit Card", "Electronic Check", "Mailed Check"]
RAW_COLS = ["Gender", "SeniorCitizen", "TenureMonths", "ContractType", "InternetService",
            "PaperlessBilling", "PaymentMethod", "MonthlyCharges", "TotalCharges"]


# ------------------------------------------------- same steps as Part 3 notebook
def build_features(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    df["HighRiskSegment"] = (
        (df["ContractType"] == "Month-to-Month")
        & (df["InternetService"] == "Fiber Optic")
        & (df["PaymentMethod"] == "Electronic Check")
    ).astype(int)
    df["Gender"] = df["Gender"].map({"Female": 0, "Male": 1})
    df["PaperlessBilling"] = df["PaperlessBilling"].map({"No": 0, "Yes": 1})
    df = pd.get_dummies(df, columns=["ContractType", "InternetService", "PaymentMethod"], dtype=int)
    # same columns, same order as training (missing dummy = 0, reference categories dropped)
    return df.reindex(columns=FEATURES, fill_value=0)


def predict(raw: pd.DataFrame) -> pd.DataFrame:
    X = build_features(raw)
    prob = pipe.predict_proba(X)[:, 1]
    out = raw.copy()
    out["ChurnProbability"] = prob.round(3)
    out["Prediction"] = np.where(prob >= THRESHOLD, "Likely to churn", "Likely to stay")
    return out


def top_drivers(raw_row: pd.DataFrame, n=5) -> pd.DataFrame:
    """Contribution of each feature to the log-odds (coefficient x scaled value)."""
    prep, model = pipe.named_steps["prep"], pipe.named_steps["model"]
    Xt = prep.transform(build_features(raw_row))
    names = prep.get_feature_names_out()
    contrib = model.coef_[0] * Xt[0]
    d = pd.DataFrame({"Feature": names, "Effect": contrib})
    d = d[d["Effect"].abs() > 1e-9].copy()
    d["Direction"] = np.where(d["Effect"] > 0, "pushes toward churn", "pushes toward staying")
    return d.reindex(d["Effect"].abs().sort_values(ascending=False).index).head(n).reset_index(drop=True)


def risk_band(p):
    if p >= 0.60:
        return "High", "🔴"
    if p >= THRESHOLD:
        return "Medium", "🟠"
    return "Low", "🟢"


# ------------------------------------------------------------------------- UI
st.title("📉 Telecom Customer Churn Predictor")
st.caption("Part 6 of the end-to-end churn pipeline · Logistic Regression (balanced, tuned) · "
           f"decision threshold {THRESHOLD:.2f}")

tab1, tab2, tab3 = st.tabs(["🔮 Single customer", "📂 Batch scoring (CSV)", "ℹ️ About the model"])

# ---------------------------------------------------------------- single
with tab1:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.subheader("Customer")
        gender = st.selectbox("Gender", ["Female", "Male"])
        senior = st.selectbox("Senior citizen", ["No", "Yes"])
        tenure = st.slider("Tenure (months)", 0, 72, 12)
    with c2:
        st.subheader("Plan")
        contract = st.selectbox("Contract type", CONTRACTS)
        internet = st.selectbox("Internet service", INTERNET)
        paperless = st.selectbox("Paperless billing", ["Yes", "No"])
        payment = st.selectbox("Payment method", PAYMENTS, index=2)
    with c3:
        st.subheader("Charges")
        monthly = st.number_input("Monthly charges ($)", 0.0, 200.0, 70.0, step=1.0)
        auto_total = st.checkbox("Estimate total charges (tenure × monthly)", value=True)
        total = st.number_input("Total charges ($)", 0.0, 20000.0,
                                float(round(tenure * monthly, 2)), step=10.0, disabled=auto_total)
        if auto_total:
            total = round(tenure * monthly, 2)

    row = pd.DataFrame([{
        "Gender": gender, "SeniorCitizen": 1 if senior == "Yes" else 0, "TenureMonths": tenure,
        "ContractType": contract, "InternetService": internet, "PaperlessBilling": paperless,
        "PaymentMethod": payment, "MonthlyCharges": monthly, "TotalCharges": total,
    }])

    if st.button("Predict churn risk", type="primary"):
        res = predict(row).iloc[0]
        p = float(res["ChurnProbability"])
        band, icon = risk_band(p)

        m1, m2, m3 = st.columns(3)
        m1.metric("Churn probability", f"{p:.1%}")
        m2.metric("Risk level", f"{icon} {band}")
        m3.metric("Decision", res["Prediction"])
        st.progress(min(p, 1.0))

        if (contract == "Month-to-Month" and internet == "Fiber Optic" and payment == "Electronic Check"):
            st.warning("⚠️ This customer is in the **high-risk segment** (Month-to-Month + Fiber Optic + "
                       "Electronic Check), which churned at 39.1% in the data.")

        st.subheader("What drives this prediction")
        drv = top_drivers(row)
        st.dataframe(drv.style.format({"Effect": "{:+.2f}"}), hide_index=True)

        st.subheader("Suggested retention action")
        if p >= THRESHOLD:
            tips = []
            if contract == "Month-to-Month":
                tips.append("Offer a discount for moving to a One-Year or Two-Year contract.")
            if payment == "Electronic Check":
                tips.append("Encourage auto-pay (bank transfer or credit card).")
            if tenure <= 12:
                tips.append("New customer: schedule an early check-in call.")
            tips = tips or ["Prioritise this customer for a retention call."]
            for t in tips:
                st.write("• " + t)
        else:
            st.write("No action needed now. Keep monitoring.")

# ---------------------------------------------------------------- batch
with tab2:
    st.write("Upload a CSV with these columns: " + ", ".join(f"`{c}`" for c in RAW_COLS)
             + " (an optional `CustomerID` column is kept).")
    template = pd.DataFrame([{
        "CustomerID": "0001-ABCDE", "Gender": "Male", "SeniorCitizen": 0, "TenureMonths": 5,
        "ContractType": "Month-to-Month", "InternetService": "Fiber Optic", "PaperlessBilling": "Yes",
        "PaymentMethod": "Electronic Check", "MonthlyCharges": 85.5, "TotalCharges": 427.5}])
    st.download_button("Download template CSV", template.to_csv(index=False), "template.csv", "text/csv")

    up = st.file_uploader("Upload customers CSV", type="csv")
    if up is not None:
        data = pd.read_csv(up)
        missing = [c for c in RAW_COLS if c not in data.columns]
        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            for col, allowed in [("ContractType", CONTRACTS), ("InternetService", INTERNET),
                                 ("PaymentMethod", PAYMENTS), ("Gender", ["Female", "Male"]),
                                 ("PaperlessBilling", ["Yes", "No"])]:
                bad = sorted(set(data[col].dropna().astype(str)) - set(allowed))
                if bad:
                    st.error(f"`{col}` has unexpected values {bad}. Allowed: {allowed}")
                    st.stop()
            if data[RAW_COLS].isna().any().any():
                st.error("Some required cells are empty. Fill them and upload again.")
                st.stop()
            scored = predict(data).sort_values("ChurnProbability", ascending=False)
            n_flag = int((scored["Prediction"] == "Likely to churn").sum())
            a, b = st.columns(2)
            a.metric("Customers scored", len(scored))
            b.metric("Flagged as likely to churn", f"{n_flag} ({n_flag / len(scored):.0%})")
            st.dataframe(scored, hide_index=True)
            st.download_button("Download predictions", scored.to_csv(index=False),
                               "churn_predictions.csv", "text/csv")

# ---------------------------------------------------------------- about
with tab3:
    st.markdown(f"""
**Final model:** Logistic Regression (`class_weight="balanced"`, C = 0.1) inside a scikit-learn Pipeline
(StandardScaler on tenure, monthly and total charges). Chosen over Random Forest, Gradient Boosting,
XGBoost, SVM and a Keras neural network, because all reached about the same ROC-AUC and this one is the
simplest to explain.

| Metric (test set, 1,093 customers) | Value |
|---|---|
| ROC-AUC | 0.69 |
| Threshold | {THRESHOLD:.2f} |
| Churners caught | 188 of 248 (recall 76%) |
| False alarms | 419 |

**How to read it:** the probability is a model score, not a guarantee. The threshold of {THRESHOLD:.2f} favours
catching churners, so many flagged customers will not actually leave. That trade-off only makes sense if a
retention call is cheap compared with the revenue lost when a customer leaves.

**Limits:** moderate signal (ROC-AUC about 0.69), patterns not proven causes, and the threshold rests on an
assumed cost, not real cost data.
""")
