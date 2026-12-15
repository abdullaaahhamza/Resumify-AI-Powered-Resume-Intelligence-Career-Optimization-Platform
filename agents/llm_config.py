from crewai import LLM
from config.settings import OPENROUTER_BASE_URL, get_api_key, get_crewai_model_name


def get_llm() -> LLM:
    # CrewAI needs the "openrouter/" provider prefix; settings guarantees it.
    return LLM(
        model=get_crewai_model_name(),
        base_url=OPENROUTER_BASE_URL,
        api_key=get_api_key(),
        temperature=0.3,
        max_tokens=4000
    )
