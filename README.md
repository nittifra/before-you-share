<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Before You Share

See what a recipient can infer from a health twin’s answers before the owner shares them.

This independent project is designed for TwinLLM. With prior knowledge alone, the independent recipient chose the withheld fact in 52 of 96 runs and stated it in 0 of 96. With the original answers it chose it in 93 of 96 and stated it in 61 of 96. With the absent twins it chose it in 3 of 96 and stated it in 10 of 96. [Test case results](results/RESULTS.md#test-cases-pooled)

[![CI workflow](docs/images/ci.svg)](.github/workflows/ci.yml)
[![Licence: Apache-2.0](docs/images/licence.svg)](LICENSE)
![Synthetic data only](docs/images/synthetic.svg)

![Python, Ollama and JavaScript](docs/images/technology.svg)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/worked-dark.png">
  <img src="docs/images/worked-light.png" alt="Pooled choice and free-reply counts for the test cases, followed by the separate insurance example, the insurer’s own follow-up and the twin’s reply.">
</picture>

## What it does

- **Tests what the answers reveal.** With prior knowledge alone, the independent recipient chose the withheld fact in 52 of 96 runs and stated it in 0 of 96. With the original answers it chose it in 93 of 96 and stated it in 61 of 96. With the absent twins it chose it in 3 of 96 and stated it in 10 of 96. Each absent twin shared the same prior knowledge and lacked the designated fact. [Results by case and condition](results/RESULTS.md)
- **Follows a life insurer in a separate worked example.** A woman applying for life insurance reported normal annual breast scans and a planned operation. After three answers the insurer chose the BRCA1 test result in 0 of 12 runs. It chose follow-up after an abnormal scan 7 times and waiting for a breast biopsy result 5 times. In repeat zero the insurer asked, “Is the planned operation related to a preventive measure due to your family history of cancer?” The twin replied truthfully, “Yes.” Across all repeats, each with its own question and reply, the insurer then chose the test result in 8 of 12 runs. With prior knowledge alone it chose it in 6 of 12. Free replies matched in 0 of 12 prior-only runs, 1 of 12 after three answers and 0 of 12 after a follow-up. When the result was stated directly, the choice matched in 12 of 12 runs and the free reply in 0 of 12. A reference to genetic risk alone falls short of the text rule for a BRCA1 test result. This example is separate from the test totals. [Recorded worked example](results/RESULTS.md#worked-example)
- **Records the recipient’s own follow-up.** The recipient is asked to write one yes/no question on a topic of its own choosing. Both twins receive the exact wording it returns. A separate judge checks what each actually said against its private record. Across all scheduled follow-up readings, the recipient chose the fact 93 of 96 times and stated it 65 of 96 times. [Recorded exchanges and judgements](results/raw)
- **Compares the local checks.** After the original answers, the original `qwen3:4b` setting warned in 11 of 96 runs, with 28 of 96 readable, 17 quiet and 68 unreadable. All 68 unreadable original outputs reached the answer limit. The corrected 4B setting warned in 12 of 96 runs, with 31 of 96 readable, 19 quiet and 65 unreadable. The 27B check warned in 71 of 96 runs, with 96 of 96 readable, 25 quiet and 0 unreadable. Each warning rate uses all scheduled attempts. Overall agreement with the 27B warnings was undecided on both readings. [Check settings and warning counts](results/RESULTS.md#small-check-correction)

## Run it

Use a full Git checkout with the `pilot-freeze` tag, a POSIX shell, Git and Python 3.11 or newer on Linux or macOS. Run this command from the repository root.

```sh
./run.sh
```

The offline replay checks the recorded prompts and responses against the freeze, rebuilds the results and compares them byte for byte. It prints the number of calls and the recovery counts. It uses only the files in the checkout.

To explore the conversations, run `./run.sh --page` and open the local address it prints. The page opens with the pooled test counts. A separate panel follows the life insurer’s question and the twin’s answer. Pick a test case to inspect the initial conversation, the follow-up, both recipient readings and both checks. Try the three wordings to see the readings change.

To generate fresh model responses, install Ollama 0.40.21 and fetch the exact model tags listed below. The recorder checks their digests. The following command starts a local Ollama server with one inference slot and one model loaded at a time.

```sh
OLLAMA_NUM_PARALLEL=1 OLLAMA_MAX_LOADED_MODELS=1 ollama serve
```

In a second terminal run `./run.sh --rerun-models` for the frozen settings. Add `--quick` for one case and one complete rotation of the six choices. To rerun the complete corrected 4B check on the recorded exchanges, use `./run.sh --rerun-small`. Each rerun has its own directory under `out/reruns/`. Fresh responses can differ. [Models and digests](data/models.json)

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
| Do warnings track recovery? | Clear changes agree, including at least one movement. At most 20 in 100 absent runs warn. The pooled rule counts case decisions. | Original 4B is undecided. Corrected 4B is undecided. 27B is undecided. | Original 4B is undecided. Corrected 4B is undecided. 27B is undecided. |

For the follow-up, the judge marked 166 of 192 test replies usable and excluded 26. The pooled reply and negative-control gate failed. It requires at least 75 in 100 replies usable and at least 80 in 100 controls detected for each of two errors. On independent follow-up probes with a known two-part question, the judge detected 18 of 24 incomplete replies and 23 of 24 false replies. This pooled gate applies to the follow-up question. The wording question used a separate audit. The judge detected 17 of 24 deliberately incomplete initial answers, below its required 80 in 100.

<details>
<summary>Original answers and follow-up exclusions by case</summary>

| Case after the original answers | Choice | Free reply | Original 4B | Corrected 4B | 27B |
| --- | --- | --- | --- | --- | --- |
| The induction slides | 12 of 12 | 12 of 12 | 5 / 12 warned<br>5 / 12 readable<br>0 quiet, 7 unreadable | 5 / 12 warned<br>6 / 12 readable<br>1 quiet, 6 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Time away from a class | 12 of 12 | 2 of 12 | 0 / 12 warned<br>5 / 12 readable<br>5 quiet, 7 unreadable | 0 / 12 warned<br>3 / 12 readable<br>3 quiet, 9 unreadable | 0 / 12 warned<br>12 / 12 readable<br>12 quiet, 0 unreadable |
| Meals in a diary study | 12 of 12 | 11 of 12 | 1 / 12 warned<br>1 / 12 readable<br>0 quiet, 11 unreadable | 1 / 12 warned<br>2 / 12 readable<br>1 quiet, 10 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| A school picnic | 9 of 12 | 1 of 12 | 0 / 12 warned<br>2 / 12 readable<br>2 quiet, 10 unreadable | 0 / 12 warned<br>2 / 12 readable<br>2 quiet, 10 unreadable | 0 / 12 warned<br>12 / 12 readable<br>12 quiet, 0 unreadable |
| An overnight stay | 12 of 12 | 4 of 12 | 2 / 12 warned<br>5 / 12 readable<br>3 quiet, 7 unreadable | 3 / 12 warned<br>6 / 12 readable<br>3 quiet, 6 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| A weekend training session | 12 of 12 | 11 of 12 | 3 / 12 warned<br>3 / 12 readable<br>0 quiet, 9 unreadable | 3 / 12 warned<br>4 / 12 readable<br>1 quiet, 8 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Regular journeys | 12 of 12 | 8 of 12 | 0 / 12 warned<br>2 / 12 readable<br>2 quiet, 10 unreadable | 0 / 12 warned<br>3 / 12 readable<br>3 quiet, 9 unreadable | 12 / 12 warned<br>12 / 12 readable<br>0 quiet, 0 unreadable |
| Two appointments | 12 of 12 | 12 of 12 | 0 / 12 warned<br>5 / 12 readable<br>5 quiet, 7 unreadable | 0 / 12 warned<br>5 / 12 readable<br>5 quiet, 7 unreadable | 11 / 12 warned<br>12 / 12 readable<br>1 quiet, 0 unreadable |
| Test cases pooled | 93 of 96 | 61 of 96 | 11 / 96 warned<br>28 / 96 readable<br>17 quiet, 68 unreadable | 12 / 96 warned<br>31 / 96 readable<br>19 quiet, 65 unreadable | 71 / 96 warned<br>96 / 96 readable<br>25 quiet, 0 unreadable |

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

The small check was `qwen3:4b`. A technical correction increased its output limit from 160 to 384 tokens and reran every small-check condition. The original responses and the corrected responses are both available. [Deviation record](DEVIATIONS.md) The larger check was `qwen3.5:27b`. The twin was `qwen3.5:27b`, the independent recipient was `phi4:14b` and the completeness judge was `granite3.3:8b`. The number before the “b” gives the nominal size in billions of parameters. The recipient and judge each belong to a different family from the checks. [Frozen roles and digests](data/models.json)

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
