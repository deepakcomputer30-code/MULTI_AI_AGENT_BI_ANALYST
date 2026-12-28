
import os

from dotenv import load_dotenv
from groq import Groq

# Load local .env when running on your computer.
load_dotenv()


def get_setting(name: str, default: str = "") -> str:
    """
    Read configuration from Streamlit Cloud Secrets first.
    Fall back to local environment variables.
    """
    value = None

    try:
        import streamlit as st
        value = st.secrets.get(name)
    except Exception:
        value = None

    if value is None or not str(value).strip():
        value = os.getenv(name, default)

    return str(value).strip() if value is not None else default


def get_groq_client() -> Groq:
    """Create a Groq client using the configured API key."""

    api_key = get_setting("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not configured. "
            "Add it to Streamlit Secrets or your local .env file."
        )

    return Groq(api_key=api_key)


GROQ_MODEL = get_setting(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)
