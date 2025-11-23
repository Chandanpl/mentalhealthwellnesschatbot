import os
import requests

# Optionally load environment variables
from dotenv import load_dotenv
load_dotenv()

# Hugging Face model endpoint
# You can switch to another model if you like (e.g. "facebook/blenderbot-400M-distill")
HUGGINGFACE_MODEL = os.getenv("HUGGINGFACE_MODEL", "microsoft/DialoGPT-medium")
HUGGINGFACE_API_URL = f"https://api-inference.huggingface.co/models/{HUGGINGFACE_MODEL}"

# Optional (if you have a Hugging Face API key)
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")

HEADERS = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"} if HUGGINGFACE_API_KEY else {}

class LLMService:
    """Handles communication with Hugging Face chat model."""

    def __init__(self):
        print(f"🤖 Using Hugging Face model: {HUGGINGFACE_MODEL}")

    def generate_response(self, message: str, context: str = None):
        """Generate a chat response using Hugging Face text-generation API."""

        payload = {"inputs": message}

        try:
            response = requests.post(HUGGINGFACE_API_URL, headers=HEADERS, json=payload, timeout=30)
            response.raise_for_status()

            data = response.json()

            # Handle typical Hugging Face response structure
            if isinstance(data, list) and len(data) > 0 and "generated_text" in data[0]:
                reply = data[0]["generated_text"]
            elif isinstance(data, dict) and "generated_text" in data:
                reply = data["generated_text"]
            else:
                reply = "I'm here to listen — could you tell me more about how you're feeling?"

            return reply.strip()

        except requests.exceptions.RequestException as e:
            print(f"❌ Hugging Face API error: {e}")
            return "I'm sorry, I'm having trouble reaching the AI service right now."

# Create an instance for easy import
llm_service = LLMService()
