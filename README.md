# Does Codex Persistent always use more reasoning tokens?

[简体中文](README.zh-CN.md) · [Per-problem counts](results/paired.csv) · [Candidate comparison](results/candidate_summary.csv) · [Rechecks](results/rechecks.csv) · [Methods](docs/methods.md) · [All observations](data/observations.csv)

**It depends on which Max you compare it with.** On the same 17 math problems, our Persistent-style requests used more reasoning tokens than plain Max **17 times out of 17**. When Max received the same persistent instructions, time budget and tools, Persistent used **fewer tokens on 13 problems and more on 4**.

We collected these results through a **third-party API provider** on December 13–14, 2026, requesting `gpt-6.3-astra`. We compared three simplified request configurations, not three independently verified backend modes. This is a small community experiment, not an official benchmark.

| Request | What we sent | Reasoning tokens across 17 problems | Correct |
|:--|:--|--:|--:|
| **M** · Plain Max | Max without the persistent setup | 8,137 | 17/17 |
| **C** · Matched Max | Max with the same persistent setup as P | 12,238 | 17/17 |
| **P** · Persistent | A request modeled on the desktop Persistent configuration | 11,811 | 17/17 |

![Persistent minus matched Max, in reasoning tokens. Positive differences: A3 +173, D3 +12, F1 +8 and F2 +651. Thirteen negative differences. C3 is missing.](results/deltas.svg)

**Fewer tokens on 13 problems does not mean a large overall saving.** P used just 427 fewer reasoning tokens than C in total (3.5%). On the intermediate walk problem alone, P used 651 more. These counts are not prices, elapsed time or total output tokens.

## Correct vs wrong candidate answers

**Only Persistent used more reasoning tokens on the wrong candidate in all four pairs. Plain Max had the largest equal-weight increase.** Each problem came with either a correct or an incorrect proposed answer. Only the proposed number changed. Both versions explicitly asked for independent verification.

| Configuration | More tokens when wrong | Equal-weight change |
|:--|--:|--:|
| Plain Max (M) | 3/4 | +29.2% |
| Matched Max (C) | 2/4 | −2.0% |
| **Persistent (P)** | **4/4** | **+19.8%** |

Matched Max used the same persistent setup as P. The **+19.8%** gives each question equal weight using a geometric mean. Adding up the tokens before comparing gives a different number for P: 3,246 → 4,012, or **+23.6%**.

All three arms corrected all four wrong candidates and kept all four correct ones. The fraction measures **how often reasoning usage increased**, not accuracy. Each variant was tested once. We cannot infer the number of internal checks or a reliable advantage from four pairs.

[Per-problem data](results/candidates.csv) · [Three-arm summary](results/candidate_summary.csv) · [Formula and uncertainty](docs/methods.md#equal-weight-calculation)

## What happened when a check failed?

**After all four rejections, Persistent revised its proposal and called the checker again without being asked to retry.** Once a proposal passed, it returned a final answer instead of requesting another check. The evidence here is the sequence of actions, not just the token count.

We gave the model two box-order problems and an optional checker. For each problem we took the **same first proposal** down two paths. In one it passed immediately; in the other the checker exposed one extra constraint at a time. The checker never supplied the solution. Each path allowed up to four checks.

| Across both problems | Checks: immediate pass → extra constraints | Revised and rechecked after rejection | Reasoning tokens by path |
|:--|:--:|:--:|--:|
| Plain Max | 2 → 6 | 4/4 | 479 → 836 |
| Matched Max | 2 → 6 | 4/4 | 725 → 1,216 |
| **Persistent** | **2 → 6** | **4/4** | **603 → 1,039** |

For example, on G, Persistent proposed `(3, 0, 4)`. Told only that `z ≤ 2`, it tried `(1, 5, 2)`. Told that `y ≤ 1`, it tried `(8, 0, 2)`, passed and returned the minimum cost of **74**. Both Max controls did the same. This shows a response to external feedback, **not** an ability unique to Persistent or proof that it can spot an error without feedback. The increase includes extra calls; the four rejections came from just two problems.

[Check-by-check evidence](docs/methods.md#following-a-rejection) · [All 12 paths](results/rechecks.csv)

## What changed as the problems got harder?

We tested six families of counting problems, each with three levels of constraints. One request for a grid problem returned no response. We kept its row empty, not zero. The comparison above includes every complete triplet. The means below use only the **five families with all three levels** (15 problems) so each row covers the same families.

| Mean reasoning tokens per problem | Plain Max (M) | Matched Max (C) | Persistent (P) |
|:--|--:|--:|--:|
| Basic | 31.0 | 122.4 | 64.4 |
| Intermediate | 343.8 | 656.6 | 716.4 |
| High constraint | 1,121.4 | 1,464.2 | 1,400.8 |

Relative to matched Max, Persistent used **47.4% fewer** tokens at the basic level and **4.3% fewer** at the highest level. The average increase from the first to the last level was nearly identical: **+1,336.4** for P and **+1,341.8** for C. The larger percentage increase for P largely reflects its lower starting point.

**The counts varied with the task in all three configurations.** They do not establish an automatic switch between effort levels, a higher compute ceiling or a quality advantage. Most prompts were run just once per configuration. For the one we ran three times, P used more than C on the first run and less on both repeats. The [planned family comparisons](docs/methods.md) were inconclusive.

## Reproduce the analysis offline

From the repository root, with Python 3.10+ and only the standard library:

```sh
python analyze.py
python check_answers.py
```

The first command rebuilds the tables and charts in memory and checks them against the published files. The second recomputes the 18 numeric answers and four box-order optima. Neither command sends requests, needs a key or installs anything. For 11 regression tests, run `python -m unittest`. Use `python analyze.py --write` only to update the generated files in `results/`.

- [Original math and optimization prompts](data/tasks.json) and [answer key](data/answers.json)
- [Sanitized observations](data/observations.csv): 114 attempts, including follow-ups, repeated prompts and one missing response. **Not 114 independent problems.**
- [Machine-readable results](results/summary.json), including the candidate-answer and tool-feedback experiments
- [Study design, data dictionary, limitations and replication guide](docs/methods.md)

For a replication, please report both baselines, prompt-level counts, correctness, missing responses and repeat variability. Share only sanitized numbers, not API logs or account details.
