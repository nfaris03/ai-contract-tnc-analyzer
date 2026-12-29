"""UNCOVER AI - Topic 7 light retrieval. Finds the clause that best matches a question.

It compares words. It does not understand meaning and uses no extra AI model.
Rare words count more than common words (a simple TF-IDF idea).
"""
import math
import re


def words(text, config):
    """Lower case, drop common words, shorten endings, then apply the synonym list."""
    out = set()
    for w in re.findall(r"[a-z]+", text.lower()):
        if w in config["stop_words"]:
            continue
        w = config["synonyms"].get(w, w)
        for ending in ("ation", "ing", "ment", "ed", "es", "s", "e"):
            if w.endswith(ending) and len(w) - len(ending) >= 4:
                w = w[: -len(ending)]
                break
        out.add(w)
    return out


def search(question, clauses, config):
    """Return clauses from best to worst. The score goes from 0 (no match) to 1."""
    clause_words = [words(c["title"] + " " + c["text"], config) for c in clauses]

    def weight(w):
        count = sum(w in cw for cw in clause_words)
        return math.log((len(clauses) + 1) / (count + 0.5))

    asked = words(question, config)
    total = sum(weight(w) for w in asked) or 1.0
    scored = [(round(sum(weight(w) for w in asked & cw) / total, 3), c)
              for c, cw in zip(clauses, clause_words)]

    def title_match(c):  # when two clauses have the same score, prefer the better title
        title = words(c["title"], config)
        return len(asked & title) / max(len(title), 1)

    return sorted(scored, key=lambda x: (-x[0], -title_match(x[1]), x[1]["number"]))
