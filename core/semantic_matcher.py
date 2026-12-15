import re
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from config.settings import SEMANTIC_THRESHOLD


class SemanticMatcher:
    """
    Matches every JD-extracted skill against the resume using
    sentence-transformer embeddings + cosine similarity.
    Zero predefined lists — pure vector math.
    """

    _model = None   # class-level cache so we load only once per session

    def __init__(self):
        if SemanticMatcher._model is None:
            print("Loading semantic model (first run only)...")
            SemanticMatcher._model = SentenceTransformer('all-MiniLM-L6-v2')
            print("Semantic model ready.")
        self.model = SemanticMatcher._model

    # ── Public API ───────────────────────────────────────────────────────────
    def match(self, resume_text: str, jd_skills: list, threshold: float = None) -> dict:
        """
        For each skill extracted from the JD, check if the resume
        contains it (semantically). Returns a structured result dict.
        """
        if not jd_skills:
            return self._empty_result()
        if threshold is None:
            threshold = SEMANTIC_THRESHOLD

        # Compare skills against whole chunks AND individual lines: a one-word
        # skill scores far higher against "Skills: SQL, Python" than against a
        # 150-word chunk, so line-level units stop obvious mentions being missed.
        chunks            = self._chunk(resume_text) + self._lines(resume_text)
        resume_embeddings = self.model.encode(chunks, show_progress_bar=False,
                                              batch_size=32)
        skill_embeddings  = self.model.encode(jd_skills, show_progress_bar=False,
                                              batch_size=32)
        sim_matrix        = cosine_similarity(skill_embeddings, resume_embeddings)
        found, missing, scores = [], [], {}

        lower_resume = resume_text.lower()
        for skill, sims in zip(jd_skills, sim_matrix):
            best = float(np.max(sims))
            if self._mentions(lower_resume, skill):
                best = max(best, 1.0)   # explicitly written in the resume
            scores[skill] = round(best, 3)

            if best >= threshold:
                found.append(skill)
            else:
                missing.append(skill)

        total   = len(jd_skills)
        matched = len(found)
        pct     = round((matched / total) * 100, 1) if total else 0

        return {
            "overall_score":    pct,
            "found_skills":     found,
            "missing_skills":   missing,
            "skill_scores":     scores,
            "total_jd_skills":  total,
            "matched_count":    matched
        }

    def overall_similarity(self, resume_text: str, jd_text: str) -> float:
        """High-level document-level cosine similarity (0–100)."""
        r_emb = self.model.encode([resume_text[:3000]], show_progress_bar=False)
        j_emb = self.model.encode([jd_text[:3000]],    show_progress_bar=False)
        sim   = cosine_similarity(r_emb, j_emb)[0][0]
        return round(float(sim) * 100, 1)

    # ── Helpers ──────────────────────────────────────────────────────────────
    def _chunk(self, text: str, size: int = 150, overlap: int = 50) -> list:
        words = text.split()
        step  = size - overlap
        chunks = [
            ' '.join(words[i:i + size])
            for i in range(0, len(words), step)
            if words[i:i + size]
        ]
        return chunks or [text]

    @staticmethod
    def _lines(text: str) -> list:
        return [l.strip() for l in re.split(r'[\n•;]', text) if len(l.split()) >= 1 and l.strip()]

    @staticmethod
    def _mentions(lower_text: str, skill: str) -> bool:
        """Literal, word-bounded, case-insensitive mention (e.g. 'C++', 'Node.js')."""
        s = skill.lower().strip()
        if len(s) < 2:
            return False
        return re.search(r'(?<![\w])' + re.escape(s) + r'(?![\w])', lower_text) is not None

    def _empty_result(self) -> dict:
        return {
            "overall_score":   0,
            "found_skills":    [],
            "missing_skills":  [],
            "skill_scores":    {},
            "total_jd_skills": 0,
            "matched_count":   0
        }