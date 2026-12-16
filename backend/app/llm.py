
import os
from pathlib import Path
import time
from dotenv import load_dotenv
from google import genai

# Load .env from the main project folder
ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

API_KEY = os.getenv("GOOGLE_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "GOOGLE_API_KEY not found. Check your .env file."
    )

# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = "gemini-3.8-flash"

def generate_answer(question, context):

    prompt = f"""
You are MediFind AI, a medicine information assistant.

Use ONLY the provided document context.

Do not invent medical facts.
Do not diagnose or prescribe medicines.
If information is missing, say so.
Always answer in English.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise RuntimeError("Empty Gemini response")

            return response.text

        except Exception as e:
            error = str(e)

            if ("503" in error or "UNAVAILABLE" in error):
                if attempt < 2:
                    wait_time = 2 ** (attempt + 1)
                    print(
                        f"Gemini busy. Retrying in {wait_time} seconds..."
                    )
                    time.sleep(wait_time)
                    continue

            raise RuntimeError(
                f"Gemini API failed: {error}"
            )

def generate_symptom_guidance(symptoms):

    prompt = f"""
You are MediFind AI, a health information assistant.

The user has described these symptoms:
{symptoms}

Follow these safety rules:
1. Do not diagnose any disease or claim certainty.
2. Do not prescribe medicines or dosages.
3. Explain possible general causes only when appropriate.
4. Mention warning signs that require urgent medical attention.
5. If the user reports difficulty breathing, severe chest pain,
   unconsciousness, stroke-like symptoms, or severe bleeding,
   advise immediate emergency medical care.
6. Encourage consultation with a qualified healthcare professional.
7. Ask the user to provide more details if necessary.
8. Always answer in English.
9. Keep the answer clear and easy to understand.

This is general health information, not a medical diagnosis.
"""

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )

            if not response.text:
                raise RuntimeError("Empty Gemini response")

            return response.text

        except Exception as e:
            error = str(e)

            if "503" in error or "UNAVAILABLE" in error:
                if attempt < 2:
                    wait_time = 2 ** (attempt + 1)
                    print(
                        f"Gemini busy. Retrying in {wait_time} seconds..."
                    )
                    time.sleep(wait_time)
                    continue

            raise RuntimeError(
                f"Gemini Symptom Assistant failed: {error}"
            )
