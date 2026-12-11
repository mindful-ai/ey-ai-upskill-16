# Imports
import os
import sys

from dotenv import load_dotenv
from groq import Groq

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Read API keys
load_dotenv(r"C:\Users\mindf\OneDrive\Projects\mindful-learning-academy\ey-24-01\.env")

# Initialize Groq client
llm_client = Groq(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com",
    timeout=30.0,
    max_retries=2,
)

# Select model
model = os.getenv("GROQ_MODEL") or "openai/gpt-oss-20b"

# Chat function
def chat():

    # Welcome message
    print("Welcome to the Chatbot! Type 'exit', 'quit', or 'end' to exit.")
    print("You can ask questions or have a conversation with the AI.")
    print("------------------------------------------------------------")

    # Initialize Conversation History (list)
    conversation_history = [
        {"role": "system", "content": "You are a helpful assistant."}
    ]

    # Infinite loop
    while True:
    
        # User input
        user_input = input("You: ")

        # Check for the exit condition (exit, quit, end)
        if user_input.lower() in ["exit", "quit", "end"]:
            print("Chatbot: Goodbye!")
            break

        # Add user input to conversation history
        conversation_history.append({"role": "user", "content": user_input})

        # Build a prompt using conversation history
        try:

            # Get the Groq response
            response = llm_client.chat.completions.create(
                model=model,
                messages=conversation_history,
                max_completion_tokens=500,
            )

            # extract the output text
            ai_message = response.choices[0].message.content

            # print the output text
            print(f"Chatbot: {ai_message}")

            # add the ai message into the conversation history as an object with a role
            conversation_history.append({"role": "assistant", "content": ai_message})

        except Exception as e:

            # Add an exception message
            print(f"Chatbot: I'm sorry, I encountered an error: {e}")


# run the chatbot
if __name__ == "__main__":
    chat()