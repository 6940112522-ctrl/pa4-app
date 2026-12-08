import streamlit as st
from google import genai
from google.genai import types

MODEL = "gemini-3.5-flash-lite"
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.title("แปลไทย -> อังกฤษ 3 สไตล์")

sentence = st.text_input("พิมพ์ประโยคภาษาไทย")
temp = st.slider("temperature", 0.0, 2.0, 0.2, 0.1)

if st.button("แปล") and sentence:
    prompt = f"""Translate this Thai sentence into English in 3 styles:
1. Formal
2. Casual
3. For young children

Thai sentence: {sentence}"""

    with st.spinner("กำลังแปล..."):
        resp = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=temp),
        )

    st.write(resp.text)