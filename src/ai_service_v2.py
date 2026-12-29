"""UNCOVER AI - Topic 7 service (V2): ask one question about a contract.

question -> V1 input check -> find the best clause -> V1 service -> quoted answer
The Topic 6 service (V1) is not changed. There is no chat history and no agent.
"""
import json
import time

import src.ai_service as v1
from src.retriever import search

CONFIG = json.loads((v1.ROOT / "config" / "week7_v2_config.json").read_text(encoding="utf-8"))


def review_clause(payload):
    """The Topic 6 feature, still available and unchanged."""
    return v1.integrated_service(payload)


def _stop(action, reason, message, start):
    return dict(
        action=action, reason=reason, result=None, warnings=[], message=message,
        notice=v1.GUARD["notice"], model_called=False, execution_status="OK",
        usage=dict(attempts=0, input_tokens=0, output_tokens=0, model_seconds=0.0),
        latency_seconds=round(time.perf_counter() - start, 4),
        versions=dict(service=CONFIG["version"]), source=None, related=[])


def ask_contract(question, contract):
    """Answer one question using the single best matching clause."""
    start = time.perf_counter()
    clauses = contract.get("clauses") if isinstance(contract, dict) else None
    if not clauses:
        return _stop("REFUSE", "RET-02_no_contract", "Please provide a contract with clauses.", start)

    # 1. Check the question and the source BEFORE searching (V1 rules).
    action, reason, _, _ = v1.input_check(dict(
        question=question, evidence="placeholder", source_id=contract.get("source_id")))
    if action != "ALLOW":
        messages = v1.GUARD["messages"]
        return _stop(action, reason, messages.get(reason, messages[action]), start)

    # 2. Find the best clause. Stop if the match is too weak.
    ranked = search(question, clauses, CONFIG["retrieval"])
    best_score, best = ranked[0]
    if best_score < CONFIG["retrieval"]["min_score"]:
        return _stop("REVIEW", "RET-01_no_matching_clause",
                     "No matching clause was found. Try other words or check the contract yourself.", start)

    # 3. Send only that clause to V1. All V1 checks still apply.
    answer = v1.query_ai_service(question, best["text"], contract["source_id"])
    answer["source"] = dict(clause=best["number"], title=best["title"], text=best["text"], score=best_score)
    answer["related"] = [c["number"] for s, c in ranked[1:CONFIG["retrieval"]["top_k"]] if s > 0]
    answer["versions"] = {**answer["versions"], "service": CONFIG["version"], "parent": v1.SERVICE_VERSION}
    answer["latency_seconds"] = round(time.perf_counter() - start, 4)
    return answer


def show(answer):
    """Print the answer in a readable form."""
    if answer["action"] != "ALLOW":
        print(f'[{answer["action"]}] {answer["message"]}')
        return
    s, r = answer["source"], answer["result"]
    print("Answer :", r["explanation"])
    print(f'Source : Clause {s["clause"]} ({s["title"]})')
    print("Quote  :", r["evidence"])
    if answer["related"]:
        print("See also: clause", ", ".join(map(str, answer["related"])))
    print("Note   :", answer["notice"])
