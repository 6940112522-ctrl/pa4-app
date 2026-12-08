from typing import Literal

import pandas as pd
import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel

STUDENT_NAME = "นางสาวธัญสินี หน่องพงษ์ 6940112522"
MODEL = "gemini-3.5-flash-lite"
CEFR = ["A1", "A2", "B1", "B2", "C1", "C2"]

class Vocab(BaseModel):
    word: str
    part_of_speech: str
    meaning_th: str
    cefr_level: Literal["A1", "A2", "B1", "B2", "C1", "C2"]
    example: str

class Cloze(BaseModel):
    sentence_with_blank: str
    answer: str
    explanation_th: str

class Result(BaseModel):
    summary_th: str
    vocabulary: list[Vocab]
    cloze_test: list[Cloze]


def analyze(passage, n_words, n_questions):
    prompt = f"""You are an English teacher for Thai high-school students.
1. Summarize the passage in Thai, 3-5 sentences.
2. Pick exactly {n_words} words from the passage. Give part of speech,
   Thai meaning AS USED in the passage, CEFR level, and a NEW example sentence.
3. Write exactly {n_questions} cloze questions using ____, with the answer
   and a short Thai explanation.
Rules: use only words from the passage. Use natural Thai.


PASSAGE:
\"\"\"{passage}\"\"\""""
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json",
            response_schema=Result,
        ),
    )
    return resp.parsed

def download(df, name):
    st.download_button(f"ดาวน์โหลด {name}", df.to_csv(index=False).encode("utf-8-sig"),
                       name, "text/csv")

st.title("Reading Coach")
st.caption(f"จัดทำโดย **{STUDENT_NAME}**")
st.write("วางบทความภาษาอังกฤษ แล้วรับสรุปภาษาไทย ตารางคำศัพท์ และข้อสอบเติมคำ")

passage = st.text_area("บทความภาษาอังกฤษ", height=200)
c1, c2 = st.columns(2)
n_words = c1.slider("จำนวนคำศัพท์", 5, 15, 8)
n_questions = c2.slider("จำนวนข้อสอบ", 3, 10, 5)

if st.button("วิเคราะห์", type="primary"):
    if passage.strip():
        with st.spinner("Gemini กำลังอ่านบทความ..."):
            st.session_state["result"] = analyze(passage, n_words, n_questions)
    else:
        st.warning("วางบทความก่อน")

if result := st.session_state.get("result"):
    st.subheader("สรุปใจความ")
    st.info(result.summary_th)

    st.subheader("คำศัพท์ (เรียงจากง่ายไปยาก)")
    vocab = pd.DataFrame([v.model_dump() for v in result.vocabulary])
    vocab["cefr_level"] = pd.Categorical(vocab["cefr_level"], CEFR, ordered=True)
    vocab = vocab.sort_values("cefr_level")
    st.dataframe(vocab, use_container_width=True, hide_index=True)
    download(vocab, "vocabulary.csv")

    st.subheader("ข้อสอบเติมคำ")
    cloze = pd.DataFrame([q.model_dump() for q in result.cloze_test])
    st.dataframe(cloze, use_container_width=True, hide_index=True)
    download(cloze, "cloze_test.csv")