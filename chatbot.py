import os
import requests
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
        timeout=60,
    )
    if response.status_code == 429:
        return None, "Daily limit reached. Try again tomorrow."
    if response.status_code != 200:
        return None, f"Error {response.status_code}: {response.text}"
    data = response.json()
    return data["choices"][0]["message"]["content"], None


def main():
    history = []
    print("Chatbot ready. Type 'quit' to exit.")
    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() == "quit":
            break

        history.append({"role": "user", "content": user_input})
        try:
            reply, error = ask_gateway(history)
        except requests.RequestException as e:
            reply, error = None, f"Connection problem: {e}"

        if error:
            print("Bot error:", error)
            history.pop()
            continue

        history.append({"role": "assistant", "content": reply})
        history = history[-MAX_MESSAGES:]
        print("Bot:", reply)

main()