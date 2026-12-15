import json
from core.llm_client import call_openrouter, parse_json_object, as_str_list


class GapAnalyzer:
    """
    Classifies missing skills into Must Have / Good to Have / Bonus
    using LLM context — no predefined rules.
    """

    CATEGORIES = ["must_have", "good_to_have", "bonus"]

    def _call_llm(self, system_prompt: str, user_prompt: str, max_tokens: int = 3000) -> str:
        return call_openrouter(system_prompt, user_prompt, max_tokens=max_tokens, temperature=0.2)

    def analyze(self, missing_skills: list, jd_extracted: dict, resume_text: str) -> dict:
        if not missing_skills:
            return {
                "must_have":    [],
                "good_to_have": [],
                "bonus":        [],
                "summary":      "🎉 Your resume covers all detected skills for this role!"
            }

        job_title        = jd_extracted.get("job_title", "the role")
        must_in_jd       = jd_extracted.get("must_have_skills", [])
        responsibilities = jd_extracted.get("key_responsibilities", [])

        system_prompt = (
            "You are a precise career analyst. "
            "Return ONLY valid JSON. No markdown. No code fences. No extra text."
        )

        user_prompt = f"""A candidate is applying for: {job_title}

Skills MISSING from their resume (found in JD but not in resume):
{json.dumps(missing_skills, indent=2)}

JD explicitly marked these as required/must-have:
{json.dumps(must_in_jd, indent=2)}

Key responsibilities:
{json.dumps(responsibilities[:6], indent=2)}

Classify EVERY missing skill into exactly one category:
- "must_have": application will likely be rejected without this
- "good_to_have": competitive advantage, learn after must-haves
- "bonus": nice-to-have differentiator

EVERY skill from the missing list must appear in exactly one category. Do not drop any.

Return ONLY this JSON (no markdown, no extra text):
{{
  "must_have": ["skill", ...],
  "good_to_have": ["skill", ...],
  "bonus": ["skill", ...],
  "summary": "One sentence describing the overall skill gap situation."
}}"""

        try:
            result = parse_json_object(self._call_llm(system_prompt, user_prompt))
            return self._reconcile(result, missing_skills)
        except Exception:
            return self._fallback(missing_skills, must_in_jd, job_title)

    def _reconcile(self, result: dict, missing_skills: list) -> dict:
        """Keep only real missing skills, each in exactly one bucket; re-add any the LLM dropped."""
        canonical = {s.lower().strip(): s for s in missing_skills}
        seen, out = set(), {}
        for cat in self.CATEGORIES:
            out[cat] = []
            for s in as_str_list(result.get(cat, [])):
                key = s.lower().strip()
                if key in canonical and key not in seen:
                    seen.add(key)
                    out[cat].append(canonical[key])
        dropped = [s for k, s in canonical.items() if k not in seen]
        out["good_to_have"].extend(dropped)
        summary = result.get("summary")
        out["summary"] = summary.strip() if isinstance(summary, str) else ""
        return out

    def _fallback(self, missing_skills: list, must_in_jd: list, job_title: str) -> dict:
        """Classify using the JD's own must-have list when the LLM call fails."""
        jd_must = {s.lower() for s in as_str_list(must_in_jd)}
        must = [s for s in missing_skills if s.lower() in jd_must]
        if not must:
            must = missing_skills[:max(1, len(missing_skills) // 3)]
        rest = [s for s in missing_skills if s not in must]
        mid  = (len(rest) + 1) // 2
        return {
            "must_have":    must,
            "good_to_have": rest[:mid],
            "bonus":        rest[mid:],
            "summary":      f"You are missing {len(missing_skills)} skills needed for {job_title}."
        }
