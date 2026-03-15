import google.generativeai as genai
import os
from pathlib import Path
from dotenv import load_dotenv

# Load env manually since we are outside app context
env_path = Path("backend/.env")
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    # Try finding in root .env if backend/.env failed
    load_dotenv(dotenv_path=".env")
    api_key = os.getenv("GEMINI_API_KEY")

print(f"API Key found: {'Yes' if api_key else 'No'}")
# print(f"Key preview: {api_key[:5]}..." if api_key else "")

if api_key:
    genai.configure(api_key=api_key)
    try:
        print("Listing available models...")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
    except Exception as e:
        print(f"Error listing models: {e}")
else:
    print("Cannot list models without API Key.")
