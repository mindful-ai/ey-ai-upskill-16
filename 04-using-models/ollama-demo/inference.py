# the local API is available at http://localhost:11434

import ollama

MODEL_NAME = "gemma4:e2b"


def run_inference(prompt: str) -> str:
    """Send a prompt to the locally running Ollama model."""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful AI assistant. "
                    "Answer clearly and concisely."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
    )

    return response.message.content


if __name__ == "__main__":
    prompt = (
        "Explain how a data pipeline works "
        "using a simple real-world example."
    )

    try:
        answer = run_inference(prompt)
        print("Prompt:", prompt)
        print("\nLLM Response:\n")
        print(answer)

    except ollama.ResponseError as exc:
        print(f"Ollama returned an error: {exc}")
    except Exception as exc:
        print(f"Could not connect to Ollama: {exc}")
