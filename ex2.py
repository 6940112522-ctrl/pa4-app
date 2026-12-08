import pandas as pd
import streamlit as st

st.title("Word Counter")
st.caption("โดย [ชื่อของน้อง]")

text = st.text_area("วางข้อความ")
if st.button("นับคำ", type="primary") and text:
    words = text.lower().split()
    df = pd.Series(words).value_counts().reset_index()
    df.columns = ["word", "count"]
    st.dataframe(df, use_container_width=True)
    st.download_button("ดาวน์โหลด CSV",
        df.to_csv(index=False).encode("utf-8-sig"),
        "words.csv", "text/csv")