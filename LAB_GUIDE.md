# UNCOVER AI — Repository Documentation Index

## Laboratory records

| Topic | Documentation |
|---|---|
| 1 — Project scope | [Scope](docs/week1_project_scope.md), [Observation sheet](docs/week1_observation_sheet.md), [System map](docs/week1_system_map.md) |
| 2 — Requirements and design | [Requirements](docs/week2_requirements.md), [Evaluation criteria](docs/week2_evaluation_criteria.md), [Architecture](docs/week2_architecture_v1.md) ([PNG](docs/week2_architecture_v1.png)), [Decisions](docs/week2_architecture_decisions.md) |
| 3 — Data engineering | [Inventory](docs/week3_data_inventory.md), [Pipeline decisions](docs/week3_pipeline_decisions.md), [Pipeline diagram](docs/week3_pipeline_diagram.svg), [Notebook](notebooks/week3_pipeline.ipynb), [Executed notebook](notebooks/week3_pipeline_executed.ipynb), [Manifest](data/week3_manifest.json) |
| 4 — Data quality | [Data quality and bias report](docs/week4_data_quality_report.md) |
| 5 — Model selection | [MSDR](docs/week5_model_selection_decision_record.md), [Test specification](evaluation/week5_private_eval.json), [Scored results](evaluation/week5_evaluation_results.csv), [Runner](notebooks/week5_model_selection.py) |
| 6 — AI integration | [Report](docs/week6_integration_report.md), [Service](src/ai_service.py), [Notebook](notebooks/week6_ai_integration.ipynb), [Prompt comparison](evaluation/week6_prompt_context_comparison.csv), [Security tests](evaluation/week6_security_tests.csv), [Integration results](evaluation/week6_integration_results.csv), [Bundle](config/integration_bundle_v1.json) |
| 7 — Light retrieval (in progress) | [Service V2](src/ai_service_v2.py), [Search step](src/retriever.py), [Notebook](notebooks/week7_ai_enhancement.ipynb), [Settings](config/week7_v2_config.json), [Sample contract](data/week7_sample_contract.json), [Questions](evaluation/week7_questions.json). Model evaluation not yet run |

## Evidence and limitations

The Week 3 pipeline manifest records historical execution; the corrected Week 4 manifest describes the 33-record output with unique identifiers. Original contract text and prepared excerpts are not included in the current files, pending rights and privacy review. Short excerpts appeared in an earlier notebook version and remain in the Git history.

Week 5 contains synthetic evaluation evidence for four models. The consolidated runner has not been independently rerun. The preferred model remains provisional, and real-contract integration is on HOLD.

Week 6 contains a reusable AI service tested on synthetic excerpts only: 30 configuration runs, 8 security cases, 10 repeated Topic 5 items and 10 new held-out items. Its status is PROVISIONAL.

The [scope extension](docs/uncover_ai_scope_extension.md) documents proposed application features. Outstanding technical work includes source-boundary validation, broader dataset coverage, recognition of clauses with no relevant category, and full-PDF evaluation. Individual reflections have not been verified as complete.
