import os
import requests
from dotenv import load_dotenv
from fastapi import APIRouter, HTTPException

router = APIRouter()
load_dotenv()

HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY")
MODEL_NAME = "facebook/blenderbot-400M-distill"
API_URL = f"https://api-inference.huggingface.co/models/{MODEL_NAME}"
HEADERS = {"Authorization": f"Bearer {HUGGINGFACE_API_KEY}"}

@router.post("/api/chat/send")
async def chat_with_model(payload: dict):
    try:
        user_message = payload.get("message", "")
        if not user_message:
            raise HTTPException(status_code=400, detail="No message provided")

        response = requests.post(API_URL, headers=HEADERS, json={"inputs": user_message})
        response.raise_for_status()
        data = response.json()

        # Extract response text
        model_reply = data[0]["generated_text"] if isinstance(data, list) else data.get("generated_text", "I'm here to listen.")

        return {
            "response": model_reply,
            "source": MODEL_NAME
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
