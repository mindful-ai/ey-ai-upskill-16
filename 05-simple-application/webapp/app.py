# Imports
import os
import uuid

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from openai import OpenAI

# Read API keys (.env next to app.py, falls back to the original project path)
load_dotenv()
_legacy_env = r"C:\Users\mindf\OneDrive\Projects\mindful-learning-academy\ey-24-01\.env"
if os.path.exists(_legacy_env):
    load_dotenv(_legacy_env)

# Initialize OpenAI-compatible client (Groq)
llm_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url=os.getenv("GROQ_BASE_URL") or None,
    timeout=30.0,
    max_retries=2,
)

# Select model
model = os.getenv("GROQ_MODEL") or "openai/gpt-oss-120b"

SYSTEM_PROMPT = {"role": "system", "content": "You are a helpful food and nutrition assistant and you answer only food and nutrition related questions. If the question is not related to food and nutrition, politely decline to answer."}

# In-memory conversation store: {session_id: [messages]}
conversations = {}

app = Flask(__name__)


def get_history(session_id):
    """Return (creating if needed) the conversation history for a session."""
    if session_id not in conversations:
        conversations[session_id] = [SYSTEM_PROMPT.copy()]
    return conversations[session_id]


# Landing page
@app.route("/")
def index():
    return render_template("index.html")


# Chat pop-up window
@app.route("/chat")
def chat_window():
    return render_template("chat.html")


# Start a new session
@app.route("/api/session", methods=["POST"])
def new_session():
    session_id = uuid.uuid4().hex
    get_history(session_id)
    return jsonify({"session_id": session_id})


# Send a message
@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    user_input = (data.get("message") or "").strip()

    if not session_id or not user_input:
        return jsonify({"error": "session_id and message are required"}), 400

    history = get_history(session_id)
    history.append({"role": "user", "content": user_input})

    try:
        response = llm_client.chat.completions.create(
            model=model,
            messages=history,
            max_completion_tokens=500,
        )
        ai_message = response.choices[0].message.content or ""
        history.append({"role": "assistant", "content": ai_message})
        return jsonify({"reply": ai_message})

    except Exception as e:
        # Roll back the unanswered user message so history stays consistent
        history.pop()
        return jsonify({"error": f"I'm sorry, I encountered an error: {e}"}), 500


# Restart the conversation
@app.route("/api/reset", methods=["POST"])
def reset():
    data = request.get_json(silent=True) or {}
    session_id = data.get("session_id")
    if session_id:
        conversations[session_id] = [SYSTEM_PROMPT.copy()]
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
