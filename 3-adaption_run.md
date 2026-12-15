# Adaption run record

Platform: Adaption (adaptionlabs.ai), Adaptive Data. Account: sebinmathew543@gmail.com.
Run on 15 December 2026, via the Adaption Python SDK (`adaption` 0.21.0) and the platform UI.

## Source dataset (the seed, imported)

- name: `malayalam_instruction_pairs`
- dataset id: `f3be9a6f-1bb9-463a-b221-ac4ea03f204b`
- rows: 40, uploaded as JSONL, `instruction -> prompt`, `response -> completion`

## Adapt run

- adapted dataset id: `c8ec3aac-034a-460d-a60f-eb172dd4bdd0`
- run id: `dataset-c8ec3aac-034a-460d-a60f-eb172dd4bdd0-1797351821338`
- training type: `instruction_dataset`
- column mapping: prompt = `instruction`, completion = `response`
- recipes: `prompt_deduplication: true`, `prompt_rephrase: true`, `reasoning_traces: false`
- job: `max_rows: 40`, idempotency key `sebin-adaption-ds-1`
- brand controls: `length: concise`, blueprint (text in README section 3)
- estimate: 11 minutes, 1 credit. Actual: completed with 40 of 40 rows, 1 credit used.
- platform quality score for the run: before 6.0 / grade C, after 6.9 / grade C, improvement 15%

## Download

`client.datasets.download(<adapted dataset id>, file_format="jsonl")` -> `improved_raw.jsonl`
(with `instruction`, `response`, `enhanced_prompt`, `enhanced_completion` per row).

`build.py` turns that export into `data/improved_adapted.jsonl` and `data/pairs.json`, carrying the
category from the source row so the evaluation can break results down.

## What was not used

- No AutoScientist training (optional for the challenge).
- No translation or localization expansion, no preference pairs.
- No paid credits: the run used free credits already on the account.
