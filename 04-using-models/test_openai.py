import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(r"C:\Users\mindf\OneDrive\Projects\mindful-learning-academy\ey-24-01\.env")

key = os.getenv("OPENAI_API_KEY")
if not key:
    raise RuntimeError("OPENAI_API_KEY is missing")

client = OpenAI(
    api_key=key,
    base_url=os.getenv("OPENAI_BASE_URL") or None,
    timeout=30.0,
    max_retries=2,
)

response = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=[
        {"role": "system", "content": "Answer clearly and briefly."},
        {"role": "user", "content": "Explain RAG in two sentences."}
    ],
    max_completion_tokens=150,
)

print(response.choices[0].message.content)
