import os
from dotenv import load_dotenv

load_dotenv()

# ── API Configuration ────────────────────────────────────────────────────────
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL_NAME  = "openrouter/nvidia/nemotron-3-ultra-550b-a55b:free"


def _find_secret(node, name: str) -> str:
    """Look for `name` at the top level of st.secrets, then inside any [section]."""
    try:
        if name in node:
            return str(node[name]).strip()
        for key in node:
            value = node[key]
            if hasattr(value, "keys"):
                found = _find_secret(value, name)
                if found:
                    return found
    except Exception:
        pass
    return ""


def get_setting(name: str, default: str = "") -> str:
    """
    Read a setting at call time (not import time), so secrets added or
    changed on Streamlit Cloud are picked up without a reboot.
    Order: environment / .env  →  Streamlit secrets  →  default.
    """
    value = os.getenv(name, "").strip().strip('"').strip("'")
    if value:
        return value
    try:
        import streamlit as st
        value = _find_secret(st.secrets, name).strip('"').strip("'")
    except Exception:   # no secrets file, or not running under Streamlit
        value = ""
    return value or default


def get_api_key() -> str:
    return get_setting("OPENROUTER_API_KEY")


def get_model_id() -> str:
    """Model id for the OpenRouter HTTP API (MODEL_NAME may include "openrouter/")."""
    name = get_setting("MODEL_NAME", DEFAULT_MODEL_NAME)
    return name[len("openrouter/"):] if name.startswith("openrouter/") else name


def get_crewai_model_name() -> str:
    """Model id as CrewAI expects it (provider prefix required)."""
    return f"openrouter/{get_model_id()}"

# Public URL of the deployed app (sent to OpenRouter as HTTP-Referer; optional).
APP_URL = os.getenv("APP_URL", "https://resumify.app")

# ── Semantic Matching ────────────────────────────────────────────────────────
SEMANTIC_THRESHOLD = 0.42   # Default cosine similarity cutoff for skill match (0–1)

# ── ATS Score Weights (must sum to 100) ─────────────────────────────────────
ATS_WEIGHTS = {
    "contact_info":    15,
    "section_headers": 20,
    "bullet_points":   15,
    "file_format":     10,
    "length":          10,
    "no_tables":       10,
    "keywords":        10,
    "dates_format":    10,
}

# ── Section Detection Keywords ───────────────────────────────────────────────
SECTION_KEYWORDS = [
    "summary", "objective", "profile", "about",
    "experience", "work experience", "employment", "work history",
    "education", "academic", "qualifications",
    "skills", "technical skills", "competencies",
    "projects", "certifications", "achievements",
    "awards", "languages", "interests", "references",
    "publications", "volunteer", "leadership"
]

# ── Upload limits ────────────────────────────────────────────────────────────
MAX_UPLOAD_MB = 5
