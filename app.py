import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# The gateway URL is public (not a secret), so a default value is fine. 
API_URL = os.getenv("API_URL", "https://free-llm-api-hra9.onrender.com/v1/chat")
REGISTER_URL = "https://free-llm-api-hra9.onrender.com/"
MAX_MESSAGES = 10


def ask_gateway(messages, api_key):
    response = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "provider": "gemini",
            "messages": messages,
            "max_tokens": 2000,
        },
        timeout=90,
    )
    if response.status_code in (401, 403):
        return None, "Your API key is missing or invalid. Please check it in the sidebar."
    if response.status_code == 429:
        return None, "Daily limit reached. Try again tomorrow."
    if response.status_code != 200:
        return None, f"Error {response.status_code}: {response.text}"
    data = response.json()
    return data["choices"][0]["message"]["content"], None


def clean(messages):
    # remove the extra "elapsed" field before sending to the API 
    return [{"role": m["role"], "content": m["content"]} for m in messages]


st.set_page_config(page_title="My AI Chatbot", page_icon="👽") 
st.title("👽 My AI Chatbot")

if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("🔑 Your API key")
    if st.session_state.api_key:
        st.success("✅ Key accepted")
        if st.button("Change key"):
            st.session_state.api_key = ""
            st.rerun()
    else:
        with st.form("key_form"):
            key_input = st.text_input("Paste your key here", type="password")
            accepted = st.form_submit_button("Accept")
        if accepted:
            if key_input.strip():
                st.session_state.api_key = key_input.strip()
                st.rerun()
            else:
                st.error("Please paste your key first.")
    st.markdown(
        f"No key? [Get a free key here]({REGISTER_URL}). "
        "Enter your email, copy the key, and paste it above."
    )
    st.caption("This app does not save your key.")
    st.caption("The first reply can take up to 50 seconds while the server wakes up.")

api_key = st.session_state.api_key

if not api_key:
    st.info("Enter your API key in the sidebar to start chatting. 🫵🏿")

# show old messages 
for msg in st.session_state.history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "elapsed" in msg:
            st.caption(f"⏲️ {msg['elapsed']:.1f} s")

user_input = st.chat_input("Type your message...", disabled=not api_key)

if user_input:
    st.session_state.history.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Thinking... (the first reply can take up to 50 seconds)"):
            start = time.perf_counter()
            try:
                reply, error = ask_gateway(clean
                    (st.session_state.history[-MAX_MESSAGES:]), api_key
                )
            except requests.RequestException as e:
                reply, error = None, f"Connection problem: {e}"
            elapsed = time.perf_counter() - start

        if error:
            st.error(error)
            st.session_state.history.pop()  # remove the failed message
        else:
            st.markdown(reply)
            st.caption(f"⏲️ {elapsed:.1f} s")
            st.session_state.history.append(
                {"role": "assistant", "content": reply, "elapsed": elapsed}
            )