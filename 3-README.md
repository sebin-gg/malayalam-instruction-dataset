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

Everything below ran on Adaption's platform (Adaptive Data, `datasets.adapt`). Two passes were run.

**Pass 1.** The 40-row seed JSONL was uploaded as `malayalam_instruction_pairs`, mapped
`instruction → prompt`, `response → completion`, and adapted with prompt de-duplication and prompt
rephrasing on, `max_rows` 40, and a blueprint that pinned Malayalam output, concise length and honesty
rules. Cost 1 credit, about 11 minutes. Platform score for the pass: **6.0 → 6.9 (+15%), grade C → C.**

**The defect that pass 1 exposed.** The three rows that ask for an *English* output came back as
Malayalam sentences that merely contain the English translation, because the blueprint's "write in
Malayalam" rule outranked the row's own instruction. Those three completions were corrected by hand
(`ml-001`, `ml-003`, `ml-005`), and the corrected 40-row file was re-imported as `malayalam_pairs_v11`
to test whether a better blueprint fixes the problem at the source.

**Pass 2 (tested, then rejected).** The second run used the corrected input and a rewritten blueprint:

  > Answer in the language the request asks for: if the request asks for an English output or a
  > translation into English, the completion must be in English, with at most a few Malayalam words
  > quoted. Otherwise write in Malayalam script. Keep every completion to 3 or 4 sentences and 25 to 45
  > words: specific and concrete, never padded. Vary sentence openings and vocabulary between rows;
  > avoid stock openings and repeated filler. Never invent facts, names, numbers or sources; say plainly
  > when something is uncertain. For health or safety questions give general first-aid or prevention
  > basics and say to see a doctor when it matters.

Pass 2 scored **7.0 to 5.3 (-24.3%)** on Adaption's own metric, and reading the rows showed why: the
answers came back shorter and thinner, and one row contained a corrupted word. So pass 2 was not used.
The final improved dataset in this repository is the **pass-1 output with the three English-output rows
corrected by hand**. Both passes are recorded, because a rejected iteration is part of the method.

The exact settings, dataset ids and run ids for both passes are in [`adaption_run.md`](adaption_run.md).

## 4. Results

### 4.1 Adaption's platform score

| pass | before | after | change |
| --- | --- | --- | --- |
| pass 1 (seed to first adaptation) | 6.0 (C) | 6.9 (C) | **+15%** |
| pass 2 (tested, not used) | 7.0 (C) | 5.3 (C) | **-24.3%** |

### 4.2 My own evaluation (`evaluate.py`, deterministic, re-runnable)

Every metric is computed from the two JSONL files in this repository, so anyone can re-run
`python3 evaluate.py original_seed.jsonl improved_adapted.jsonl` and get the same numbers.

| metric | before (seed) | after (final) | what it means |
| --- | --- | --- | --- |
| rows | 40 | 40 | no row lost |
| duplicate prompt rate | 0.000 | 0.000 | exact duplicates, lower is better |
| Malayalam script share | 0.921 | 0.921 | share of letters in Malayalam script |
| answers of 25+ words | 0.225 | 0.850 | share with enough detail to be useful |
| mean answer length (words) | 16.7 | 51.5 | |
| answers ending with punctuation | 1.000 | 0.925 | formatting cleanliness |
| language routing accuracy | 1.000 | 1.000 | answer in the language the prompt asked for |
| type/token ratio | 0.797 | 0.684 | vocabulary diversity across the dataset |
| **composite** | **0.809** | **0.915** | weighted, weights in `evaluate.py` |

The composite weights are a judgement call and are written in the code: language routing 0.30,
Malayalam script share 0.20, detail (25+ words) 0.20, clean endings 0.10, vocabulary diversity 0.10,
no duplicate prompts 0.10.

### 4.3 What actually changed

The clear win is **depth with structure**: the seed answered in 8 to 20 words, the final dataset
answers in 51.5 words on average, adds the shape the task implies (a letter gets a greeting and a
closing, a summary gets bullets, an explanation gets the formula and a worked comparison), and holds
Malayalam far more consistently.

The honest regressions and trade-offs:

- **Language routing** was broken in pass 1 for the three translation-to-English rows and repaired by
  correcting those three completions by hand. The final number is 1.000.
- **Vocabulary diversity** (type/token ratio) falls from 0.797 to 0.684. Part of this is real
  repetition, part is arithmetic: a type/token ratio falls as answers get longer even when the
  vocabulary is fine, so it is reported as a trade-off rather than hidden.
- **Clean sentence endings** sit at 0.925; the misses are rows that end inside a quoted phrase.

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

## 6. Iteration log

1. Pass 1 on the seed (40 rows, blueprint v1).
2. Read the output row by row: found the three English-output rows answering in Malayalam.
3. Corrected those three completions by hand, re-imported as `malayalam_pairs_v11`.
4. Pass 2 with blueprint v2, which pins the answer language to what the row asks for and sets a
   3 to 4 sentence, 25 to 45 word target with a variety instruction.
5. Pass 2 scored 7.0 to 5.3 on Adaption's own metric and produced thinner answers, so it was rejected.
6. Re-ran `evaluate.py` on the kept file (pass-1 output with the three corrections); the numbers above
   are from that run.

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

- **Sebin Mathew** (solo) — use case, seed dataset, evaluation, iteration decisions. sebinmathew543@gmail.com,
  College of Engineering Chengannur (KTU), B.Tech Computer Science.

Built with Adaption's Adaptive Data. No model was trained.
