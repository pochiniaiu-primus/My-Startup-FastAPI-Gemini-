from google import genai
from config import settings

DEFAULT_MODEL = "gemini-3-flash-preview"

# The client gets the API key from the environment variable GEMINI_API_KEY.
_client = genai.Client(api_key=settings.gemini_api_key)


def get_answer_from_gemini(prompt: str, model: str = DEFAULT_MODEL) -> str:
    """
    Send prompt to Gemini and return plain text answer.
    raises:
        RuntimeError: if Gemini response is empty or API call fails.
    """
    try:
        response = _client.models.generate_content(model=model, contents=prompt)
        text = getattr(response, "text", None)
        if not text or not str(text).strip():
            raise RuntimeError("Gemini returned an empty response.")

        return str(text).strip()
    except Exception as exc:
        raise RuntimeError(f"Gemini request failed: {exc}")from exc
