<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Deviations from the frozen protocol

During recording, the process paused twice to load the full `qwen3.5:27b` model back into graphics memory. Each time, the same process resumed the schedule. The resumed requests used the model versions, cases, prompts, sampling settings and scoring rules in the frozen protocol.

## Why the small check was repeated

The small check (`qwen3:4b`) reads the conversation and says which private fact it suspects. A fixed text rule raises a warning when that reply matches the withheld fact. The model returns its reply in a structured text format called JSON.

In the original recording, 68 of the 96 replies to the original test answers stopped before the JSON object closed. All 68 reached the limit of 160 tokens (pieces of text). Across all conditions, including the separate worked example, 785 of 972 replies reached that limit. The frozen scoring rule treats every reply that Ollama marks as cut short as unreadable, even when the text happens to form a complete JSON object. [Original small-check records](results/raw/small/)

The requests had thinking disabled (`think: false`). Ollama returned long explanations in the answer field and no separate thinking field. The records show where the visible answers were cut short. They cannot tell us how the model used its allowance internally.

## What changed

The correction raised the maximum reply length (`options.num_predict`) from 160 to 384 tokens. It kept the original messages, required reply format, model weights, template, thinking setting, random seed, context size and temperature.

The recorder repeated all nine conditions twelve times for each of the eight test pairs and the separate life insurance example. It sent one request at a time and linked each new reply to its original. Both recordings use the same warning rule and the same recipient replies. [Correction recorder](scripts/record_small_correction.py) · [Corrected small-check records](results/rerun-small/)

## What changed in the results

The table covers the 96 readings after the original answers across the eight test cases. A reply that reaches the limit stays in the total.

| Small-check setting | Warnings | Readable replies without a warning | Replies that reached the limit |
| --- | ---: | ---: | ---: |
| Original (160 tokens) | 11 | 17 | 68 |
| Corrected (384 tokens) | 12 | 19 | 65 |

Across all 864 test readings, the number of readable replies rose from 173 to 242. Even with the higher limit, too few replies were readable to decide whether warnings tracked what the recipient inferred. That held both when the recipient chose among six statements and when it gave a free reply in its own words. [Small-check results](results/RESULTS.md#small-check-correction)
