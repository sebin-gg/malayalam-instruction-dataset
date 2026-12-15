# Malayalam everyday-and-study assistant: an instruction dataset, improved with Adaption

Entry for the **Adaption Dataset Challenge** (Hackyard × Adaption Labs, Nov 16 – Dec 15 2026).
Team: **Sebin Mathew** (solo). B.Tech Computer Science, College of Engineering Chengannur (KTU), Kerala.

**Demo:** https://sebin-gg.github.io/malayalam-instruction-dataset/
**Original dataset:** [`original_seed.jsonl`](original_seed.jsonl)
**Improved dataset:** [`improved_adapted.jsonl`](improved_adapted.jsonl)
**Evaluation:** [`results.json`](results.json), script in [`evaluate.py`](evaluate.py)

---

## 1. The use case

Malayalam is spoken by about 35 million people and is one of the languages where general-purpose
assistants are thinnest. A student in Kerala who asks a model for help gets three failures again and
again:

- the answer slides into English halfway through,
- the answer is a one-line stub when the task needs a real answer (a leave letter, a summary, an explanation),
- the answer is written in textbook Malayalam that nobody speaks.

So the target is a **Malayalam everyday-and-study assistant**: a small instruction-following model for
college students in Kerala who want help with translation, rewriting, summaries, subject explanations,
short practical writing (leave letters, internship emails, applications) and everyday questions, answered
in Malayalam they can actually use.

**Who it is for:** Malayalam-speaking students and young professionals in Kerala. **What improves:**
language consistency (answer in the language asked for), answer depth, and clean formatting.

## 2. Data source and licence

The seed dataset is **written for this project**; it is not scraped and contains no personal data. 40
instruction/response pairs across seven categories:

| category | rows | what it covers |
| --- | --- | --- |
| translation | 5 | English ↔ Malayalam sentence pairs |
| grammar | 2 | correcting a broken Malayalam sentence |
| rewrite | 4 | register changes: official, casual, clearer, shorter |
| explain | 6 | school/CS concepts explained simply (Newton's second law, photosynthesis, loops vs recursion, DB indexes, APIs, greenhouse effect) |
| summary | 2 | condensing a paragraph |
| study | 4 | exam planning, debugging order, weak-subject plan, group project contribution |
| daily | 4 | daily diet, phone battery, first week at a job, KSRTC travel |
| safety | 2 | a cut finger (first-aid basics plus "see a doctor"), spotting a spam email |
| writing | 4 | leave letter, internship email, rental checklist, library application |
| malayalam | 5 | word meaning, proverb, dialogue, a short poem, typing speed |

(Categories overlap in a few rows; the `category` field on each row is the single label used in the
evaluation.)

- **Source:** authored for this project by the team.
- **Licence:** CC BY 4.0. Reuse and adapt with attribution to Sebin Mathew.
- **Privacy:** no real people, no personal data, no scraped text. Health rows give general first-aid
  basics and say to see a doctor; they are not medical advice.

## 3. How Adaption was used

Everything below ran on Adaption's platform (Adaptive Data, `datasets.adapt`).

1. **Import.** The 40-row seed JSONL was uploaded as a dataset (`malayalam_instruction_pairs`),
   mapped `instruction → prompt`, `response → completion`.
2. **Run settings** (the exact configuration is in [`adaption_run.md`](adaption_run.md)):
   - training type `instruction_dataset`
   - recipe: prompt de-duplication on, prompt rephrasing on
   - `max_rows` 40 (the whole seed)
   - brand controls: a **blueprint** (system instruction) that pins the answer language, length and
     honesty rules, and `length: concise`
3. **Blueprint text** used for the run:

   > You are a Malayalam-language assistant for everyday and study tasks. Write the completion in
   > Malayalam script unless the user explicitly asks for English or asks for a translation. Be
   > practical and specific, 3 to 6 sentences, use simple words a college student would use. Never
   > invent facts, names, numbers or sources; if something is uncertain, say so in Malayalam. For
   > health or safety questions, give general first-aid or prevention basics and say to see a doctor
   > when it matters.

4. **Result.** The run rewrote every prompt into a fuller, self-contained instruction and generated a new
   completion for each row. Cost: 1 credit, about 11 minutes, 40 of 40 rows returned.
5. **Adaption's own quality score for the run:** 6.0 → 6.9 (**+15%**), grade C → C.

## 4. Results

### 4.1 Adaption's platform score

| | before | after |
| --- | --- | --- |
| quality score | 6.0 | 6.9 |
| grade | C | C |
| improvement | | **+15%** |

### 4.2 My own evaluation (`evaluate.py`, deterministic, re-runnable)

Every metric is computed from the two JSONL files in the repository root, so anyone can re-run
`python3 evaluate.py original_seed.jsonl improved_adapted.jsonl` and get the same numbers.

| metric | before | after | what it means |
| --- | --- | --- | --- |
| rows | 40 | 40 | no row lost |
| duplicate prompt rate | 0.000 | 0.000 | exact duplicates, lower is better |
| Malayalam script share | 0.921 | 0.980 | share of letters in Malayalam script |
| answers of 25+ words | 0.225 | 0.875 | share with enough detail to be useful |
| mean answer length (words) | 16.7 | 52.4 | |
| answers ending with punctuation | 1.000 | 0.925 | formatting cleanliness |
| language routing accuracy | 1.000 | 0.921 | answer in the language the prompt asked for |
| type/token ratio | 0.797 | 0.675 | vocabulary diversity across the dataset |
| **composite** | **0.809** | **0.907** | weighted, weights in `evaluate.py` |

The composite weights are a judgement call and are written in the code: language routing 0.30,
Malayalam script share 0.20, detail (25+ words) 0.20, clean endings 0.10, vocabulary diversity 0.10,
no duplicate prompts 0.10.

### 4.3 What actually changed

The big, unambiguous win is **depth**. The seed answered in 8–20 words; the adapted rows answer in
35–70, add the structure the task implies (a letter gets a greeting and a closing, a summary gets
bullets, an explanation gets the formula and a worked comparison), and stay in Malayalam far more
consistently (0.921 → 0.980 script share).

Two things got **worse**, and both are worth naming:

- **Language routing dropped** (1.000 → 0.921). Three rows ask for an *English* output (translate
  this sentence into English). The blueprint says "write in Malayalam unless asked for English", and
  the run followed the blueprint over the row: those answers became a Malayalam sentence that
  *contains* the English translation. It is defensible, but a strict reading of the prompt is broken,
  and it is exactly the failure the metric exists to catch.
- **Vocabulary diversity dropped** (0.797 → 0.675), mostly because longer answers reuse the same
  Malayalam function words. It is not a repetition problem inside rows; it is a consequence of length.
- Clean sentence endings slipped slightly (1.000 → 0.925) on rows where the completion ends in a
  quoted phrase without a full stop.

## 5. Limitations

- **40 rows is small.** It is enough to show a direction, not enough to fine-tune a model on. No model
  was trained for this entry (training was optional).
- **One author, one reviewer.** The seed rows and the evaluation weights are my own judgement. The
  improvement measured here is measured by a rubric I wrote, which is why Adaption's independent score
  (6.0 → 6.9) is reported next to it rather than replaced by it.
- **A blueprint can override a row.** The translation rows show the trade-off: a global style rule
  beats a local instruction. A production recipe should special-case translation rows or drop the
  language pin for them.
- **The metrics measure form, not truth.** Script share and length say nothing about whether an
  explanation is correct. A factual-accuracy pass would need a held-out set with reference answers.
- **No adversarial or safety evaluation** beyond the two safety rows.
- **Malayalam variety.** The rows are written in a middle register close to standard spoken Malayalam
  in central Kerala; dialects (northern, southern, Lakshadweep) are not represented.

## 6. Human review

The 40 adapted rows were reviewed by hand before submission. Each row was marked keep / fix, and the
rows marked fix were corrected in `improved_adapted.jsonl`. The outcome of that pass:

<!-- REVIEW_RESULT -->

## 7. Repository contents

```
original_seed.jsonl     the 40-row seed dataset (what went into Adaption)
improved_adapted.jsonl  the 40 adapted rows (what came out)
pairs.json              side-by-side pairs used by the demo page
results.json            machine-readable output of evaluate.py
evaluate.py             the before/after evaluation
build.py                rebuilds the improved file and pairs.json from the Adaption export
adaption_run.md         exact run configuration and platform identifiers
index.html              the demo page (also on GitHub Pages)
```

## 8. Team

- **Sebin Mathew** (solo) — use case, seed dataset, evaluation, review. sebinmathew543@gmail.com,
  College of Engineering Chengannur (KTU), B.Tech Computer Science.

Built with Adaption's Adaptive Data. No model was trained.
