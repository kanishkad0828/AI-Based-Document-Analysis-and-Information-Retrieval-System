import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai


# Load environment variables
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# Model configuration
MODEL_NAME = os.getenv(
    "GEMINI_MODEL", "gemini-3.5-flash-lite"
)


# Initialize Gemini client
def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key not found.")

    return genai.Client(api_key=api_key)


# Retrieve available Gemini models
def list_models():
    client = get_client()

    return [
        model.name
        for model in client.models.list()
        if "generateContent" in (model.supported_actions or [])
    ]


# Generate AI response
def generate_response(prompt, model_name=None):
    if not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    client = get_client()

    response = client.models.generate_content(
        model=model_name or MODEL_NAME,
        contents=prompt
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    return response.text.strip()