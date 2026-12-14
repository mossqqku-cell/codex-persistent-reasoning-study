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

## Following a rejection

When the model called `check_plan`, the experiment returned only the tool result and let the model decide what to do next. There was no appended request to try again and no forced tool call. The tool was described as optional, and the prompt did warn that extra constraints might exist. We count a **revised recheck** only when the next response is another tool call with a different quantity triple. A final answer or an identical resubmission would not count. The observations did not require inferring private reasoning.

Here is the entire G trajectory for P. The token column counts **only the next response**, not the cumulative cost. The common first proposal `(3, 0, 4)` used 212 reasoning tokens before either branch began.

| Path | Feedback on the preceding proposal | Next action | Reasoning tokens |
|:--|:--|:--|--:|
| L · 1 | Accepted | Return `(3, 0, 4)`, cost 70 | 155 |
| R · 1 | Failed: `z ≤ 2` required | Check `(1, 5, 2)` | 191 |
| R · 2 | Failed: `y ≤ 1` required | Check `(8, 0, 2)` | 108 |
| R · 3 | Accepted | Return `(8, 0, 2)`, cost 74 | 117 |

On H, the sequence in R was `(7, 0, 1)` → `y ≥ 3` required → `(2, 5, 0)` → `z ≥ 2` required → `(1, 3, 2)` → accepted, cost 101. In L the first proposal passed and cost 93. Exhaustive search over 2,197 quantity triples per scenario confirmed all four optima. Passing the checker by itself only establishes feasibility.

**How to count the extra work.** P used 367 versus 628 tokens on G and 236 versus 411 on H. Together this is 603 versus 1,039, an increase of 436 (72.3%) for the two more constrained paths. The shared first responses total 335 tokens, so the observed, deduplicated P total for these tasks is `603 + 1,039 − 335 = 1,307`, not 1,642. With the shared first responses removed, follow-up usage was 268 versus 704. These totals include more calls and new constraints, not just a change in effort within a call.

The model requested another check after all four rejections but after none of the four acceptances. **Both controls did the same.** This is evidence of voluntary, feedback-driven revision on these tasks. Four decisions within two tasks are not four independent replications. The design cannot separate the effect of rejection from the new information conveyed by the constraint.

## Equal-weight calculation

No checker was used here. The two versions of each problem differed only in the proposed number and both requested independent verification. Each cell reads **true candidate → wrong candidate** in reasoning tokens, not the chronological order of execution.

| Problem | Plain Max (M) | Matched Max (C) | Persistent (P) |
|:--|--:|--:|--:|
| A2 · Polygon colors | 411 → 269 | 751 → 924 | 555 → 619 |
| B2 · Pairings | 175 → 479 | 915 → 714 | 594 → 835 |
| E2 · Necklaces | 129 → 186 | 269 → 366 | 247 → 262 |
| F2 · Walks | 1,146 → 1,244 | 2,031 → 1,437 | 1,850 → 2,296 |

Let `Tᵢ` and `Wᵢ` denote the reasoning counts for the true and wrong candidates on problem i.

1. **Frequency:** count the problems with `Wᵢ > Tᵢ`. P used 64, 241, 15 and 446 extra tokens, respectively.
2. **Equal-weight change:** compute `rᵢ = (Wᵢ + 1) / (Tᵢ + 1)` for each problem. The percentage is `100 × ((r₁ × r₂ × r₃ × r₄)^(1/4) − 1)`. This is equivalent to averaging paired log differences and converting back to a ratio. The planned +1 offset allows zero counts. This is not the arithmetic mean of four percentages.
3. **Pooled change:** add counts within each condition first, then compute `100 × (ΣWᵢ / ΣTᵢ − 1)` without an offset. Tasks with higher baseline counts contribute more to the pooled result.

| Arm | Higher | Equal-weight change | Totals: true → wrong | Pooled change | Two-sided sign p |
|:--|--:|--:|--:|--:|--:|
| M | 3/4 | +29.2% | 1,861 → 2,178 | +17.0% | 0.625 |
| C | 2/4 | −2.0% | 3,966 → 3,441 | −13.2% | 1.000 |
| P | 4/4 | +19.8% | 3,246 → 4,012 | +23.6% | 0.125 |

For example, the equal-weight P ratio is `((620/556) × (836/595) × (263/248) × (2297/1851))^(1/4) ≈ 1.1983`. M rose on only three problems but jumped from 175 to 479 on B2, helping put its equal-weight increase above P. **The most consistent direction is not the largest average change.**

Each variant was run once. Even four changes in the same direction give a minimum two-sided sign p of 0.125. These descriptive, unadjusted tests are within each arm; they do not test superiority between arms. Every arm scored 8/8. We cannot observe internal check counts or conclude that the model detected its own previous mistake.

[Paired observations](../results/candidates.csv) · [Three-arm summary](../results/candidate_summary.csv) · [Analysis](../analyze.py)

## Data dictionary and scope

| File | Contents |
|:--|:--|
| [tasks.json](../data/tasks.json) | 30 blocks. `task` identifies the variant; `base` refers to its underlying problem. `order` is the within-block arm order. `max_output_tokens` is the requested cap. `A3b` and `A3c` are repeats; `T`/`W` indicate a true/wrong candidate. |
| [observations.csv](../data/observations.csv) | One row per attempt, sorted by task rather than time. Unique key: `task, arm, branch, step`. `root` is step 0. `L` and `R` are continuations. `value` is an integer answer, three proposed quantities (`check`) or four final integers (`answer`). Missing fields are blank. `other_output_tokens` is output minus reasoning. `incoming_feedback` is a normalized record of the reply to the **previous** proposal: `accepted`, the violated rule, or blank when there was no prior check. |
| [rechecks.csv](../results/rechecks.csv) | One row per task, arm and branch. The analyzer matches each recorded tool verdict against the preceding proposal, then counts actual changes and follow-up calls. `path_tokens` includes `shared_root_tokens`. |
| [candidates.csv](../results/candidates.csv) | Paired reasoning counts and the difference (wrong minus true) for 12 task/arm combinations. |
| [candidate_summary.csv](../results/candidate_summary.csv) | Frequency, equal-weight change and pooled change in each arm. The `_pct` fields are percentages. |
| [paired.csv](../results/paired.csv) | All 18 main problems with the two signed differences. Empty cells are unknown. |
| [summary.json](../results/summary.json) | Results computed by [analyze.py](../analyze.py). The 114 attempts consist of 54 main attempts, 6 repeat attempts, 24 candidate checks and 30 feedback calls. There were 113 responses, reporting 68,034 reasoning tokens in all. |

The release intentionally omits raw requests, private client instructions, endpoint information, identifiers, timestamps, account data and original response logs. It supports **recalculation from sanitized observations**, not an exact network replay or independent verification of the provider's accounting.

For an independent experiment, use the task texts, run multiple counterbalanced trials per arm, disclose what changed between configurations, and record both token categories and correctness. Fix your missing-data rule in advance. Keep each family together when analyzing uncertainty. If your service does not support comparable configurations, label the difference rather than treating the results as interchangeable.
