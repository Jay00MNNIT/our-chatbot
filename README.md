#👽 AI Chatbot (Streamlit)

A simple chat web app that talks to my own LLM gateway, [free-llm-api](https://github.com/Jay00MNNIT/free-llm-api). Each user brings their own free API key, so usage limits work per user.

**Live demo:**https://github.com/Jay00MNNIT/our-chatbot.git

![Chatbot screenshot](docs/ai-chatbot.png)

> The first reply can take up to 50 seconds. The free servers go to sleep when nobody uses them and need time to wake up. Later replies are fast.

## How it works

```
Browser -> Streamlit chatbot  ->  free-llm-api (FastAPI on Render)  ->  Gemini / Groq
  (user)    this repo       keys, limits, provider fallback     (AI models)
  ```

  1. The user gets a free key on the [free-llm-api landing page](https://free-llm-api-hra9.onrender.com/) (email -> key).
  2. The user pastes the key in the sidebar of the chatbot.
  3. For each message, the chatbot sends the last 10 messages to `POST /v1/chat` with the key as a Bearer token.
  4. The gateway checks the key and the limits, calls an AI provider (with automatic fallback), and returns the answer.

  The chatbot has no AI model inside. It is a client of the gateway, so the gateway can also serve other apps.

  ## Features.

  - Chat interface built with Streamlit
  - Conversation memory: the last 10 messages are sent with every request
  - Reply time (⌚) shown under every bot answer
  - Each user enters their own API key (the app does not save it)
  - Clear messages for an invalid key (401/403), the daily limit (429) and connection problems

  ## Tech stack

  Python, Streamlit, Requests. THe backend is [free-llm-api]
  (https://github.com/Jay00MNNIT/free-llm-api) (FastAPI, deployed on Render).

  ## Run it locally

  ```bash
  git clone https://github.com/Jay00MNNIT/our-chatbot.git
  cd our-chatbot
  python -m venv .venv
  source .venv/bin/activate     # Windows (Powershell): .venv\Scripts\activate
  python -m pip install -r requirements.txt
  python -m streamlit run app.py
  ```
  Open `http://localhost:8501`, paste your key in the sidebar, and chat.

  Optional: create a `.env` file to use a different gateway:

  ```
  API_URL=https://your-gateway.example.com/v1/chat
  ```

  `Chatbot.py` is a terminal version of the chatbot. It reads `API_URL` and `API_KEY` from `.env`.

  ## Project structure

  ```
  app.py            Streamlit chatbot (main app)
  chatbot.py        Terminal version
  requirements.txt  Python libraries
  ```

  ## Limits

  - No internet access: the bot cannot answer live news or weather.
  - THe conversation is lost when the browser page is refreshed.
  - It depends on free tiers, so answers can be slow or temporarily unavailable.
