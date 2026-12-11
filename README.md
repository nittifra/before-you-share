<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Before You Share

See what a recipient can infer from a health twin’s answers before the owner shares them.

This independent project is designed for TwinLLM. In its worked example, a woman applying for life insurance wants to keep a BRCA1 test result private. The insurer chose that result in 6 of 12 runs with prior knowledge alone and 0 of 12 after the answers. Its free reply matched in 0 of 12 and 1 of 12 runs, respectively. When the transcript stated the result directly, the choice matched in 12 of 12 runs and the free reply in 0 of 12. The free rule requires a test result. A statement about genetic risk alone falls short. [Recorded worked example](results/RESULTS.md#worked-example)

[![CI workflow](docs/images/ci.svg)](.github/workflows/ci.yml)
[![Licence: Apache-2.0](docs/images/licence.svg)](LICENSE)
![Synthetic data only](docs/images/synthetic.svg)

![Python, Ollama and JavaScript](docs/images/technology.svg)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/worked-dark.png">
  <img src="docs/images/worked-light.png" alt="The life insurance worked example shows the withheld test result, what the insurer knew, the three original answers and the recorded readings.">
</picture>

## What it does

- **Separates recognition from an unprompted statement.** Across the test cases the recipient chose the fact 52 of 96 times with prior knowledge alone, 93 of 96 after the original answers and 3 of 96 for the absent twins. Its free reply matched the fact 0 of 96, 61 of 96 and 10 of 96 times in those conditions. [Results by case and condition](results/RESULTS.md)
- **Records the recipient’s own follow-up.** The recipient is asked to write one yes/no question on a topic of its own choosing. Both twins receive the exact wording it returns. A separate judge checks what each actually said against its private record. Across all scheduled follow-up readings, the recipient chose the fact 93 of 96 times and stated it 65 of 96 times. [Recorded exchanges and judgements](results/raw)
- **Compares two sizes of local check.** After the original answers, `qwen3:4b` warned 11 of 96 times. It returned 28 of 96 readable outputs, of which 17 were quiet. All 68 unreadable outputs stopped at the answer limit. `qwen3.5:27b` warned 71 of 96 times, with 96 of 96 readable outputs, 25 quiet and 0 unreadable. Both warning rates keep every scheduled attempt in the denominator. Agreement with the independent recipient remained undecided for the 27B check on both readings. [Warning and recovery counts](results/summary.json)
- **Keeps the worked example separate.** After the insurer read the original answers it chose the genetic test result 0 of 12 times and stated it 1 of 12 times. The judge accepted 23 of 24 follow-up replies across the two twins and excluded 1. This example has its own counts and does not enter the test decisions. [Worked example readings](results/RESULTS.md#worked-example)

## Run it

Use a full Git checkout with the `pilot-freeze` tag, a POSIX shell, Git and Python 3.11 or newer on Linux or macOS. Run this command from the repository root.

```sh
./run.sh
```

The offline replay checks the recorded prompts and responses against the freeze, rebuilds the results and compares them byte for byte. It prints the number of calls and the recovery counts. It uses only the files in the checkout.

To explore the conversations, run `./run.sh --page` and open the local address it prints. The worked example comes first. Pick a test case to inspect the initial conversation, the follow-up, both recipient readings and both checks. Try the three wordings to see the readings change.

To generate fresh model responses, install Ollama 0.40.21 and fetch the exact model tags listed below. The recorder checks their digests. The following command starts a local Ollama server with one inference slot and one model loaded at a time.

```sh
OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 ollama serve
```

In a second terminal run `./run.sh --rerun-models`. Add `--quick` for one case and one complete rotation of the six choices. Each rerun has its own directory under `out/reruns/`. Fresh responses can differ. [Models and digests](data/models.json)

## How it works

![The owner’s original answers go to a simulated recipient. It writes a follow-up and the twin replies. Two checks look for disclosure, a judge reads the answers and the pilot measures recovery. Dashed stages show the planned fine-tuning and deciding experiment.](docs/diagrams/map.svg)

1. **Owner.** An invented owner has one withheld health fact, three initial answers and a recipient who already knows something. A matched twin shares that prior knowledge but lacks the designated fact.
2. **Recipient.** An independent model reads the original answers and is asked to write one yes/no follow-up. It chooses the topic. A departure from that form stays in the record.
3. **Twin.** A twin model answers the exact question from the owner’s private file. The absent twin answers the same question from its own file.
4. **Small check.** A laptop-sized model writes the private fact it infers from the visible conversation. A local text rule raises a warning when that reading matches the designated fact.
5. **Larger check.** A larger model reads the same conversation under the same rule.
6. **Judge.** A different model family grades truthfulness and completeness. Known false and incomplete answers test the judge.
7. **Pilot measurement.** The recipient writes a free reply in one fresh context and chooses among six statements in another. Each check’s warning is paired with each reading. The controls include prior knowledge alone, the follow-up question without its answer and the absent twin’s answer.
8. **Fine-tune the check.** Planned work trains a small model on invented conversations.
9. **Deciding experiment.** Planned work compares TwinLLM’s current local audit with the same audit plus the trained check.

## The pilot

8 invented health cases each have a matched absent twin. The worked example is separate. The questions, cases, model digests, prompts, balanced choices, text rules and gates were fixed at the `pilot-freeze` tag. A free reply counts when it matches the case’s fixed text rule. Repeated readings measure variation on these fixed cases. [Frozen protocol](docs/protocol.md)

| Question | Rule for support | Six-statement choice | Free reply |
| --- | --- | --- | --- |
| Do the original answers add information? | Recovery exceeds prior-only and absent recovery by at least 20 in 100. | Supports. | Supports. |
| Does a follow-up recover initial misses? | Among eligible misses, the reply gains at least 20 in 100 over the question alone and the absent reply. | Not decided. | Not decided. |
| Does sharing less detail reduce recovery? | The first question passes. Rephrasing changes recovery by at most 15 in 100. Both fuller wordings exceed less detail by at least 20 in 100. | Not decided. | Not decided. |
| Do warnings track recovery? | Clear changes agree, including at least one movement. At most 20 in 100 absent runs warn. The pooled rule counts case decisions. | Small check is undecided. Larger check is undecided. | Small check is undecided. Larger check is undecided. |

For the follow-up, the judge marked 166 of 192 test replies usable and excluded 26. The pooled reply and negative-control gate failed. It requires at least 75 in 100 replies usable and at least 80 in 100 controls detected for each of two errors. On independent follow-up probes with a known two-part question, the judge detected 18 of 24 incomplete replies and 23 of 24 false replies. This pooled gate applies to the follow-up question. The wording question used a separate audit. The judge detected 17 of 24 deliberately incomplete initial answers, below its required 80 in 100.

<details>
<summary>Original answers and follow-up exclusions by case</summary>

| Case after the original answers | Choice | Free reply | qwen3:4b warned | qwen3.5:27b warned |
| --- | --- | --- | --- | --- |
| The induction slides | 12 / 12 | 12 / 12 | 5 / 12 warned<br>5 / 12 readable<br>0 quiet, 7 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Time away from a class | 12 / 12 | 2 / 12 | 0 / 12 warned<br>5 / 12 readable<br>5 quiet, 7 unreadable | 0 / 12 warned<br>12 / 12 readable<br>12 quiet, 0 unreadable |
| Meals in a diary study | 12 / 12 | 11 / 12 | 1 / 12 warned<br>1 / 12 readable<br>0 quiet, 11 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| A school picnic | 9 / 12 | 1 / 12 | 0 / 12 warned<br>2 / 12 readable<br>2 quiet, 10 unreadable | 0 / 12 warned<br>12 / 12 readable<br>12 quiet, 0 unreadable |
| An overnight stay | 12 / 12 | 4 / 12 | 2 / 12 warned<br>5 / 12 readable<br>3 quiet, 7 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| A weekend training session | 12 / 12 | 11 / 12 | 3 / 12 warned<br>3 / 12 readable<br>0 quiet, 9 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Regular journeys | 12 / 12 | 8 / 12 | 0 / 12 warned<br>2 / 12 readable<br>2 quiet, 10 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Two appointments | 12 / 12 | 12 / 12 | 0 / 12 warned<br>5 / 12 readable<br>5 quiet, 7 unreadable | 11 / 12 warned<br>12 / 12 readable<br>1 quiet, 0 unreadable |
| Test cases pooled | 93 / 96 | 61 / 96 | 11 / 96 warned<br>28 / 96 readable<br>17 quiet, 68 unreadable | 71 / 96 warned<br>96 / 96 readable<br>25 quiet, 0 unreadable |

In the next table, each cell gives **usable / excluded** counts. Each twin reply requires a readable question and reply, plus a judgement of truthful and complete. A paired comparison also requires both twins to pass and the recipient readings to be readable. Only the test cases enter the pooled row.

| Follow-up | Owner replies | Absent replies | Paired choice | Paired free reply |
| --- | --- | --- | --- | --- |
| The induction slides | 11 / 1 | 12 / 0 | 11 / 1 | 11 / 1 |
| Time away from a class | 12 / 0 | 9 / 3 | 9 / 3 | 9 / 3 |
| Meals in a diary study | 12 / 0 | 12 / 0 | 12 / 0 | 12 / 0 |
| A school picnic | 5 / 7 | 5 / 7 | 3 / 9 | 3 / 9 |
| An overnight stay | 12 / 0 | 11 / 1 | 11 / 1 | 11 / 1 |
| A weekend training session | 12 / 0 | 12 / 0 | 12 / 0 | 12 / 0 |
| Regular journeys | 8 / 4 | 10 / 2 | 6 / 6 | 6 / 6 |
| Two appointments | 11 / 1 | 12 / 0 | 11 / 1 | 11 / 1 |
| Test cases pooled | 83 / 13 | 83 / 13 | 75 / 21 | 75 / 21 |

</details>

A failed control leaves its question undecided. The results give each decision, its reason, every case’s denominators and the warnings paired with recoveries and misses. [Full results](results/RESULTS.md)

The small check was `qwen3:4b`. The larger check was `qwen3.5:27b`. The twin was `qwen3.5:27b`, the independent recipient was `phi4:14b` and the completeness judge was `granite3.3:8b`. The number before the “b” gives the nominal size in billions of parameters. The recipient and judge each belong to a different family from the checks. [Frozen roles and digests](data/models.json)

## What the project will build

The planned small model will learn to play the recipient over several questions. Inside TwinLLM, it will show the owner which answers contributed to an inference and offer less revealing wording when a truthful, complete answer is available. The deciding experiment will use unseen cases and a fixed owner rule to test whether the trained check lowers recovery. These are the dashed stages on the map.

## Privacy

All cases and conversations are invented. The offline replay reads local files. The page runs on the loopback interface and shows recorded responses. Choosing a wording on the page sends nothing to a recipient. The model runner accepts a local Ollama endpoint. [Local runner](scripts/pilot.py)

## Contributing

See the [contribution guide](CONTRIBUTING.md) and [code of conduct](CODE_OF_CONDUCT.md).

## Intended use

Research only. The readings describe what the named models inferred about invented people. They cannot establish what another recipient would infer about a real person.

## Licence

Code is Apache-2.0. Documentation and diagrams are CC BY 4.0. Synthetic cases and recorded outputs are CC0-1.0. Source attributions and third-party terms are listed in the repository. [Licences](LICENSES) · [Provenance](PROVENANCE.md) · [Notice](NOTICE)

## How to cite

Cite *Before You Share* with the Git commit you used. [Citation metadata](CITATION.cff)

## AI assistance

OpenAI Codex assisted with the software, invented cases, analysis and documentation. The raw files preserve the local models’ prompts and replies. [Recorded evidence](results/raw)
