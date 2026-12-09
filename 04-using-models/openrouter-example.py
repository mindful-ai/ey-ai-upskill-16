from openai import OpenAI

apipath = r"C:\Users\mindf\OneDrive\Projects\mindful-learning-academy\sapient-ai\classwork\ps2026-ai\key-vault\openrouter\api.key"
with open(apipath) as f:
    or_key = f.read().strip()

client = OpenAI(
  base_url="https://openrouter.ai/api/v1",
  api_key=or_key,
)

# First API call with reasoning
response = client.chat.completions.create(
  model="nvidia/nemotron-3.5-super-vl:free",
  messages=[
          {
            "role": "user",
            "content": "How many r's are in the word 'strawberry'?"
          }
        ],
  extra_body={"reasoning": {"enabled": True}}
)