import streamlit as st
from langchain_lecture import load_course_env
from openai import OpenAI

load_course_env()

# 1단계 · 궁금한 단어를 적을 칸을 만드세요
st.title("한 줄 용어 사전")
word = st.text_input("궁금한 단어")

# 2단계 · 버튼을 눌렀을 때만 요청을 준비하세요
clicked = st.button("설명 보기")
if clicked and not word.strip():
    st.info("먼저 단어를 입력하세요.")

# 3단계 · 단어의 뜻을 화면에 보여 주세요
if clicked and word.strip():
    response = OpenAI().responses.create(
        model="gpt-6-luna",
        instructions="파이썬 용어를 초보자에게 한국어 한 문장으로 설명해 줘.",
        input=word,
    )
    st.write(response.output_text)
