"""
Time every stage of the full Resumify pipeline (the same stages app.py runs,
without its cosmetic sleeps).  Run from the project root:
    python -m eval.time_pipeline
Needs OPENROUTER_API_KEY; each run makes ~6-15 LLM calls plus web searches.
"""
import os
import json
import tempfile
import time
import docx

from core.parser import ResumeParser
from core.preprocessor import TextPreprocessor
from core.ats_checker import ATSChecker
from core.skill_extractor import SkillExtractor
from core.semantic_matcher import SemanticMatcher
from core.gap_analyzer import GapAnalyzer
from agents.crew_manager import ResumifyCrewManager
from eval.dataset import RESUMES

JDS = {
    "data_analyst": "Junior Data Analyst. 1+ years with SQL and Python (pandas). Build dashboards "
                    "in Power BI or Tableau. Nice to have: dbt, Airflow, AWS. Strong communication "
                    "skills. Bachelor's in a quantitative field.",
    "backend_dev":  "Backend Engineer. 3+ years building REST APIs in Python (FastAPI or Django). "
                    "PostgreSQL, Docker, Kubernetes, AWS. Experience with Kafka and GraphQL is a plus. "
                    "Write tests and own CI/CD.",
    "ml_engineer":  "Machine Learning Engineer. Train and deploy models with TensorFlow or PyTorch. "
                    "Strong Python, SQL and scikit-learn. MLOps with MLflow, Docker and Kubernetes. "
                    "NLP experience preferred. MSc in CS or related.",
}


def run_once(resume_text, jd):
    t, timings = time.perf_counter(), {}

    def lap(name):
        nonlocal t
        now = time.perf_counter()
        timings[name] = now - t
        t = now

    fd, path = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    d = docx.Document()
    for line in resume_text.split("\n"):
        d.add_paragraph(line)
    d.save(path)
    t = time.perf_counter()
    try:
        parsed = ResumeParser().parse(path);                                      lap("1 parse")
        pre = TextPreprocessor()
        rp, jp = pre.preprocess(parsed["raw_text"]), pre.preprocess_jd(jd);      lap("2 preprocess")
        ats = ATSChecker().analyze(parsed["raw_text"], parsed["format"], rp["sections"]); lap("3 ATS check")
        ex = SkillExtractor()
        jd_x = ex.extract_from_jd(jp["full_text"]); skills = ex.get_all_jd_skills(jd_x); lap("4a skill extraction (LLM)")
        m = SemanticMatcher()
        sem = m.match(rp["normalized_text"], skills)
        m.overall_similarity(rp["normalized_text"], jp["full_text"]);            lap("4b semantic matching")
        gap = GapAnalyzer().analyze(sem["missing_skills"], jd_x, rp["normalized_text"]); lap("5 gap analysis (LLM)")
        out = ResumifyCrewManager().run_analysis(rp["normalized_text"], jp["full_text"],
                                                 ats, sem, gap, jd_x);           lap("6 four-agent crew (LLM)")
    finally:
        os.remove(path)
    return timings, {"skills": len(skills), "ats": ats["total_score"],
                     "match": sem["overall_score"],
                     "agent_outputs_ok": sum(1 for v in out.values() if v.strip())}


def main():
    SemanticMatcher()   # load the model once up front, as a running server would have it
    results = []
    for rid, jd in JDS.items():
        text = next(r["text"] for r in RESUMES if r["id"] == rid)
        timings, info = run_once(text, jd)
        timings["TOTAL"] = sum(timings.values())
        results.append({"id": rid, "timings": timings, **info})
        print("RUN", json.dumps(results[-1]), flush=True)

    print("\n=== SUMMARY (seconds) ===")
    for stage in results[0]["timings"]:
        vals = [r["timings"][stage] for r in results]
        print(f"{stage:28s} mean {sum(vals)/len(vals):7.2f}   min {min(vals):7.2f}   max {max(vals):7.2f}")


if __name__ == "__main__":
    main()
