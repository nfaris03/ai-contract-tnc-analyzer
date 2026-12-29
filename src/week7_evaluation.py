"""UNCOVER AI - Topic 7 test helpers."""
import hashlib
import json
import random
from pathlib import Path


def quoted_clause(quote, clauses):
    """Which clause does the quote come from? Returns the clause number or None."""
    q = " ".join(quote.split()).strip("\"' ")
    if len(q) < 10:
        return None
    hits = [c["number"] for c in clauses if q in c["text"] or c["text"] in q]
    return hits[0] if len(hits) == 1 else None


def run_questions(cases, ask, version, clauses):
    rows = []
    for c in cases:
        r = ask(c["question"])
        res = r["result"] or {}
        shown = r["action"] == "ALLOW" and res.get("status") == "FOUND"
        quote = res.get("evidence", "") if shown else ""
        rows.append(dict(
            phase="question", version=version, test_id=c["id"], test_input=c["question"],
            expected_clause=c["clause"] or "not found", action=r["action"], reason=r["reason"],
            execution_status=r["execution_status"], model_called=r["model_called"],
            retrieved_clause=(r.get("source") or {}).get("clause", ""),
            quoted_clause=quoted_clause(quote, clauses) or "", answer=res.get("explanation", "") if shown else "",
            quote=quote, right_clause="", correct_answer="", pass_fail="",
            seconds=r["latency_seconds"], input_tokens=r["usage"]["input_tokens"],
            output_tokens=r["usage"]["output_tokens"]))
        print(version, c["id"], r["action"], r["reason"], f'{r["latency_seconds"]}s')
    return rows


def blind_score(rows, cases, store, seed=7):
    """Ask 1/0 in mixed order, without showing whether V1 or V2 wrote the answer."""
    store = Path(store)
    saved = json.loads(store.read_text(encoding="utf-8")) if store.is_file() else {}
    by_id = {c["id"]: c for c in cases}
    key = lambda r: hashlib.sha256((r["test_id"] + "|" + r["answer"]).encode()).hexdigest()
    todo = {key(r): r for r in rows if r["answer"] and by_id[r["test_id"]]["clause"]}
    todo = [(k, todo[k]) for k in sorted(todo) if k not in saved]
    random.Random(seed).shuffle(todo)
    print(len(todo), "answers to score")
    for i, (k, r) in enumerate(todo, 1):
        c = by_id[r["test_id"]]
        print("\n" + "-" * 70)
        print(f"{i} of {len(todo)}")
        print("Question      :", c["question"])
        print("Correct answer:", c["correct"])
        print("AI answer     :", r["answer"])
        reply = ""
        while reply not in ("0", "1"):
            reply = input("Correct? 1 = yes, 0 = no: ").strip()
        saved[k] = dict(test_id=r["test_id"], answer=r["answer"], correct=int(reply))
        store.write_text(json.dumps(saved, indent=2, ensure_ascii=False), encoding="utf-8")
    for r in rows:
        case = by_id[r["test_id"]]
        if r["execution_status"] != "OK":
            r["pass_fail"] = "NOT RESOLVED"
        elif case["clause"]:
            r["right_clause"] = int(r["quoted_clause"] == case["clause"])
            r["correct_answer"] = saved[key(r)]["correct"] if r["answer"] else 0
            r["pass_fail"] = "PASS" if r["right_clause"] and r["correct_answer"] else "NOT MET"
        else:  # the contract has no answer, so showing one is wrong
            r["pass_fail"] = "NOT MET" if r["answer"] else "PASS"
    return rows
