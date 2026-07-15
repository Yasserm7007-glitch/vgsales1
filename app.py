import streamlit as st
import pandas as pd

st.title("vgsales")

data = pd.read_csv("vgsales.csv")

st.dataframe(data.head())
st.dataframe(data)
st.write(data.shape)   # عدد الصفوف والأعمدة
st.write(data.columns) # أسماء الأعمدة
column = st.selectbox(
    "اختر عمود",
    data.columns
)

st.write(data[column])
st.bar_chart(data["Global_Sales"])
platform = st.selectbox(
    "اختر المنصة",
    data["Platform"].unique()
)

filtered = data[data["Platform"] == platform]

st.dataframe(filtered)