"""Головна сторінка."""

import pandas as pd
import streamlit as st

from statopys.environment import versions

st.title("Статопис")
st.caption("Statopys: Universal Data Analyser")
st.write("Професійний статистичний аналіз для дослідників без фахової підготовки зі статистики.")
st.info("Застосунок у розробці. Завантаження та аналіз даних з'являться в наступних версіях.")

st.subheader("Дані лишаються у вас")
st.write("Усі обчислення відбуваються на вашому комп'ютері. Файли нікуди не надсилаються.")

with st.expander("Версії середовища"):
    st.table(pd.Series(versions(), name="Версія"))
