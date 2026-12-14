import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("API_URL")
API_KEY = os.getenv("API_KEY")
MAX_MESSAGES = 10


def ask_gateway(messages):
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "provider": "gemini",
            "messages": messages,
            "max_tokens": 2000,
        },
        timeout=90,
    )
    if response.status_code == 429:
        return None, "Daily limit reached. Try again tomorrow."
    if response.status_code != 200:
        return None, f"Error {response.status_code}: {response.text}"
    data = response.json()
    return data["choices"][0]["message"]["content"], None

def clean(messages):
    return [{"role": m["role"], "content": m["content"]} for m in messages]

st.set_page_config(page_title="My AI Chatbot", page_icon="👽") 
st.title("👽 My AI Chatbot")

if "history" not in st.session_state:
    st.session_state.history = []

for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "elapsed" in msg:
            st.caption(f"⏲️ {msg['elapsed']:.1f} s")

user_input = st.chat_input("Type your message...")

if user_input:
    st.session_state.history.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking... (the first reply can take up to 50 seconds)"):
            start = time.perf_counter()
            try:
                reply, error = ask_gateway(st.session_state.history[-MAX_MESSAGES:])
            except requests.RequestException as e:
                reply, error = None, f"Connection problem: {e}"
            elapsed = time.perf_counter() - start

        if error:
            st.error(error)
            st.session_state.history.pop()
        else:
            st.markdown(reply)
            st.caption(f"⏲️ {elapsed:.1f} s")
            st.session_state.history.append(
                {"role": "assistant", "content": reply, "elapsed": elapsed}
            )