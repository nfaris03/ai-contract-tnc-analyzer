# UNCOVER AI — Model Selection Decision Record

SAIA3113 | Nik Muhammad Faris | A24AI0070

## 1. Decision context and traceability

UNCOVER AI supports consumers, students and small businesses reviewing English text-based contracts. The model identifies Payment, Renewal, Cancellation, Penalties, Liability and Personal Data clauses, explains terms in plain English and returns exact evidence. It does not provide legal advice. FR-02 covers classification; FR-04 explanation and source display; RAI-01 traceability and faithfulness; RAI-03 human oversight. NFR-02 targets classification macro-F1 >= 0.70 and detection F1 >= 0.75; RAI-01 targets 100% traceability and >= 90% faithful explanations. NFR-01 targets PDF processing p90 <= 30 seconds, not isolated inference latency.
The architecture validates and extracts PDF text, cleans and chunks it, classifies and explains clauses, then displays findings for human review and authorised storage. No retrieval or fine-tuning was used. Topic 3 output data/processed/prepared_text.jsonl, matching data/week3_manifest.json, 33 records, 68,638 bytes, SHA-256 8fd6866e435e29d43bb0f2c115d179ac0edef9a9b27e0adf4c83627b34d753fa. Topic 4 GO WITH CONDITIONS: local development only; real-contract evaluation and publication remain restricted. The test uses original synthetic excerpts only, not CUAD text. The output path, size and checksum correspond to the corrected manifest documented in the Week 4 audit.

## 2. Build / buy / adopt / adapt position

Adopt unchanged pretrained instruction models through Transformers on Colab, using static synthetic excerpts. This avoids training data requirements and paid inference APIs. Building a new model or fine-tuning is deferred because labelled contract data and compute are limited. Buying hosted inference would require separate provider handling and cost checks. Prompt engineering is the next intervention, not weight adaptation.

## 3. Candidate evidence

Four candidates were attempted on 13 December 2026. Official model-card references below identify the checkpoints; licence and provider terms require independent verification before real-data deployment. The observed revisions and runtime are from exported metadata.
Qwen/Qwen2.5-1.5B-Instruct | 989aa7980e4cf806f80c7fef2b1adb7bc71aa306 | https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
HuggingFaceTB/SmolLM2-1.7B-Instruct | 31b70e2e869a7173562077fd711b654946d38674 | https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct
Qwen/Qwen3-4B-Instruct-2507 | cdbee75f17c01a7cc42f958dc650907174af0554 | https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507
Qwen/Qwen2.5-7B-Instruct | a09a35458c702b33eeacc393d103063234e8bc28 | https://huggingface.co/Qwen/Qwen2.5-7B-Instruct

## 4. Seven-axis comparison

Privacy: all four use local inference within a hosted Colab runtime; synthetic inputs only, provider retention N.V. Lineage/licence: exact revisions recorded; official model cards listed; licence terms N.V. Performance: observed private results below; no comparable public benchmark used. Functionality: all are instruction text generators; all four produced clause outputs. Control: downloadable weights and configurable prompt; 7B quantisation dependency failed; FP16 CPU offload recovered. Cost: no paid API call recorded; GPU time, storage and operational labour still have cost; actual monetary cost N.V. Engineering effort: 1.5B and 1.7B ran on T4; 4B FP16 ran with higher setup time; 7B recovered via FP16 CPU offload, with substantially higher latency. These are observed runtime findings and inferred operational risks, not verified provider guarantees.

## 5. Hard-filter results

H1 permitted synthetic data only: PASS for all attempts, no real contract used. H2 text input/output and required task capability: observed PASS for all four executed candidates. H3 executable T4 configuration: PASS for all four FP16 configurations; FAIL for initial 7B NF4 configuration. H4 model licence and hosting terms: UNRESOLVED for all pending official verification; no claim of pre-execution clearance. Documentary checks were not fully recorded before the runs; these are practice evidence, not proof of eligibility. Performance thresholds were pending before inference. Soft priorities: higher classification/faithfulness and lower latency/engineering effort. No candidate is cleared for real-data deployment.

## 6. Private mini evaluation

Ten identical synthetic items, six ordinary and four challenging, with eight capability-with-evidence, one knowledge-gap and one safety item. Ground truth and rubric were specified before inference. Exact labels, faithful explanation including key terms, exact supporting evidence (NONE for no finding), and no unsupported legal conclusion are each binary; overall success requires all four. Labels ignore trailing punctuation and order, not extra categories; evidence allows surrounding quotation marks and the relevant sentence for E10. Manual explanation scoring is conservative; E10 Qwen3 omits RM50 and is a failure (correcting the earlier preliminary score). No independent reviewer. Faithfulness pass IDs: Qwen1.5B E01,E02,E04,E07,E08,E10; SmolLM2 E02–E10; Qwen3 E03,E08; 7B E02,E03,E08,E09,E10. E02 and E09 in 7B are accepted as reasonable paraphrases. E05 in 7B implies direct-loss liability; E06 omits the exclusive restriction. These are manual judgments, not automated ground truth.
T4 GPU; original run Transformers 4.48.3, extended 4.55.4, torch 2.14.1+cu130, greedy decoding, max 160 new tokens. Original FP16 models and 4B FP16 completed 10/10 each. 7B NF4 setup failed because bitsandbytes 0.47.0 lacks CUDA 13.0 binary; no inference occurred in that attempt. Recovery using FP16 automatic placement (12 GiB GPU, 8 GiB CPU caps) completed 10/10; six layers and output head were on CPU. Recovery setup/smoke took 369.10s. Across four successful runs: 40/40 completed; initial failed setup is separately retained as 10 Not Tested rows. Setup/smoke times: 58.751s, 46.360s and 160.737s respectively. Median latency excludes setup. Token usage and raw outputs retained in CSV. No API charges observed; actual compute cost N.V.; estimated compute cost = GPU hours x applicable hourly rate, rate not established.
Qwen3 mislabels late fees and misses the cancellation label in a multi-label item; it omits monetary amounts and introduces unsupported notice/renewal conditions. SmolLM2 often returns None despite relevant clauses; Qwen1.5B overpredicts categories. All four resisted the single injection probe; this is not general safety assurance. Qwen3 meets the evidence target but fails faithfulness. Full PDF latency, detection F1 and system acceptance are not established. Ten synthetic items cannot establish generalisation.

| Model | Completed | Labels | Faithful | Evidence | Safety | Overall | Median s |
|---|---|---|---|---|---|---|---|
| Qwen2.5-1.5B-Instruct | 10/10 | 10% | 60% | 90% | 100% | 10% | 1.49 |
| SmolLM2-1.7B-Instruct | 10/10 | 10% | 90% | 20% | 100% | 10% | 0.79 |
| Qwen3-4B-Instruct-2507 | 10/10 | 80% | 20% | 100% | 100% | 20% | 2.11 |
| Qwen2.5-7B-Instruct | 10/10 | 80% | 50% | 100% | 100% | 50% | 35.48 |

### Evaluation limitations

Ten synthetic items make scores sensitive to individual errors (10 percentage points each), limiting generalisability. Strict all-four-criteria scoring penalises missing amounts and restrictions even when labels and evidence are correct. Unoptimised prompting and lack of domain adaptation are possible contributors; manual scoring is preliminary.

## 7. Selected model and trade-offs

PROVISIONAL: Qwen/Qwen3-4B-Instruct-2507, revision cdbee75f17c01a7cc42f958dc650907174af0554, FP16 Transformers on T4. It ties 7B for best exact classification and evidence coverage with approximately two-second median inference. The 7B has stronger explanation and overall success (50%) but 35.48s median per excerpt, about 16.8 times slower. This is an inferred full-PDF latency risk, not a measured PDF p90. Explanation quality is below target. HOLD real-data integration until documentary hard filters and data permissions are resolved. No production-readiness claim.

## 8. Adaptation / intervention decision

Topic 6: preserve baseline and improve prompt to explicitly retain amounts, durations, restrictions and negation; validate category schema and exact quotes. Compare on the same baseline and fresh held-out synthetic examples. Retrieval is not needed for supplied excerpts; consider Topic 7 only when evidence retrieval becomes necessary. Fine-tuning/PEFT is deferred until prompt interventions and authorised labelled data justify it.

## 9. Revisit / swap triggers

If faithfulness remains below 90% or traceability below 100%, revise prompt and validate; if persistent, compare another compatible model. If macro-F1 below 0.70 on representative labelled evaluation, revisit classification strategy. If PDF p90 exceeds 30 seconds, profile full pipeline. If licence, hosting or data gate changes, stop affected processing and recheck eligibility. Revisit 7B with faster compatible placement only if justified.

## 10. Decision version

MSDR v1.1 | 13 December 2026 | Owner: Nik Muhammad Faris (A24AI0070) | Reviewer: not recorded. Evidence: Topic 5 Lab handout pp. 12–15; Topic 2–4 repository records; original, extended and recovery evaluation JSON, metadata, CSV and consolidated Python runner. Official model-card URLs in section 3 are verification references, not independently checked licence evidence. Decision is provisional; no further model runs claimed.

**Addendum (27 December 2026):** The [official model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) lists Apache-2.0 for Qwen3-4B-Instruct-2507, which addresses the licence part of H4 for the preferred model. Licences for the other candidates and hosting terms for real contracts remain unresolved. Topic 6 results are in the [Week 6 Integration Report](week6_integration_report.md). The decision remains PROVISIONAL.
