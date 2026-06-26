import streamlit as st
import pandas as pd

st.set_page_config(page_title="Shift Based Monitoring", layout="wide")

st.title(" Operator Monitoring - Shift Based System")

CSV_PATH = "operator_log.csv"

# load data
df = pd.read_csv(CSV_PATH)

# shift function
def get_shift(hour):
    if 8 <= hour < 16:
        return "SHIFT 1 (08-16)"
    elif 16 <= hour < 24:
        return "SHIFT 2 (16-00)"
    else:
        return "SHIFT 3 (00-08)"

df["hour"] = pd.to_datetime(df["time"]).dt.hour
df["shift"] = df["hour"].apply(get_shift)

# shift select
shifts = ["SHIFT 1 (08-16)", "SHIFT 2 (16-00)", "SHIFT 3 (00-08)"]

shift = st.selectbox("Vardiya Seç", shifts)

filtered = df[df["shift"] == shift]

# metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("FOCUS", len(filtered[filtered["attention_status"] == "FOCUS"]))

with col2:
    st.metric("DISTRACTED", len(filtered[filtered["attention_status"] == "DISTRACTED"]))

with col3:
    st.metric("SMOKE EVENTS", len(filtered[filtered["smoke_status"] == "SIGARA VAR"]))

st.divider()

# shift risk
st.subheader(f"Risk Score - {shift}")
st.line_chart(filtered["risk_score"])

# summary
st.subheader("Shift Log Table")
st.dataframe(filtered.tail(20))