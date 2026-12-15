import re
from crewai import Agent
from crewai.tools import BaseTool
from agents.llm_config import get_llm
try:
    from ddgs import DDGS                 # current package name
except ImportError:                       # older installs
    from duckduckgo_search import DDGS
from pydantic import BaseModel, Field
from typing import Type


SEARCH_BACKENDS = ["yahoo", "duckduckgo", "bing", "auto"]
AD_URL = re.compile(r"(bing\.com/aclick|duckduckgo\.com/y\.js|googleadservices|doubleclick\.net)", re.I)


class DDGSearchInput(BaseModel):
    query: str = Field(description="Search query to look up on DuckDuckGo")


class DuckDuckGoSearchTool(BaseTool):
    name: str        = "DuckDuckGo Search"
    description: str = (
        "Searches DuckDuckGo for learning resources. "
        "Input a specific search query. Returns top 4 results with titles and URLs."
    )
    args_schema: Type[BaseModel] = DDGSearchInput

    def _run(self, query: str) -> str:
        errors = []
        # Backends that return direct URLs first; "auto" (may return redirect links) last.
        for backend in SEARCH_BACKENDS:
            try:
                with DDGS() as ddgs:
                    results = list(ddgs.text(query, max_results=10, backend=backend))
            except Exception as e:
                errors.append(f"{backend}: {e}")
                continue
            lines = []
            for r in results:
                href  = (r.get("href") or "").strip()
                title = (r.get("title") or "No title").strip()
                # Skip relative/redirect links and ad-click URLs
                if not re.match(r"^https?://", href) or AD_URL.search(href):
                    continue
                lines.append(f"• {title} — {href}")
                if len(lines) == 4:
                    break
            if lines:
                return "\n".join(lines)
        return f"No results found for: {query}" + (f" ({'; '.join(errors)[:200]})" if errors else "")


def create_web_search_agent() -> Agent:
    return Agent(
        role="Learning Resources Researcher",
        goal=(
            "Find and list the best learning resources for each missing skill. "
            "Search one skill at a time and always complete resources for ALL skills."
        ),
        backstory=(
            "You are an educational researcher who finds top learning materials. "
            "You search efficiently, complete all skills, and present clean, "
            "formatted resource lists with real URLs."
        ),
        llm=get_llm(),
        tools=[DuckDuckGoSearchTool()],
        verbose=True,
        allow_delegation=False,
        max_iter=6
    )