import os
from dotenv import load_dotenv

load_dotenv()

# ── API Configuration ────────────────────────────────────────────────────────
OPENROUTER_API_KEY  = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

# MODEL_NAME may be given with or without the "openrouter/" prefix,
# e.g. "openrouter/meta/muse-ember-1.1:free" or "meta/muse-ember-1.1:free".
MODEL_NAME = os.getenv("MODEL_NAME", "").strip() or "openrouter/meta/muse-ember-1.1:free"

# Model id as the OpenRouter HTTP API expects it (no "openrouter/" prefix).
OPENROUTER_MODEL_ID = MODEL_NAME[len("openrouter/"):] if MODEL_NAME.startswith("openrouter/") else MODEL_NAME
# Model id as CrewAI expects it (provider prefix required).
CREWAI_MODEL_NAME = f"openrouter/{OPENROUTER_MODEL_ID}"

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
