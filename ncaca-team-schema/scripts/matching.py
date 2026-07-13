"""Matches booklet questions to their item-bank source by normalized stem
text. Shared between the standalone project and the team-schema ingestion
script — this logic doesn't depend on any particular DB schema."""
import re
from difflib import SequenceMatcher

FUZZY_THRESHOLD = 0.85


def norm(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9 ]", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def match_questions(booklet_questions: list[dict], itembank: list[dict]) -> list[dict]:
    exact_index: dict[str, list[dict]] = {}
    for it in itembank:
        exact_index.setdefault(norm(it["stem"]), []).append(it)

    results = []
    for q in booklet_questions:
        key = norm(q["stem"])
        candidates = exact_index.get(key)
        if candidates:
            match = candidates[0] if len(candidates) == 1 else next(
                (c for c in candidates if q["subject_section"] in c["subject"]), candidates[0]
            )
            results.append({**q, "match": match, "match_method": "exact", "score": 1.0})
            continue

        best, best_score = None, 0.0
        for it in itembank:
            if q["subject_section"] not in it["subject"]:
                continue
            score = SequenceMatcher(None, key, norm(it["stem"])).ratio()
            if score > best_score:
                best, best_score = it, score
        results.append({**q, "match": best, "match_method": "fuzzy", "score": round(best_score, 3)})
    return results
