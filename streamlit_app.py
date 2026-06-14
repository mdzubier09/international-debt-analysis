import streamlit as st
import pandas as pd
import plotly.express as px

df = pd.read_csv("data/raw/cleaned_debt_data.csv")

st.title("International Debt Analysis")

country = st.selectbox("Select Country", df["Country Name"].unique())

filtered = df[df["Country Name"] == country]

fig = px.line(filtered, x="Year", y="Debt_Value")

st.plotly_chart(fig)