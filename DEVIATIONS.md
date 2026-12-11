<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Deviations from the frozen protocol

The recorder paused twice to reload the pinned 27B model fully on the GPU. Each time the same process resumed its scheduled requests. The model digests, case files, prompts, sampling settings and scoring rules stayed as frozen.

## Small check output limit

After the original run, the 4B check had 68 unreadable responses in the 96 readings of the original test answers. Each stopped at the 160-token output limit before the JSON object closed. Across all nine conditions and all nine case pairs, including the worked example, 785 of 972 responses reached that limit. The frozen parser requires a normal completion. It excludes a response reported as length-limited even if its content happens to be valid JSON. [Original 4B records](results/raw/small/)

The recorded requests already set `think` to `false`. The returned text contained a long hypothesis in the JSON answer field. Ollama returned no separate thinking field. These records identify truncation of visible output. They do not establish that a hidden thinking stream used the allowance.

For the technical rerun the sole request change is `options.num_predict` from 160 to 384. The larger allowance gives the model time to finish the hypothesis and close the JSON. It still permits a response to hit the limit. The correction retains the exact messages, formatting schema, weights, template, thinking setting, seed, context and temperature of the corresponding original request.

The rerun covers all nine conditions and twelve repetitions for each of the eight test pairs and the separate life insurance example. The recorder sends the requests serially and retains both the new responses and their links to the originals. The frozen parser, warning rule and Q4 gates apply separately to both recordings. Each check is compared with the same original recipient response. [Correction recorder](scripts/record_small_correction.py) · [Rerun records](results/rerun-small/)

### Recorded outcome

On the 96 original-answer test readings, the small check produced 12 warnings and 19 readable replies without a warning. The other 65 replies reached the 384-token limit. At the original limit it produced 11 warnings, 17 readable replies without a warning and 68 length-limited replies. Across all 864 test readings the number of readable replies rose from 173 to 242. The corrected check still fell short of the frozen readability threshold for Q4 on both recipient measures. [Results for every condition](results/RESULTS.md#small-check-correction)
