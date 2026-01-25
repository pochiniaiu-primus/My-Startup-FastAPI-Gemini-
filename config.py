import os
from dotenv import load_dotenv
from dataclasses import dataclass

# Load variables from .env into environment(Local development).
load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables."""
    gemini_api_key: str


def load_settings() -> Settings:
    """
    Load and validate settings.
    raises:
        ValueError if GEMINI_API_KEY is missing
    """
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Create a .env file and set GEMINI_API_KEY=..."
        )

    return Settings(gemini_api_key=api_key)


# Simple singleton-style settings object.
settings = load_settings()
