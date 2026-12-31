"""Точка входу застосунку: навігація між сторінками."""

import streamlit as st

st.set_page_config(page_title="Статопис", layout="wide")
st.navigation([st.Page("pages/home.py", title="Головна")]).run()
