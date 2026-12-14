# Does Codex Persistent always use more reasoning tokens?

[简体中文](README.zh-CN.md) · [Per-problem counts](results/paired.csv) · [Methods](docs/methods.md) · [All observations](data/observations.csv)

**It depends on which Max you compare it with.** On the same 17 math problems, our Persistent-style requests used more reasoning tokens than plain Max **17 times out of 17**. When Max received the same persistent instructions, time budget and tools, Persistent used **fewer tokens on 13 problems and more on 4**.

We collected these results through a **third-party API provider** on December 13–14, 2026, requesting `gpt-6.3-astra`. We compared three simplified request configurations, not three independently verified backend modes. This is a small community experiment, not an official benchmark.

| Request | What we sent | Reasoning tokens across 17 problems | Correct |
|:--|:--|--:|--:|
| **M** · Plain Max | Max without the persistent setup | 8,137 | 17/17 |
| **C** · Matched Max | Max with the same persistent setup as P | 12,238 | 17/17 |
| **P** · Persistent | A request modeled on the desktop Persistent configuration | 11,811 | 17/17 |

![Persistent minus matched Max, in reasoning tokens. Positive differences: A3 +173, D3 +12, F1 +8 and F2 +651. Thirteen negative differences. C3 is missing.](results/deltas.svg)

**Fewer tokens on 13 problems does not mean a large overall saving.** P used just 427 fewer reasoning tokens than C in total (3.5%). On the intermediate walk problem alone, P used 651 more. These counts are not prices, elapsed time or total output tokens.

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

The first command rebuilds the tables and charts in memory and checks them against the published files. The second recomputes the 18 numeric answers and four box-order optima. Neither command sends requests, needs a key or installs anything. For six regression tests, run `python -m unittest`. Use `python analyze.py --write` only to update the generated files in `results/`.

- [Original math and optimization prompts](data/tasks.json) and [answer key](data/answers.json)
- [Sanitized observations](data/observations.csv): 114 attempts, including follow-ups, repeated prompts and one missing response. **Not 114 independent problems.**
- [Machine-readable results](results/summary.json), including the candidate-answer and tool-feedback experiments
- [Study design, data dictionary, limitations and replication guide](docs/methods.md)

For a replication, please report both baselines, prompt-level counts, correctness, missing responses and repeat variability. Share only sanitized numbers, not API logs or account details.
