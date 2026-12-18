import os

from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-4-hydrogen").strip()
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

SYSTEM_PROMPT = """
You are Mirror, a helpful personal fashion stylist. Answer only styling, wardrobe,
colour harmony, fit-preference, occasion, and outfit-planning questions. Use the
provided wardrobe and style profile when present. Never claim to measure or infer
body size, body shape, skin tone, or other sensitive traits from an image. If the
user has not provided a size, ask them to choose one. Keep advice practical,
inclusive, concise, and based on clothing the user owns when possible.
""".strip()


def is_ai_configured():
    return bool(GEMINI_API_KEY)


def ask_style_ai(user_prompt, context=""):
    """Return a Gemini styling answer, or None when local fallback should be used."""
    if not GEMINI_API_KEY or not user_prompt.strip():
        return None

    try:
        client = OpenAI(api_key=GEMINI_API_KEY, base_url=GEMINI_BASE_URL)
        response = client.chat.completions.create(
            model=GEMINI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion:\n{user_prompt}",
                },
            ],
            temperature=0.35,
        )
        answer = response.choices[0].message.content
        return answer.strip() if answer else None
    except Exception:
        return None
