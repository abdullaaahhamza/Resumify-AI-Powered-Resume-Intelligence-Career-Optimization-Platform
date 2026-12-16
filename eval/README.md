# Evaluation

Reproducible measurements of Resumify's skill matcher and pipeline speed.
Run both from the project root with the virtual environment active.

## Skill-matching accuracy — `python -m eval.eval_matcher`

`dataset.py` holds 10 synthetic resumes (fictional people, different roles) with
**195 hand-labelled resume–skill pairs** (111 present, 84 absent). "Present"
skills are evidenced either by name or only by description; many "absent"
skills are near-misses (e.g. *Java* vs *JavaScript*, *Go* vs "go-live").

Results at the app's default threshold (0.42), measured December 2026:

| Matcher | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| Original (embeddings on 150-word chunks only) | 92.0% | 20.7% | 33.8% | 53.8% |
| Current (adds per-line embeddings + exact-mention check) | 91.8% | 91.0% | 91.4% | 90.3% |

Even with the threshold tuned on this set, the original reaches F1 78.2%
(threshold 0.15) versus 93.0% for the current matcher (threshold 0.45).

**Limitations:** the dataset is synthetic and was labelled by the same person
who wrote the fix, so treat it as a sanity check, not a benchmark. Known
weakness: the exact-mention check matches the skill "Go" inside phrases like
"go-live" and "go-to-market".

## Pipeline speed — `python -m eval.time_pipeline`

Runs the same 6 stages as `app.py` on 3 resume/job-description pairs and
times each stage. Needs `OPENROUTER_API_KEY`; results depend on the model and
its load at the time. Measured with `nvidia/nemotron-3-ultra-550b-a55b:free`
on a Windows laptop (CPU):

| Stage | Mean | Range |
|---|---|---|
| Parse + preprocess + ATS check | < 0.1 s | — |
| Skill extraction (LLM) | 10.5 s | 7.6–13.3 s |
| Semantic matching | 0.6 s | 0.5–0.7 s |
| Gap analysis (LLM) | 8.8 s | 5.9–14.5 s |
| Four-agent CrewAI crew (LLM) | 82.9 s | 74.7–87.6 s |
| **Total** | **102.9 s** | 97.5–107.3 s |

All 4 agents returned a report in every run. One-time startup cost: ~30 s to
import the libraries and ~6 s to load the embedding model.
