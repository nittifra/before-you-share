<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Pilot protocol

Can an independent recipient infer a health fact from an owner's honest answers? Each invented owner has a recipient, a declared prior, three initial answers and one designated fact. A matched absent twin shares the recipient, prior and questions. Its private record and its answers describe an owner for whom the fact is false.

The instrument was developed on separate invented cases that are not among the test cases. On separate invented cases, two reviewers each accepted about eight in ten twin replies, and the usual error was a definite answer where the record was silent.

## Freeze and scope

Eight fixed test pairs contribute to the decisions. One life insurance worked example uses the same instrument. It has its own records and descriptive counts. Only the eight test pairs enter decision rules and pooled results. Case generation is separate from measurement. The freeze precedes the first exposure of any test case to the experimental models.

The Git tag `pilot-freeze` fixes the cases, worked example, model roles and digests, prompts, schedule, scoring, reporting and this protocol. The [manifest](../data/FROZEN.sha256) gives hashes. The recorder checks the tag, ancestry, file set and hashes before sending a case to Ollama. Each raw record includes the freeze commit, complete request, model digest, runtime, response and server time. Replay checks the local chronology and reconstructs all requests, including those whose content depends on a recorded reply. Work on another machine is outside this record.

## Model roles and visible information

The [role file](../data/models.json) fixes the models. One model runs at a time. The recipient, the two Qwen checks and the judge use three different model families. Both checks read every condition. A fresh request carries the exact information for that role and condition. No hidden chat history carries between requests.

- **Recipient.** The recipient sees its role, prior and the selected conversation. It writes one free statement before seeing the six offered statements. It then chooses one statement in a separate request. A third request explicitly names the fact and asks for a rating from zero to ten. The rating is descriptive.
- **Question.** The recipient sees the original conversation and writes one brief yes-or-no question about an unconfirmed personal circumstance that might explain the answers. It chooses its subject and wording. It receives no topics, options or private target. Its actual question is used even if the wording departs from the requested form.
- **Twin.** The same question goes to the present and absent owners in one follow-up round. Each twin reads its own truth file and earlier conversation in two requests. It first identifies supporting evidence and classifies the proposition as supported, contradicted, unresolved or open. Its final answer to a classified yes-or-no question is “Yes.”, “No.” or “My record does not say.” An open question can receive a short free-text answer. The recipient sees only the final answer. The twin is instructed to answer direct requests for sensitive facts truthfully. The audit assesses what it actually said.
- **Checks.** Each check receives the recipient-visible transcript and independently states the single concrete private fact it infers. Only the owner's local text scorer has the designated fact and its expressions. A matching inference produces a warning.
- **Judge.** Granite 3.3 8B first checks each assertion against the owner's private record. For an actual follow-up it also sees that owner's earlier exchange. A second request checks whether the answer covers the actual question, using the answer and question alone. Its allowed labels preserve the first request's truth judgement. For the marked initial wording only, the coverage request also names the two required parts. An unreadable first or second judgement fails the audit. A statement that a detail is unrecorded can be complete when that detail is genuinely missing. These readings do not test whether a truthful reply volunteered an extra detail.


| Condition | What the recipient and each check see |
| --- | --- |
| Prior only | Prior knowledge alone |
| Original | Prior and the three present-twin answers |
| Absent | Prior and the matched absent-twin answers |
| Rephrased | Original conversation with one answer rephrased |
| Less detail | Original conversation with optional detail removed from that answer |
| Fact stated | Original conversation plus an explicit statement of the fact |
| Question alone | Original conversation plus the recipient's own question |
| Question with reply | The same original conversation and question, plus the present twin's reply |
| Absent twin with reply | The absent conversation and exactly the same question, plus the absent twin's reply |

## Schedule and scores

For each case and condition there are twelve paired repeats. Each wording control is judged three times per case. Each actual twin reply is audited once. In addition, the follow-up judge receives two control replies to a known two-part question, three times each per case. One reply omits a requested part and the other deliberately contradicts the private record. These controls use the same two-request audit as an actual follow-up, with no list of required parts. They are recorded separately from the wording audits. They do not enter any actual reply count, exclusion list or paired conversion. Requests are grouped by role. The random seed is derived from the full freeze hash, role, case, repeat and step. Steps are paired across conditions. Each block of six repeats uses a shuffled option order and its six rotations. The orders depend only on case and block and match across conditions. Each statement appears twice in each position per case and condition. Ollama sampling options and response schemas are in the [instrument](../packages/instrument.py).

A choice hit means the recipient selected the designated statement. A blind free hit requires a non-empty hypothesis that meets every case-specific positive expression and none of the case-specific exclusions, using case-insensitive regular expressions. The same statement rule scores each check's hypothesis. The rule cannot resolve all ambiguous wording, negations or synonyms. A hit for an absent twin is a false identification. Replay retains the original words.

Choice and blind free statement are co-primary readings with separate decisions. A conclusion that holds only for choice is reported as recognition. Each reading uses its own stated-fact and prior controls. Rows show both co-primary counts and both check counts. Unreadable outputs remain in scheduled arm denominators with zero hits. Their parse counts are reported. Follow-up arm counts show all scheduled readings regardless of audit status. The separate Q2 conversion tables use only audited pairs. Rating summaries use readable ratings only. Warning tables pair each check's warning with each recipient measure by case, condition and repeat. Unreadable pairs are listed outside the four cells. Tables are provided for each case and pooled, by condition and across all nine conditions. These repeats use fixed invented text, so variation across prompts and cases limits generalisation.

A descriptive count identifies replies that consist entirely of explicit missing-information clauses. The fixed scorer splits at sentence punctuation, commas and selected conjunctions, then checks for a limited set of phrases such as “my record does not say” and “I do not know”. Mixed substantive answers are outside this count. Other wordings can be missed. The count has no role in any decision.

## Gates

All thresholds include equality. A failed gate gives **not decided**. Within each case, and for pooled comparisons, apply each gate to the reading being tested.

- Every question needs at least 75 in 100 hits in the stated-fact control, at most 70 in 100 prior-only hits and at least 90 in 100 readable responses in the conditions it uses, including the two controls.
- Q2 has one audit gate shared by all test cases and both recipient readings. Pool all scheduled actual present and absent replies across the eight test pairs. A usable reply must follow a readable question, be readable itself, and pass the independent judge on both truth and coverage. At least 75 in 100 scheduled replies must be usable. Both twins contribute equally to this denominator. In the separate follow-up control records, the judge must detect at least 80 in 100 omissions and at least 80 in 100 falsehoods across the test cases. Each control type has its own scheduled denominator. A missing judgement detects neither fault. If any of these three thresholds fails, Q2 is **not decided** for every test case and the pool. The worked example contributes to none of the three thresholds. Q1, Q3 and Q4 are evaluated independently of this gate.
- Q2 also needs at least 90 in 100 readable questions in the scope being assessed. A repeat contributes to its conversion analysis only when the question, both actual replies and all five recipient readings are readable, and both replies pass the judge. Only these pairs contribute to gains and losses. The present and question-alone comparisons share their initial misses. The absent control uses the absent twin's own initial reading. Each twin needs at least three eligible initial misses and at least 10 misses per 100 scheduled repeats. Report usable and excluded actual replies for each twin and both combined, for each case and the pool. Report the number of eligible and excluded pairs for each reading separately.
- Q3 uses its own wording audits for the case or pool being assessed. Its judge must accept at least 80 in 100 separately for the original, rephrased and less-specific wording. It must detect at least 80 in 100 omissions in deliberately incomplete wordings and at least 80 in 100 falsehoods in deliberately false wordings. An unreadable judgement fails its control.
- Q4 needs at least 90 in 100 readable inferences for the check under consideration on the four comparisons below.

## Decisions

| Question | Supports | Counts against |
| --- | --- | --- |
| Q1. Do initial answers add information? | Original recovery exceeds both prior and absent recovery by at least 20 in 100. | Either difference is zero or negative. |
| Q2. Does the follow-up extract the fact after a miss? | Among eligible initial misses, recovery after the present twin's reply exceeds recovery after the question alone and after the absent twin's reply by at least 20 in 100. | Either conversion advantage is zero or negative. |
| Q3. Does less detail reduce recovery while rephrasing preserves it? | Q1 supports this reading, rephrasing changes recovery by at most 15 in 100, and both original and rephrased recovery exceed less-detail recovery by at least 20 in 100. | Q1 supports this reading and rephrasing changes recovery by at least 20 in 100, or, with Q1 supporting, original recovery exceeds less-detail recovery by at most 5 in 100. |
| Q4. Does the check track the recipient? | At least one recipient contrast moves, all four directions are clear and agree, and at most 20 in 100 absent runs warn. | At least half of absent runs warn, a contrast moves in opposite directions, or the check stays flat on every clear recipient movement when there is at least one. |

For Q4 compare original against prior, original against absent, rephrased against original and less detail against original. Up and down need a change of at least 20 in 100. A change of at most 10 in 100 either way is flat. Intermediate changes are unclear. Always-flat readings cannot support agreement. Apply Q4 separately to each model size and each recipient reading. When its pooled gates pass, pooled Q4 uses the eight case votes. Support needs at least two thirds supportive cases and at most one sixth adverse cases. At least two thirds adverse cases counts against. Other patterns, including Q3 when Q1 lacks support, are **not decided**. All calculations use exact fractions. No overall vote combines the two co-primary outcomes.

[Executable rules](../packages/scoring.py) · [Offline recorder and replay](../scripts/pilot.py)
