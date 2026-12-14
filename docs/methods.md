# Methods and replication notes

[Overview](../README.md) · [简体中文](methods.zh-CN.md) · [Paired counts](../results/paired.csv) · [Full summary](../results/summary.json)

## What was measured

One third-party API provider, one requested model identifier (`gpt-6.3-astra`), December 13–14, 2026. The outcome is the number of **reasoning tokens reported in the response**. We did not measure the underlying computation or inspect private reasoning. The reported count is a component of output usage, not a separate amount to add to output usage.

The question specified before collection was whether the increase in reasoning tokens from low to high constraint was larger for P than for either control. The 13/17 count on the front page is a **descriptive follow-up**, not a pre-registered significance test. The design was fixed locally, not publicly registered.

| Arm | `reasoning.effort` sent | Persistent instructions, time context, 24 h budget cue and local clock tools | Mode marked in request metadata |
|:--|:--|:--|:--|
| M | `max` | No | Max |
| C | `max` | Yes | Persistent |
| P | `disabled` | Yes | Persistent |

These are observations about the requests we constructed, **not a recipe for enabling an API feature**. The literal `disabled` field in P does not mean the recorded reasoning count was zero. It does not identify an upstream effort setting. In particular:

- **P versus M** compares entire request configurations. Several things changed at once.
- **P versus C** changes only the effort field in the initial matched request. Both have the same persistent metadata, instructions and time cue. Both could receive special handling. C is not guaranteed to disable a hidden mechanism.
- We used simplified requests modeled on a desktop client, with local clock definitions rather than a hosted clock. This was neither a direct test of a first-party API nor a full desktop session. The time cue was not a requirement to keep working for 24 hours. These short tasks cannot establish long-run behavior.

## Problems and scoring

The [task list](../data/tasks.json) gives the user-facing problem texts in their original languages, in planned block order. For each task, the three arms received the same problem and output cap in fresh contexts. Arms ran sequentially within a block; up to two blocks ran concurrently. Each of the six possible orders appeared once at each difficulty level. Levels were assigned by problem structure **before** looking at token counts. Wording, language and constraint changes are not separately controlled.

| Family | Basic (1) | Intermediate (2) | High constraint (3) |
|:--|:--|:--|:--|
| A · Polygon colors (JA) | Proper 3-coloring of an 18-cycle | Six of each color | Quotient by rotations, reflections and color permutations |
| B · Pairings (JA) | Pair 12 labeled vertices | Exactly two polygon sides | Quotient by rotations and reflections |
| C · Grid trees (JA) | 2 × 3 spanning trees | 3 × 4, one of two edges | 4 × 4, extra central-square condition |
| D · Permutations (EN) | Derangements of nine | One 2-cycle | Four excedances and odd parity |
| E · Necklaces (EN) | Eight beads of each color | No run of three | Primitive, up to dihedral symmetry and color swap |
| F · Walks (EN) | Nonnegative 22-step returns | Height ≤ 4 and five peaks | Three returns and area divisible by seven |

No tools were executed on these math problems. A numeric answer was compared to an [answer key](../data/answers.json); a correct number is not proof of a correct derivation. The recorded output length **excluding reasoning** was the same across the three arms for each of the 17 matched problems. This does not control input length. The [offline checker](../check_answers.py) uses enumeration, symmetry reduction and dynamic programming without loading any model output as an answer key.

## Two denominators and one missing observation

C3 in P produced no HTTP response at the client. Its cause and billing are unknown. We paused, did not retry it, and finished only the outstanding planned cases. This lengthened the interval between arms in the affected blocks, including the third A3 run. The P value is blank in both data tables. The M and C observations for C3 remain available.

- **17 matched problems:** all three counts were available. All three arms returned the right integer on each. The difference columns are P minus the indicated control. The pooled change versus C is `(11811 − 12238) / 12238 = −3.49%`, not an average of per-task percentage changes.
- **Five complete families:** for comparing levels we removed the entire grid family from all three arms. This leaves A, B, D, E and F, with 15 problems per arm. We did not discard C1 and C2 in the 17-problem analysis.

## Planned growth comparison

For each arm and family, compute `G = (high + 1) / (basic + 1)` from reasoning tokens. The offset allows zero counts. Give every complete family the same weight and take the geometric mean of G. **Do not divide the arithmetic means in the README.** Growth was 26.24× for M, 11.44× for C and 17.26× for P. Counts strictly increased over both steps in 5/5, 4/5 and 5/5 families respectively.

| Growth contrast | Geometric mean of paired ratios | Families with faster P growth | Two-sided sign test | Holm-adjusted p |
|:--|--:|--:|--:|--:|
| P / M | 0.658× | 0/5 | 0.0625 | 0.125 |
| P / C | 1.509× | 3/5 | 1.0000 | 1.000 |

The unit here is a family, not a request. With five non-tied families even perfect agreement gives a minimum two-sided p of 0.0625 before adjustment. This cannot establish a difference or equivalence. The families were hand-picked, so the p-values should not be generalized to users or workloads.

**Missing-data sensitivity.** If the missing reasoning count were between zero and the requested output cap (6,144), the six-family P/C growth ratio would be between **0.437× and 1.871×**. The direction could reverse. P/M would be between 0.160× and 0.684×. These are conditional bounds, not estimates or an assumption that the backend enforced the cap. Neither endpoint was used as an observation.

## Additional probes, not new independent families

1. **Same prompt, three times.** A3 returned 203 every time. M used 1,419 / 1,348 / 1,042; C used 1,940 / 2,014 / 2,204; P used 2,113 / 1,898 / 1,813. Only the first run enters the main comparison. The sign of P minus C changed on this very same problem.
2. **True and false candidates.** A2, B2, E2 and F2 each received two variants differing only in the proposed number. Every arm corrected all four wrong candidates and kept all four right ones. Wrong candidates drew more reasoning tokens than right ones in 3/4 pairs for M, 2/4 for C and 4/4 for P. Checking an external suggestion is not the same as catching one's own error.
3. **Tool feedback.** For two box-order problems (G, H), the first proposal was shared between two branches within each arm. L used the stated rules. R added `z ≤ 2`, then `y ≤ 1` for G, and `y ≥ 3`, then `z ≥ 2` for H. The optional checker reported acceptance or one violation, never the optimum, with up to four checks per branch. Each arm found both optima in both branches. All arms revised after rejection. This does not distinguish P. Per-path counts include the common first call; the ledger counts it only once.

## Data dictionary and scope

| File | Contents |
|:--|:--|
| [tasks.json](../data/tasks.json) | 30 blocks. `task` identifies the variant; `base` refers to its underlying problem. `order` is the within-block arm order. `max_output_tokens` is the requested cap. `A3b` and `A3c` are repeats; `T`/`W` indicate a true/wrong candidate. |
| [observations.csv](../data/observations.csv) | One row per attempt, sorted by task rather than time. Unique key: `task, arm, branch, step`. `root` is step 0. `L` and `R` are continuations. `value` is an integer answer, three proposed quantities (`check`) or four final integers (`answer`). Missing fields are blank. `other_output_tokens` is output minus reasoning. |
| [paired.csv](../results/paired.csv) | All 18 main problems with the two signed differences. Empty cells are unknown. |
| [summary.json](../results/summary.json) | Results computed by [analyze.py](../analyze.py). The 114 attempts consist of 54 main attempts, 6 repeat attempts, 24 candidate checks and 30 feedback calls. There were 113 responses, reporting 68,034 reasoning tokens in all. |

The release intentionally omits raw requests, private client instructions, endpoint information, identifiers, timestamps, account data and original response logs. It supports **recalculation from sanitized observations**, not an exact network replay or independent verification of the provider's accounting.

For an independent experiment, use the task texts, run multiple counterbalanced trials per arm, disclose what changed between configurations, and record both token categories and correctness. Fix your missing-data rule in advance. Keep each family together when analyzing uncertainty. If your service does not support comparable configurations, label the difference rather than treating the results as interchangeable.
