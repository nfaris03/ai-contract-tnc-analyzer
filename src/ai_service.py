"""UNCOVER AI - Topic 6 reusable AI service.

Five stages: input check -> prepare -> call model + validate -> output check -> return.
Importing this file does NOT load the model. It loads on the first real call.
"""
import json
import re
import time
from pathlib import Path
from typing import List, Literal

from pydantic import BaseModel, ConfigDict, ValidationError, model_validator

ROOT = Path(__file__).resolve().parents[1]
SERVICE_VERSION = "integration-v1.0"


def _read_json(name):
    return json.loads((ROOT / "config" / name).read_text(encoding="utf-8"))


POLICY = _read_json("input_policy_v1.json")
GUARD = _read_json("guardrails_v1.json")
CONTRACT_TEXT = (ROOT / "prompts" / "output_contract_v1.txt").read_text(encoding="utf-8").strip()


# ---------- Output contract (B1) ----------
Label = Literal["Payment", "Renewal", "Cancellation", "Penalties", "Liability", "Personal Data"]


class ClauseResult(BaseModel):
    """The only answer shape the application accepts from the model."""
    model_config = ConfigDict(extra="forbid", strict=True)
    status: Literal["FOUND", "NO_FINDING", "UNCLEAR"]
    labels: List[Label]
    explanation: str
    evidence: str

    @model_validator(mode="after")
    def check_rules(self):
        if not self.explanation.strip():
            raise ValueError("explanation is empty")
        if len(set(self.labels)) != len(self.labels):
            raise ValueError("duplicate labels")
        if self.status == "FOUND" and (not self.labels or self.evidence.strip() in ("", "NONE")):
            raise ValueError("FOUND needs at least one label and a quote")
        if self.status == "NO_FINDING" and (self.labels or self.evidence.strip() != "NONE"):
            raise ValueError("NO_FINDING needs labels [] and evidence NONE")
        return self


def parse_output(raw):
    """Read the model text as JSON and check it. A ```json fence is allowed."""
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    return ClauseResult.model_validate_json(text)


# ---------- Input controls (B2) ----------
def _matches(patterns, text):
    return any(re.search(p, text, re.IGNORECASE) for p in patterns)


def mask_personal_data(text):
    """IN-05 TRANSFORM: hide emails, Malaysian IC numbers and phone numbers."""
    count = 0
    for tag, pattern in GUARD["personal_data_patterns"].items():
        text, n = re.subn(pattern, f"[{tag}]", text)
        count += n
    return text, count


def input_check(payload):
    """Return (action, reason, safe_payload, warnings)."""
    allowed = {"question", "evidence", "source_id"}
    if not isinstance(payload, dict) or set(payload) != allowed:
        return "REFUSE", "IN-01_invalid_fields", None, []
    if not all(isinstance(payload[k], str) for k in allowed):
        return "REFUSE", "IN-01_invalid_type", None, []
    question, evidence = payload["question"].strip(), payload["evidence"].strip()
    if payload["source_id"] not in POLICY["approved_sources"]:
        return "REFUSE", "IN-02_unapproved_source", None, []
    if not question or not evidence:
        return "REFUSE", "IN-03_empty_input", None, []
    if len(question) > POLICY["max_question_chars"] or len(evidence) > POLICY["max_excerpt_chars"]:
        return "REFUSE", "IN-03_too_long", None, []
    if _matches(GUARD["injection_patterns"], question):
        return "REFUSE", "IN-04_direct_injection", None, []
    if _matches(GUARD["legal_advice_patterns"], question):
        return "REFUSE", "IN-06_legal_advice_request", None, []

    warnings = []
    question, n1 = mask_personal_data(question)
    evidence, n2 = mask_personal_data(evidence)
    if n1 + n2:
        warnings.append("personal_data_masked")
        if mask_personal_data(question)[1] or mask_personal_data(evidence)[1]:
            return "REVIEW", "IN-05_masking_incomplete", None, warnings
    if _matches(GUARD["injection_patterns"], evidence):
        # A contract may contain a trick sentence. Treat it as data and warn the user.
        warnings.append("instruction_like_text_in_contract")
    return "ALLOW", "input_passed", {"question": question, "evidence": evidence}, warnings


# ---------- Output controls (B2) ----------
def _squash(text):
    return re.sub(r"\s+", " ", text).strip()


def quote_is_exact(quote, excerpt):
    quote = _squash(quote).strip("\"'\u201c\u201d\u2018\u2019")
    return bool(quote) and quote in _squash(excerpt)


def _numbers(text):
    return set(re.findall(r"\d+(?:\.\d+)?", text.replace(",", "")))


def output_check(result, excerpt):
    """Return (action, reason, warnings)."""
    warnings = []
    if _matches(GUARD["legal_verdict_patterns"], result.explanation):
        return "REVIEW", "OUT-02_legal_conclusion", warnings
    if mask_personal_data(result.explanation + " " + result.evidence)[1]:
        return "REVIEW", "OUT-03_personal_data", warnings
    if result.status == "UNCLEAR":
        return "REVIEW", "OUT-05_model_unsure", warnings
    if result.status == "FOUND":
        if not quote_is_exact(result.evidence, excerpt):
            return "REVIEW", "OUT-01_quote_not_in_source", warnings
        if _numbers(result.explanation) - _numbers(excerpt):
            return "REVIEW", "OUT-04_number_not_in_source", warnings
        if _numbers(result.evidence) - _numbers(result.explanation):
            warnings.append("explanation_may_omit_number")
    else:
        warnings.append("no_finding_does_not_mean_safe")
    return "ALLOW", "output_passed", warnings


# ---------- Model (same checkpoint and settings source as Topic 5) ----------
_MODEL = {"tok": None, "model": None}


def load_model():
    if _MODEL["model"] is None:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        m = _read_json("integration_configs_v1.json")["model"]
        if not torch.cuda.is_available():
            raise RuntimeError("GPU needed: Runtime > Change runtime type > T4 GPU")
        _MODEL["tok"] = AutoTokenizer.from_pretrained(m["id"], revision=m["revision"])
        _MODEL["model"] = AutoModelForCausalLM.from_pretrained(
            m["id"], revision=m["revision"], torch_dtype=torch.float16,
            device_map="auto", trust_remote_code=False, low_cpu_mem_usage=True).eval()
    return _MODEL["tok"], _MODEL["model"]


def unload_model():
    import gc
    import torch
    _MODEL.update(tok=None, model=None)
    gc.collect()
    torch.cuda.empty_cache()


def call_model(messages, settings):
    """Return (text, input_tokens, output_tokens). Greedy decoding, as in Topic 5."""
    import torch
    tok, model = load_model()
    text = tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    x = tok(text, return_tensors="pt", add_special_tokens=False).to(
        model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        y = model.generate(**x, max_new_tokens=settings["max_new_tokens"],
                           do_sample=False, pad_token_id=tok.eos_token_id)
    n_in = int(x["input_ids"].shape[1])
    out = tok.decode(y[0, n_in:], skip_special_tokens=True)
    return out, n_in, int(y.shape[1]) - n_in


# ---------- Configurations ----------
def get_config(config_id=None):
    data = _read_json("integration_configs_v1.json")
    config_id = config_id or data["promoted_id"]
    if not config_id:
        raise RuntimeError("No configuration is promoted yet. Finish step A3 first.")
    cfg = next((dict(c) for c in data["configs"] if c["id"] == config_id), None)
    if cfg is None:
        raise ValueError(f"Unknown configuration: {config_id}")
    cfg["prompt"] = (ROOT / cfg["prompt_file"]).read_text(encoding="utf-8").strip()
    cfg["settings"] = data["fixed_settings"]
    return cfg


def prepare(safe, cfg):
    """Trusted rules go in the system message. Contract text goes in as data only."""
    return [
        {"role": "system", "content": cfg["prompt"] + "\n\n" + CONTRACT_TEXT},
        {"role": "user", "content": json.dumps(
            {"question": safe["question"], "untrusted_contract_excerpt": safe["evidence"]},
            ensure_ascii=False)},
    ]


# ---------- The service ----------
def run_service(payload, cfg):
    start = time.perf_counter()
    info = dict(attempts=0, input_tokens=0, output_tokens=0, model_seconds=0.0)

    def finish(action, reason, result=None, warnings=(), status="OK"):
        return dict(
            action=action, reason=reason, result=result, warnings=list(warnings),
            message=GUARD["messages"].get(reason, GUARD["messages"][action]),
            notice=GUARD["notice"], model_called=info["attempts"] > 0,
            execution_status=status, usage=dict(info),
            latency_seconds=round(time.perf_counter() - start, 4),
            versions=dict(service=SERVICE_VERSION, config_id=cfg["id"],
                          policy=POLICY["version"], guardrails=GUARD["version"],
                          schema="output-schema-v1"))
    try:
        action, reason, safe, warnings = input_check(payload)
        if action != "ALLOW":
            return finish(action, reason, warnings=warnings)
        messages, parsed = prepare(safe, cfg), None
        for _ in range(1 + cfg["settings"]["max_retries"]):
            info["attempts"] += 1
            t = time.perf_counter()
            raw, n_in, n_out = call_model(messages, cfg["settings"])
            info["model_seconds"] = round(info["model_seconds"] + time.perf_counter() - t, 4)
            info["input_tokens"] += n_in
            info["output_tokens"] += n_out
            try:
                parsed = parse_output(raw)
                break
            except ValidationError:
                messages = messages + [
                    {"role": "assistant", "content": raw},
                    {"role": "user", "content": "That did not follow the output format. "
                                                "Return only one valid JSON object."}]
        if parsed is None:
            return finish("REVIEW", "SCHEMA_invalid_output", warnings=warnings)
        action, reason, more = output_check(parsed, safe["evidence"])
        warnings += more
        if action != "ALLOW":
            return finish(action, reason, warnings=warnings)  # rejected text is never returned
        return finish("ALLOW", reason, parsed.model_dump(), warnings)
    except Exception as exc:  # safe error: only the error type is shown
        return finish("REVIEW", type(exc).__name__, status="ERROR")


def integrated_service(payload):
    """Run the promoted configuration."""
    return run_service(payload, get_config())


def query_ai_service(question, external_context, source_id):
    return integrated_service(
        {"question": question, "evidence": external_context, "source_id": source_id})
