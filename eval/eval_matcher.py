"""
Measure skill-matching accuracy of the original vs. the current matcher on
eval/dataset.py.  Run from the project root:  python -m eval.eval_matcher
"""
import time
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

from core.preprocessor import TextPreprocessor
from core.semantic_matcher import SemanticMatcher
from eval.dataset import RESUMES

THRESHOLD = 0.42


def original_scores(model, text, skills):
    """The matcher as it was before the fix: 150-word chunks only, no literal check."""
    words = text.split()
    chunks = [' '.join(words[i:i + 150]) for i in range(0, len(words), 100) if words[i:i + 150]] or [text]
    r = model.encode(chunks, show_progress_bar=False)
    return {s: float(np.max(cosine_similarity(model.encode([s], show_progress_bar=False), r)[0]))
            for s in skills}


def metrics(pairs, threshold):
    tp = sum(1 for y, s in pairs if y and s >= threshold)
    fp = sum(1 for y, s in pairs if not y and s >= threshold)
    fn = sum(1 for y, s in pairs if y and s < threshold)
    tn = sum(1 for y, s in pairs if not y and s < threshold)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return dict(tp=tp, fp=fp, fn=fn, tn=tn, precision=p, recall=r, f1=f1,
                accuracy=(tp + tn) / len(pairs))


def main():
    pre = TextPreprocessor()
    matcher = SemanticMatcher()
    old_pairs, new_pairs, errors, times = [], [], [], []

    for res in RESUMES:
        text = pre.preprocess(res["text"])["normalized_text"]
        skills = res["present"] + res["absent"]
        labels = {s: True for s in res["present"]} | {s: False for s in res["absent"]}

        old = original_scores(matcher.model, text, skills)
        t = time.perf_counter()
        new = matcher.match(text, skills, threshold=THRESHOLD)["skill_scores"]
        times.append(time.perf_counter() - t)

        for s in skills:
            old_pairs.append((labels[s], old[s]))
            new_pairs.append((labels[s], new[s]))
            if labels[s] != (new[s] >= THRESHOLD):
                errors.append(f"{res['id']:18s} {s:32s} label={'present' if labels[s] else 'absent':7s} score={new[s]:.3f}")

    n_pos = sum(y for y, _ in new_pairs)
    print(f"Resumes: {len(RESUMES)} | labelled skill pairs: {len(new_pairs)} "
          f"({n_pos} present, {len(new_pairs) - n_pos} absent) | threshold {THRESHOLD}\n")
    for name, pairs in [("Original matcher", old_pairs), ("Current matcher", new_pairs)]:
        m = metrics(pairs, THRESHOLD)
        print(f"{name:17s} precision {m['precision']:.1%}  recall {m['recall']:.1%}  "
              f"F1 {m['f1']:.1%}  accuracy {m['accuracy']:.1%}  "
              f"(TP {m['tp']} FP {m['fp']} FN {m['fn']} TN {m['tn']})")

    # Fairness check: best F1 the original could reach with ANY threshold
    best = max((metrics(old_pairs, t)["f1"], t) for t in np.arange(0.00, 0.90, 0.01))
    print(f"\nOriginal matcher, best possible threshold {best[1]:.2f}: F1 {best[0]:.1%}")

    print(f"\nMatching time per resume (current matcher, model loaded): "
          f"mean {np.mean(times) * 1000:.0f} ms, max {np.max(times) * 1000:.0f} ms")
    print(f"\nCurrent matcher errors ({len(errors)}):")
    print("\n".join(errors))


if __name__ == "__main__":
    main()
