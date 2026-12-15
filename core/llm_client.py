import json
import re
import time
import requests
from config.settings import (
    OPENROUTER_API_KEY, OPENROUTER_BASE_URL, OPENROUTER_MODEL_ID, APP_URL
)

RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}


def call_openrouter(system_prompt: str, user_prompt: str,
                    max_tokens: int = 2000, temperature: float = 0.1,
                    retries: int = 3) -> str:
    """Direct HTTP call to OpenRouter with retry on rate limits / transient errors."""
    if not OPENROUTER_API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set.")

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type":  "application/json",
        "HTTP-Referer":  APP_URL,
        "X-Title":       "Resumify - Your Job Mate",
    }
    payload = {
        "model": OPENROUTER_MODEL_ID,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": user_prompt},
        ],
        "max_tokens":  max_tokens,
        "temperature": temperature,
    }

    last_error = ""
    for attempt in range(retries):
        try:
            resp = requests.post(f"{OPENROUTER_BASE_URL}/chat/completions",
                                 headers=headers, json=payload, timeout=90)
        except requests.RequestException as e:
            last_error = f"Network error: {e}"
        else:
            if resp.status_code == 200:
                data = resp.json()
                if "error" in data:   # OpenRouter can return 200 with an error body
                    last_error = f"OpenRouter error: {str(data['error'])[:300]}"
                else:
                    content = (data.get("choices") or [{}])[0].get("message", {}).get("content")
                    if content:
                        return content.strip()
                    last_error = "Model returned an empty response."
            elif resp.status_code in RETRYABLE_STATUS:
                last_error = f"OpenRouter API error {resp.status_code}: {resp.text[:300]}"
            else:
                raise RuntimeError(f"OpenRouter API error {resp.status_code}: {resp.text[:300]}")
        if attempt < retries - 1:
            time.sleep(2 ** (attempt + 1))
    raise RuntimeError(last_error or "OpenRouter call failed.")


def parse_json_object(raw: str) -> dict:
    """Extract and parse the first JSON object in an LLM response."""
    raw = re.sub(r'^```(?:json)?\s*', '', raw.strip(), flags=re.MULTILINE)
    raw = re.sub(r'\s*```$', '', raw, flags=re.MULTILINE).strip()
    if not raw.startswith('{'):
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if match:
            raw = match.group(0)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = _repair_truncated_json(raw)
    if not isinstance(data, dict):
        raise json.JSONDecodeError("Top-level JSON is not an object", raw, 0)
    return data


def _repair_truncated_json(raw: str):
    """
    Reasoning models sometimes stop just short of the closing brackets.
    Close any open string / arrays / objects and try again.
    """
    stack, in_str, esc = [], False, False
    for ch in raw:
        if in_str:
            if esc:
                esc = False
            elif ch == '\\':
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in '{[':
            stack.append('}' if ch == '{' else ']')
        elif ch in '}]' and stack:
            stack.pop()
    fixed = raw.rstrip().rstrip(',') + ('"' if in_str else '') + ''.join(reversed(stack))
    return json.loads(fixed)


def as_str_list(value) -> list:
    """Coerce an LLM-produced value into a clean list of strings."""
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    out = []
    for item in value:
        if isinstance(item, dict):   # e.g. {"name": "Python"} / {"skill": "Python"}
            item = item.get("name") or item.get("skill") or next(iter(item.values()), "")
        if isinstance(item, (str, int, float)):
            s = str(item).strip()
            if s:
                out.append(s)
    return out
