from crewai import LLM
from config.settings import OPENROUTER_API_KEY, CREWAI_MODEL_NAME, OPENROUTER_BASE_URL


def get_llm() -> LLM:
    # CrewAI needs the "openrouter/" provider prefix; settings guarantees it.
    return LLM(
        model=CREWAI_MODEL_NAME,
        base_url=OPENROUTER_BASE_URL,
        api_key=OPENROUTER_API_KEY,
        temperature=0.3,
        max_tokens=4000
    )
