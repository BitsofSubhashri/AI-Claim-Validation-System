from dotenv import load_dotenv

load_dotenv()
import os
import time
import google.generativeai as genai

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
MODEL_NAME = "gemini-2.5-flash"
MAX_RETRIES = 1
RETRY_DELAY_SECONDS = 2

if not GEMINI_API_KEY:
    raise EnvironmentError("GEMINI_API_KEY environment variable is not set.")

genai.configure(api_key=GEMINI_API_KEY)
_model = genai.GenerativeModel(MODEL_NAME)


def call_llm(prompt: str) -> str:
    """
    Sends a prompt to Gemini 2.5 Flash and returns the plain text response.
    Retries on transient failures. Always returns a string (never raises
    on API failure — returns an empty string after exhausting retries so
    callers can apply their own fallback/default logic).
    """
    last_error = None

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = _model.generate_content(prompt)
            text = _extract_text(response)
            if text:
                return text.strip()
            last_error = "Empty response from model"
        except Exception as e:
            last_error = e

        if attempt < MAX_RETRIES:
            time.sleep(RETRY_DELAY_SECONDS * attempt)

    print(f"[llm_client] call_llm failed after {MAX_RETRIES} attempts: {last_error}")
    return ""


def _extract_text(response) -> str:
    """
    Safely extracts text from a Gemini response object, handling cases
    where .text may be missing (e.g. blocked or empty candidates).
    """
    try:
        return response.text
    except (ValueError, AttributeError):
        pass

    try:
        candidates = getattr(response, "candidates", None)
        if candidates:
            parts = candidates[0].content.parts
            return "".join(getattr(p, "text", "") for p in parts)
    except (AttributeError, IndexError):
        pass

    return ""