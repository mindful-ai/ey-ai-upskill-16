from langchain_openrouter import ChatOpenRouter

openrouter_key_path = r"C:\Users\mindf\OneDrive\Projects\mindful-learning-academy\sapient-ai\classwork\ps2026-ai\key-vault\openrouter\api.key"
with open(openrouter_key_path) as f:
    openrouter_key = f.read().strip()
    
llm = ChatOpenRouter(
    model="nvidia/nemotron-3.5-super-vl:free",
    api_key=openrouter_key,
    temperature=0.7,
    max_tokens=1024
)

response = llm.invoke("Explain Graph RAG in simple terms.")
print(response.content)