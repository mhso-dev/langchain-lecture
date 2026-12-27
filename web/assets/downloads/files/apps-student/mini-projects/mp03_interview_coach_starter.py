import streamlit as st
from langchain_lecture import load_course_env
from openai import OpenAI

load_course_env()

# 1단계 · 궁금한 단어를 적을 칸을 만드세요
st.title("한 줄 용어 사전")
word = ""  # TODO 1. 단어를 입력받으세요.

# 2단계 · 버튼을 눌렀을 때만 요청을 준비하세요
clicked = False  # TODO 2. 설명 보기 버튼을 연결하세요.
if clicked and not word.strip():
    st.info("먼저 단어를 입력하세요.")

# 3단계 · 단어의 뜻을 화면에 보여 주세요
if clicked and word.strip():
    # TODO 3. 아래 두 빈칸을 채우고 st.stop() 줄을 지우세요.
    st.stop()
    response = OpenAI().responses.create(
        model="gpt-6-luna",
        instructions="파이썬 용어를 초보자에게 한국어 한 문장으로 설명해 줘.",
        input=...,  # 입력한 단어를 보내세요.
    )
    st.write("")  # 답변 텍스트를 표시하세요.
