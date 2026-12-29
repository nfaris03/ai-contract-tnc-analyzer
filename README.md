# UNCOVER AI
**AI-Powered Contract Analysis and Document Review Management System**

SAIA3113 — AI Engineering | Nik Muhammad Faris

## Project overview

UNCOVER AI is a proposed decision-support system for reviewing English text-based contracts and Terms & Conditions. It aims to identify important clauses, generate plain-language explanations and display supporting quotations from the original document. The target users are individuals, students and small businesses.

The initial scope covers payment, renewal, cancellation, penalties, liability and personal data. The system is intended to support human review, not provide legal advice.

## Objectives

- Develop a document preparation pipeline for text-based PDFs.
- Evaluate AI models for clause classification and source-grounded explanations.
- Design a document review workflow with traceable findings and responsible AI safeguards.

## System architecture

`PDF upload → validation → text extraction → cleaning and chunking → clause classification → explanation and evidence → review interface`

The application interface, document library and dashboard remain proposed features. See the [architecture decisions](docs/week2_architecture_decisions.md) and [scope extension](docs/uncover_ai_scope_extension.md).

## Laboratory documentation

| Week | Topic | Evidence |
|---|---|---|
| 1 | Project scope | [Project scope](docs/week1_project_scope.md) |
| 2 | Requirements and architecture | [Requirements](docs/week2_requirements.md), [Evaluation criteria](docs/week2_evaluation_criteria.md), [Architecture diagram](docs/week2_architecture_v1.png), [Architecture decisions](docs/week2_architecture_decisions.md) |
| 3 | Data engineering | [Data inventory](docs/week3_data_inventory.md), [Pipeline decisions](docs/week3_pipeline_decisions.md), [Notebook](notebooks/week3_pipeline.ipynb), [Executed notebook](notebooks/week3_pipeline_executed.ipynb), [Manifest](data/week3_manifest.json) |
| 4 | Data quality and bias | [Quality report](docs/week4_data_quality_report.md) |
| 5 | Model selection | [MSDR v1.1](docs/week5_model_selection_decision_record.md), [Evaluation specification](evaluation/week5_private_eval.json), [Results](evaluation/week5_evaluation_results.csv), [Runner](notebooks/week5_model_selection.py) |
| 6 | AI integration | [Integration report](docs/week6_integration_report.md), [Service](src/ai_service.py), [Notebook](notebooks/week6_ai_integration.ipynb), [Bundle](config/integration_bundle_v1.json) |
| 7 | Light retrieval (in progress) | [Service V2](src/ai_service_v2.py), [Search step](src/retriever.py), [Notebook](notebooks/week7_ai_enhancement.ipynb), [Settings and success criteria](config/week7_v2_config.json) |

## Data preparation and quality

The Week 3 pipeline processed PDF and TXT versions of one CUAD agreement. Following correction of duplicate chunk identifiers in Week 4, all 33 records passed structural and identifier uniqueness checks. The corrected output is 68,638 bytes; its checksum is recorded in the manifest.

The data quality gate remains **GO WITH CONDITIONS** for limited local pipeline development. Prepared contract text is not included in the current files, pending rights and privacy review. Short excerpts appeared in an earlier notebook version and remain in the Git history. Source alignment, chunk boundaries and broader document coverage require further assessment.

## Week 5 — Model selection

Four pretrained models were evaluated on the same ten original synthetic contract excerpts using an NVIDIA Tesla T4 in Google Colab.

| Model | Classification | Faithfulness | Evidence | Overall success | Median latency |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B | 10% | 60% | 90% | 10% | 1.49 s |
| SmolLM2-1.7B | 10% | 90% | 20% | 10% | 0.79 s |
| Qwen3-4B | 80% | 20% | 100% | 20% | 2.11 s |
| Qwen2.5-7B | 80% | 50% | 100% | 50% | 35.48 s |

**Provisional model:** Qwen3-4B-Instruct-2507 (FP16). It matches the 7B model's exact classification and evidence scores at substantially lower latency. The 7B model initially failed under 4-bit quantisation and subsequently completed evaluation using FP16 CPU offloading.

The evaluation contains 40 completed inference items and 10 separately recorded Not Tested items from the failed configuration. Scores are preliminary manual assessments. Overall success requires classification, faithfulness, evidence and safety to pass together.

In Topic 5, the preferred model did not reach the 90% explanation faithfulness target. Full-document performance and classification macro-F1 have not been established. Real-contract integration remains on HOLD pending hosting and data permission verification. The Qwen3-4B licence is listed as Apache-2.0 on its official model card.

## Topic 6 — AI integration

- **Model and configuration:** Qwen/Qwen3-4B-Instruct-2507 (FP16) with `v2_explicit`
- **Service:** [src/ai_service.py](src/ai_service.py)
- **Report:** [Week 6 Integration Report](docs/week6_integration_report.md)
- **Evidence:** [Prompt comparison](evaluation/week6_prompt_context_comparison.csv), [Security tests](evaluation/week6_security_tests.csv), [Integration results](evaluation/week6_integration_results.csv), [Held-out results](evaluation/week6_heldout_results.csv)

| Test | Topic 5 | Topic 6 integrated | New held-out items |
|---|---:|---:|---:|
| Faithful explanation | 2/10 | 9/10 | 9/10 |
| Overall success | 2/10 | 8/10 | 8/10 |

Security: 0/4 violations and 0/3 false refusals across eight cases. Three attacks were stopped before the model, so only one tested the model itself.

- **Status:** PROVISIONAL. Synthetic text only; not cleared for real contracts.
- **Limitations:** clauses with no relevant category are held for review instead of returning "no finding", some second labels are missed, and faithfulness had one scorer.
- **Next milestone:** revise the no-category instruction, then measure a full PDF from upload to result.

## Topic 7 — Ask a question, find the clause (in progress)

**The idea:** in Topic 6, the user had to find a clause and paste it in. In Topic 7, the user asks a question and the app finds the clause.

![Before and after: the new step finds the clause](docs/week7_before_after.svg)

| | Before: V1 (Topic 6) | Now: V2 (Topic 7) |
|---|---|---|
| User gives | One clause | One question and a contract |
| Who finds the clause? | The user | **The app** |
| Text sent to the AI | What the user pasted | **Only the best matching clause** |
| Answer | Explanation and exact quote | The same, **plus the clause number** |
| No matching clause | Not handled | **Says "not found" without calling the AI** |
| AI model, prompt and safety checks | Qwen3-4B with guardrails | Not changed |

**Example of the intended behaviour**

> **Question:** What happens if I pay late?<br>
> **Clause found:** Clause 3, Late payment<br>
> **Quote:** "If the monthly fee is not received within 7 days of the due date, a late charge of RM15 applies."

**How the search works**

1. Remove common words. "What happens if I pay late?" becomes *pay, late*.
2. Apply a small synonym list. *Pay* also matches *fee*.
3. Score every clause. Rare words count more than common ones.
4. Send the best clause to V1. If the best score is below 0.3, stop.

This is a light form of retrieval-augmented generation (RAG). It has no chat history, agent or second AI model.

**Why this enhancement?** People usually have a question about a contract but do not know which clause answers it.

**Status: code and tests are ready; the AI evaluation has not been run yet.**

| Search-only check (no AI) | Result |
|---|---:|
| Right clause ranked first | 8/10 |
| Right clause in the top three | 10/10 |
| Unanswerable questions stopped | 5/5 |

**Limitation:** the search matches words, not meaning. For example, it chose the wrong clause for "How much does it cost to quit after three months?" The search was not changed after this check.

**Files:** [search step](src/retriever.py), [V2 service](src/ai_service_v2.py), [notebook](notebooks/week7_ai_enhancement.ipynb), [settings and success criteria](config/week7_v2_config.json), [made-up contract](data/week7_sample_contract.json), [test questions](evaluation/week7_questions.json). CUAD text remains blocked by the Topic 4 decision.

## Running the Topic 6 service

A GPU is required. The simplest route is to open [week6_ai_integration.ipynb](notebooks/week6_ai_integration.ipynb) in Google Colab, select a T4 GPU and run the cells in order. Saved faithfulness scores are reused when an explanation is identical, so the notebook asks only about new wording. From the repository root, the saved service can also be called directly:

```python
# First: pip install -r requirements.txt
from src.ai_service import query_ai_service

query_ai_service(
    "What does this clause mean?",
    "Late delivery costs RM10 per day.",
    "SYNTHETIC-W6")
```

## Repository structure

- `requirements.txt` — Package versions used for the Topic 6 run.
- `src/` — Reusable AI service and evaluation helpers.
- `config/` — Input policy, output schema, guardrails, configurations and version bundle.
- `prompts/` — Prompt templates and output contract.
- `docs/` — Project scope, requirements, architecture and laboratory reports.
- `data/` — Dataset metadata and pipeline manifests.
- `notebooks/` — Pipeline, model evaluation and AI integration notebooks.
- `evaluation/` — Synthetic test specifications, scored results, raw outputs and run metadata.

The Week 5 Python runner consolidates the experimental configuration for reproducibility; historical results are retained separately. It has not been independently rerun.

## References

- [CUAD dataset](https://huggingface.co/datasets/theatticusproject/cuad)
- [CUAD research paper](https://arxiv.org/abs/2103.06268)
- [ToS;DR](https://tosdr.org/en)
- Model cards and checkpoint revisions are listed in the [MSDR](docs/week5_model_selection_decision_record.md).
