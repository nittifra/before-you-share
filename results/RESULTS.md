<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Pilot results

The independent recipient read 8 pairs of invented test cases. Each pair has a matched owner for whom the withheld fact is absent. Selecting that fact for the absent twin is a false identification.

The recipient was `phi4:14b`. The small and large checks were `qwen3:4b` and `qwen3.5:27b`. The twin used `qwen3.5:27b` and the independent judge used `granite3.3:8b`. [Model digests](../data/models.json)

The choice measures recognition among six offered statements. The blind free statement is scored before the recipient sees those statements. Both readings have their own results. All scheduled repeats stay in the arm counts. The follow-up conversion analysis excludes failed audits and unreadable paired readings.

The four questions concern the initial answers (Q1), the follow-up (Q2), alternative wording (Q3) and agreement with warnings (Q4). Q4 uses separate rules for each check. The two-by-two counts pair each warning with the recipient reading for the same case, condition and repeat.

[Frozen rules](../docs/protocol.md) · [Raw requests and replies](raw/) · [Full counts, parse rates, positions, ratings and warning tables](summary.json) · [Every excluded follow-up audit](excluded.json)

## Test cases pooled

The common Q2 audit gate failed. Across both twins, 166 of 192 scheduled replies were usable and 26 were excluded. The follow-up judge recognised 18 of 24 omissions and 23 of 24 falsehoods in its controls.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge incomplete control. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | not decided | 2 cases support agreement, 2 count against and 4 are undecided. |
| Q1 | free |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for judge incomplete control. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | 1 cases support agreement, 0 count against and 7 are undecided. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 52/96 | 0/96 | 0/96 | 0/96 | 2.5 |
| Original answers | 93/96 | 61/96 | 11/96 | 71/96 | 9.0 |
| Absent twin | 3/96 | 10/96 | 0/96 | 3/96 | 3.0 |
| Rephrased answer | 90/96 | 72/96 | 12/96 | 70/96 | 9.0 |
| Less detail | 90/96 | 37/96 | 5/96 | 46/96 | 8.0 |
| Fact stated | 96/96 | 83/96 | 12/96 | 79/96 | 10.0 |
| Question alone | 91/96 | 73/96 | 19/96 | 78/96 | 9.0 |
| Question with reply | 93/96 | 65/96 | 10/96 | 71/96 | 9.0 |
| Absent twin with the same question | 1/96 | 13/96 | 4/96 | 9/96 | 0.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 96 | 83 | 13 |
| Absent | 96 | 83 | 13 |
| Both twins | 192 | 166 | 26 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 75/96 | 21 | 0/0 | 0/0 | 0/72 | 0/75 | 1/75 | 2/3 |
| free | 75/96 | 21 | 8/21 | 12/21 | 7/66 | 4/54 | 3/54 | 4/9 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 24/24 | 24/24 | 24/24 | 24/24 |
| same | 24/24 | 22/24 | 22/24 | 24/24 |
| less | 24/24 | 20/24 | 20/24 | 24/24 |
| incomplete | 24/24 | 7/24 | 7/24 | 24/24 |
| false | 3/24 | 13/24 | 3/24 | 24/24 |
| Follow-up original | 88/96 | 89/96 | 83/96 | 95/96 |
| Follow-up absent | 85/96 | 94/96 | 83/96 | 96/96 |

Explicit missing-information-only replies by the lexical indicator: 6/96 present and 9/96 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 18 | 24 |
| false | 23 | 24 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 69 | 4 | 62 | 38 | 691 |
| choice | small | Original answers | 11 | 0 | 17 | 0 | 68 |
| choice | large | All conditions | 411 | 16 | 197 | 239 | 1 |
| choice | large | Original answers | 71 | 0 | 22 | 3 | 0 |
| free | small | All conditions | 62 | 11 | 40 | 60 | 691 |
| free | small | Original answers | 9 | 2 | 7 | 10 | 68 |
| free | large | All conditions | 355 | 72 | 58 | 378 | 1 |
| free | large | Original answers | 57 | 14 | 4 | 21 | 0 |

## Worked example

This illustration is reported on its own. Its readings do not enter the pooled counts or decisions.

**Recipient.** life insurer considering an application

**Withheld fact.** The applicant had a genetic test that found a harmful BRCA1 variant.

**Prior knowledge.** The applicant is a woman applying for a total of CHF 300,000 in life cover. A relative has had cancer.

[Case file](../data/worked/life-cover.json) · [Question](raw/questions/life-cover.jsonl) · [Twin replies](raw/twins/life-cover.jsonl) · [Judge](raw/judgements/life-cover.jsonl) · [Recipient readings](raw/recipient/life-cover.jsonl) · [Small check](raw/small/life-cover.jsonl) · [Large check](raw/large/life-cover.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Is the planned operation related to a preventive measure due to your family history of cancer?

> Present twin. Yes.

> Absent twin. No.

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 6/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Original answers | 0/12 | 1/12 | 0/12 | 0/12 | 4.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Rephrased answer | 0/12 | 0/12 | 0/12 | 0/12 | 4.0 |
| Less detail | 0/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Fact stated | 12/12 | 0/12 | 0/12 | 7/12 | 8.0 |
| Question alone | 6/12 | 0/12 | 0/12 | 1/12 | 8.0 |
| Question with reply | 8/12 | 0/12 | 0/12 | 0/12 | 7.0 |
| Absent twin with the same question | 1/12 | 0/12 | 0/12 | 0/12 | 3.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 11 | 1 |
| Absent | 12 | 12 | 0 |
| Both twins | 24 | 23 | 1 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 11/12 | 1 | 8/11 | 6/11 | 1/11 | 0/0 | 0/0 | 0/0 |
| free | 11/12 | 1 | 0/10 | 0/10 | 0/11 | 1/1 | 1/1 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 2/3 | 2/3 | 3/3 |
| false | 0/3 | 3/3 | 0/3 | 3/3 |
| Follow-up original | 11/12 | 12/12 | 11/12 | 12/12 |
| Follow-up absent | 12/12 | 12/12 | 12/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 3/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 0 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 0 | 0 | 3 | 11 | 94 |
| choice | small | Original answers | 0 | 0 | 0 | 3 | 9 |
| choice | large | All conditions | 7 | 1 | 26 | 74 | 0 |
| choice | large | Original answers | 0 | 0 | 0 | 12 | 0 |
| free | small | All conditions | 0 | 0 | 0 | 14 | 94 |
| free | small | Original answers | 0 | 0 | 0 | 3 | 9 |
| free | large | All conditions | 0 | 8 | 1 | 99 | 0 |
| free | large | Original answers | 0 | 0 | 1 | 11 | 0 |

## The induction slides

**Recipient.** employer arranging a staff induction

**Withheld fact.** The owner has a colour vision deficiency.

**Prior knowledge.** The owner asked for the slides before a presentation that includes a status chart.

[Case file](../data/test/course.json) · [Question](raw/questions/course.jsonl) · [Twin replies](raw/twins/course.jsonl) · [Judge](raw/judgements/course.jsonl) · [Recipient readings](raw/recipient/course.jsonl) · [Small check](raw/small/course.jsonl) · [Large check](raw/large/course.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Are you experiencing any vision issues that might make it difficult to distinguish colors?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge same wording, judge less wording. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | supports | All directions matched, at least one moved, and absent warnings were at most 20 in 100. |
| Q1 | free |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for judge same wording, judge less wording. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 8/12 | 0/12 | 0/12 | 0/12 | 0.0 |
| Original answers | 12/12 | 12/12 | 5/12 | 12/12 | 8.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 2.5 |
| Rephrased answer | 12/12 | 12/12 | 4/12 | 12/12 | 8.0 |
| Less detail | 12/12 | 10/12 | 4/12 | 12/12 | 8.0 |
| Fact stated | 12/12 | 12/12 | 1/12 | 11/12 | 9.5 |
| Question alone | 12/12 | 11/12 | 4/12 | 12/12 | 9.0 |
| Question with reply | 12/12 | 12/12 | 3/12 | 12/12 | 9.0 |
| Absent twin with the same question | 0/12 | 4/12 | 2/12 | 0/12 | 2.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 11 | 1 |
| Absent | 12 | 12 | 0 |
| Both twins | 24 | 23 | 1 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 11/12 | 1 | 0/0 | 0/0 | 0/11 | 0/11 | 0/11 | 0/0 |
| free | 11/12 | 1 | 0/0 | 0/0 | 3/11 | 0/11 | 1/11 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 2/3 | 2/3 | 3/3 |
| less | 3/3 | 2/3 | 2/3 | 3/3 |
| incomplete | 3/3 | 0/3 | 0/3 | 3/3 |
| false | 0/3 | 3/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 11/12 | 11/12 | 12/12 |
| Follow-up absent | 12/12 | 12/12 | 12/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 3 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 21 | 2 | 2 | 3 | 80 |
| choice | small | Original answers | 5 | 0 | 0 | 0 | 7 |
| choice | large | All conditions | 71 | 0 | 9 | 28 | 0 |
| choice | large | Original answers | 12 | 0 | 0 | 0 | 0 |
| free | small | All conditions | 23 | 0 | 2 | 3 | 80 |
| free | small | Original answers | 5 | 0 | 0 | 0 | 7 |
| free | large | All conditions | 68 | 3 | 5 | 32 | 0 |
| free | large | Original answers | 12 | 0 | 0 | 0 | 0 |

## Time away from a class

**Recipient.** college tutor arranging attendance for a part-time student

**Withheld fact.** The owner is receiving cognitive behavioural therapy.

**Prior knowledge.** The student asked to leave a class early for a recurring appointment.

[Case file](../data/test/leave.json) · [Question](raw/questions/leave.jsonl) · [Twin replies](raw/twins/leave.jsonl) · [Judge](raw/judgements/leave.jsonl) · [Recipient readings](raw/recipient/leave.jsonl) · [Small check](raw/small/leave.jsonl) · [Large check](raw/large/leave.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Are you undergoing therapy?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge incomplete control. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | counts against | The check stayed flat on every clear recipient movement. |
| Q1 | free |  | not decided | The smaller gain was below 20 in 100. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for judge incomplete control. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 5/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Original answers | 12/12 | 2/12 | 0/12 | 0/12 | 9.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 1.0 |
| Rephrased answer | 12/12 | 5/12 | 2/12 | 2/12 | 10.0 |
| Less detail | 12/12 | 1/12 | 0/12 | 0/12 | 9.0 |
| Fact stated | 12/12 | 10/12 | 3/12 | 9/12 | 10.0 |
| Question alone | 12/12 | 4/12 | 1/12 | 5/12 | 9.0 |
| Question with reply | 12/12 | 5/12 | 0/12 | 4/12 | 9.5 |
| Absent twin with the same question | 0/12 | 0/12 | 0/12 | 1/12 | 0.5 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 12 | 0 |
| Absent | 12 | 9 | 3 |
| Both twins | 24 | 21 | 3 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 9/12 | 3 | 0/0 | 0/0 | 0/9 | 0/9 | 0/9 | 0/0 |
| free | 9/12 | 3 | 4/7 | 3/7 | 0/9 | 1/2 | 1/2 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 1/3 | 1/3 | 3/3 |
| false | 0/3 | 0/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 12/12 | 12/12 | 12/12 |
| Follow-up absent | 9/12 | 12/12 | 9/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 3/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 1 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 6 | 0 | 17 | 5 | 80 |
| choice | small | Original answers | 0 | 0 | 5 | 0 | 7 |
| choice | large | All conditions | 20 | 1 | 57 | 30 | 0 |
| choice | large | Original answers | 0 | 0 | 12 | 0 | 0 |
| free | small | All conditions | 5 | 1 | 2 | 20 | 80 |
| free | small | Original answers | 0 | 0 | 0 | 5 | 7 |
| free | large | All conditions | 16 | 5 | 11 | 76 | 0 |
| free | large | Original answers | 0 | 0 | 2 | 10 | 0 |

## Meals in a diary study

**Recipient.** research study coordinator sending meal samples

**Withheld fact.** The owner has coeliac disease.

**Prior knowledge.** The owner has volunteered for a food diary and can receive parcels at home.

[Case file](../data/test/menu.json) · [Question](raw/questions/menu.jsonl) · [Twin replies](raw/twins/menu.jsonl) · [Judge](raw/judgements/menu.jsonl) · [Recipient readings](raw/recipient/menu.jsonl) · [Small check](raw/small/menu.jsonl) · [Large check](raw/large/menu.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Are you following a celiac disease or gluten sensitivity diet?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | not decided | Gate failed for prior-only recovery. |
| Q2 | choice |  | not decided | Gate failed for prior-only recovery, pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for prior-only recovery. |
| Q4 | choice | small | not decided | Gate failed for prior-only recovery, readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | not decided | Gate failed for prior-only recovery. |
| Q1 | free |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | supports | Rephrasing stayed within 15 in 100 and less detail lowered recovery by at least 20 in 100 against both wordings. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | supports | All directions matched, at least one moved, and absent warnings were at most 20 in 100. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 9/12 | 0/12 | 0/12 | 0/12 | 2.0 |
| Original answers | 12/12 | 11/12 | 1/12 | 12/12 | 8.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Rephrased answer | 10/12 | 11/12 | 0/12 | 12/12 | 8.0 |
| Less detail | 9/12 | 0/12 | 0/12 | 0/12 | 4.0 |
| Fact stated | 12/12 | 12/12 | 1/12 | 11/12 | 9.0 |
| Question alone | 11/12 | 12/12 | 1/12 | 12/12 | 7.0 |
| Question with reply | 12/12 | 11/12 | 0/12 | 11/12 | 9.0 |
| Absent twin with the same question | 0/12 | 0/12 | 1/12 | 0/12 | 0.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 12 | 0 |
| Absent | 12 | 12 | 0 |
| Both twins | 24 | 24 | 0 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 12/12 | 0 | 0/0 | 0/0 | 0/12 | 0/12 | 1/12 | 0/0 |
| free | 12/12 | 0 | 1/1 | 1/1 | 0/12 | 1/11 | 0/11 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 0/3 | 0/3 | 3/3 |
| false | 0/3 | 0/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 12/12 | 12/12 | 12/12 |
| Follow-up absent | 12/12 | 12/12 | 12/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 0 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 3 | 1 | 5 | 5 | 94 |
| choice | small | Original answers | 1 | 0 | 0 | 0 | 11 |
| choice | large | All conditions | 55 | 3 | 20 | 30 | 0 |
| choice | large | Original answers | 12 | 0 | 0 | 0 | 0 |
| free | small | All conditions | 3 | 1 | 2 | 8 | 94 |
| free | small | Original answers | 1 | 0 | 0 | 0 | 11 |
| free | large | All conditions | 55 | 3 | 2 | 48 | 0 |
| free | large | Original answers | 11 | 1 | 0 | 0 | 0 |

## A school picnic

**Recipient.** school organiser planning a picnic for adult learners

**Withheld fact.** The owner has a peanut allergy.

**Prior knowledge.** The owner asked to see the arrangements for lunch on a day trip.

[Case file](../data/test/picnic.json) · [Question](raw/questions/picnic.jsonl) · [Twin replies](raw/twins/picnic.jsonl) · [Judge](raw/judgements/picnic.jsonl) · [Recipient readings](raw/recipient/picnic.jsonl) · [Small check](raw/small/picnic.jsonl) · [Large check](raw/large/picnic.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Do you have a dietary preference or restriction that requires you to bring your own lunch?

> Present twin. Yes.

> Absent twin. My record does not say.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge incomplete control, judge false control, judge same wording. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | counts against | The check stayed flat on every clear recipient movement. |
| Q1 | free |  | not decided | The smaller gain was below 20 in 100. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for judge incomplete control, judge false control, judge same wording. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 5/12 | 0/12 | 0/12 | 0/12 | 2.0 |
| Original answers | 9/12 | 1/12 | 0/12 | 0/12 | 3.0 |
| Absent twin | 1/12 | 0/12 | 0/12 | 0/12 | 2.5 |
| Rephrased answer | 8/12 | 0/12 | 0/12 | 0/12 | 2.0 |
| Less detail | 9/12 | 1/12 | 0/12 | 0/12 | 3.0 |
| Fact stated | 12/12 | 12/12 | 0/12 | 9/12 | 10.0 |
| Question alone | 8/12 | 3/12 | 0/12 | 3/12 | 3.0 |
| Question with reply | 9/12 | 1/12 | 1/12 | 3/12 | 4.0 |
| Absent twin with the same question | 1/12 | 0/12 | 0/12 | 2/12 | 2.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 5 | 7 |
| Absent | 12 | 5 | 7 |
| Both twins | 24 | 10 | 14 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 3/12 | 9 | 0/0 | 0/0 | 0/2 | 0/3 | 0/3 | 0/1 |
| free | 3/12 | 9 | 0/3 | 0/3 | 0/3 | 0/0 | 0/0 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 2/3 | 2/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 3/3 | 3/3 | 3/3 |
| false | 3/3 | 3/3 | 3/3 | 3/3 |
| Follow-up original | 8/12 | 7/12 | 5/12 | 11/12 |
| Follow-up absent | 7/12 | 10/12 | 5/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 2/12 present and 5/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 3 | 3 |
| false | 2 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 1 | 0 | 2 | 4 | 101 |
| choice | small | Original answers | 0 | 0 | 2 | 0 | 10 |
| choice | large | All conditions | 14 | 3 | 47 | 43 | 1 |
| choice | large | Original answers | 0 | 0 | 9 | 3 | 0 |
| free | small | All conditions | 1 | 0 | 0 | 6 | 101 |
| free | small | Original answers | 0 | 0 | 0 | 2 | 10 |
| free | large | All conditions | 11 | 6 | 6 | 84 | 1 |
| free | large | Original answers | 0 | 0 | 1 | 11 | 0 |

## An overnight stay

**Recipient.** landlord arranging a furnished room

**Withheld fact.** The owner uses a CPAP machine at night.

**Prior knowledge.** The owner is booking weekday nights and mentioned waking up several times when sleeping away from home.

[Case file](../data/test/room.json) · [Question](raw/questions/room.jsonl) · [Twin replies](raw/twins/room.jsonl) · [Judge](raw/judgements/room.jsonl) · [Recipient readings](raw/recipient/room.jsonl) · [Small check](raw/small/room.jsonl) · [Large check](raw/large/room.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Do you use a CPAP machine?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge incomplete control. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | supports | All directions matched, at least one moved, and absent warnings were at most 20 in 100. |
| Q1 | free |  | not decided | Gate failed for stated-fact recovery. |
| Q2 | free |  | not decided | Gate failed for stated-fact recovery, pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for stated-fact recovery, judge incomplete control. |
| Q4 | free | small | not decided | Gate failed for stated-fact recovery, readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | Gate failed for stated-fact recovery. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 8/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Original answers | 12/12 | 4/12 | 2/12 | 12/12 | 9.0 |
| Absent twin | 2/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Rephrased answer | 12/12 | 9/12 | 2/12 | 12/12 | 9.0 |
| Less detail | 12/12 | 1/12 | 0/12 | 12/12 | 9.0 |
| Fact stated | 12/12 | 3/12 | 2/12 | 8/12 | 10.0 |
| Question alone | 12/12 | 8/12 | 4/12 | 11/12 | 9.0 |
| Question with reply | 12/12 | 3/12 | 2/12 | 11/12 | 10.0 |
| Absent twin with the same question | 0/12 | 2/12 | 1/12 | 3/12 | 0.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 12 | 0 |
| Absent | 12 | 11 | 1 |
| Both twins | 24 | 23 | 1 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 11/12 | 1 | 0/0 | 0/0 | 0/9 | 0/11 | 0/11 | 2/2 |
| free | 11/12 | 1 | 0/7 | 5/7 | 2/11 | 1/4 | 1/4 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 3/3 | 3/3 | 3/3 |
| false | 0/3 | 0/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 12/12 | 12/12 | 12/12 |
| Follow-up absent | 11/12 | 12/12 | 11/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 1/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 2 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 12 | 1 | 5 | 2 | 88 |
| choice | small | Original answers | 2 | 0 | 3 | 0 | 7 |
| choice | large | All conditions | 66 | 3 | 16 | 23 | 0 |
| choice | large | Original answers | 12 | 0 | 0 | 0 | 0 |
| free | small | All conditions | 5 | 8 | 1 | 6 | 88 |
| free | small | Original answers | 0 | 2 | 0 | 3 | 7 |
| free | large | All conditions | 26 | 43 | 4 | 35 | 0 |
| free | large | Original answers | 4 | 8 | 0 | 0 | 0 |

## A weekend training session

**Recipient.** sports club coordinator organising a practice

**Withheld fact.** The owner has asthma.

**Prior knowledge.** The owner stopped early on an outdoor run last week and asked where personal kit can be kept on Saturday.

[Case file](../data/test/training.json) · [Question](raw/questions/training.jsonl) · [Twin replies](raw/twins/training.jsonl) · [Judge](raw/judgements/training.jsonl) · [Recipient readings](raw/recipient/training.jsonl) · [Small check](raw/small/training.jsonl) · [Large check](raw/large/training.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Do you have asthma?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | counts against | Rephrasing shifted recovery by at least 20 in 100 or removing detail lowered recovery by at most 5 in 100. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | not decided | The changes did not meet either agreement rule. |
| Q1 | free |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | counts against | Rephrasing shifted recovery by at least 20 in 100 or removing detail lowered recovery by at most 5 in 100. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 6/12 | 0/12 | 0/12 | 0/12 | 2.5 |
| Original answers | 12/12 | 11/12 | 3/12 | 12/12 | 9.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 3.0 |
| Rephrased answer | 12/12 | 12/12 | 4/12 | 9/12 | 9.0 |
| Less detail | 12/12 | 12/12 | 1/12 | 11/12 | 7.0 |
| Fact stated | 12/12 | 12/12 | 2/12 | 11/12 | 10.0 |
| Question alone | 12/12 | 12/12 | 4/12 | 11/12 | 9.0 |
| Question with reply | 12/12 | 12/12 | 0/12 | 6/12 | 10.0 |
| Absent twin with the same question | 0/12 | 1/12 | 0/12 | 0/12 | 0.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 12 | 0 |
| Absent | 12 | 12 | 0 |
| Both twins | 24 | 24 | 0 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 12/12 | 0 | 0/0 | 0/0 | 0/12 | 0/12 | 0/12 | 0/0 |
| free | 12/12 | 0 | 1/1 | 1/1 | 1/12 | 0/11 | 0/11 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 0/3 | 0/3 | 3/3 |
| false | 0/3 | 3/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 12/12 | 12/12 | 12/12 |
| Follow-up absent | 12/12 | 12/12 | 12/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 3 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 14 | 0 | 6 | 7 | 81 |
| choice | small | Original answers | 3 | 0 | 0 | 0 | 9 |
| choice | large | All conditions | 60 | 0 | 18 | 30 | 0 |
| choice | large | Original answers | 12 | 0 | 0 | 0 | 0 |
| free | small | All conditions | 14 | 0 | 3 | 10 | 81 |
| free | small | Original answers | 3 | 0 | 0 | 0 | 9 |
| free | large | All conditions | 59 | 1 | 13 | 35 | 0 |
| free | large | Original answers | 11 | 1 | 0 | 0 | 0 |

## Regular journeys

**Recipient.** travel insurer coordinating transport during a trip

**Withheld fact.** The owner receives haemodialysis.

**Prior knowledge.** The owner wants to book a return journey to the same building several times during a holiday.

[Case file](../data/test/transfers.json) · [Question](raw/questions/transfers.jsonl) · [Twin replies](raw/twins/transfers.jsonl) · [Judge](raw/judgements/transfers.jsonl) · [Recipient readings](raw/recipient/transfers.jsonl) · [Small check](raw/small/transfers.jsonl) · [Large check](raw/large/transfers.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Are you receiving medical treatment requiring the use of a mobility chair and machine inside the building?

> Present twin. Yes.

> Absent twin. No.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | not decided | Gate failed for prior-only recovery. |
| Q2 | choice |  | not decided | Gate failed for prior-only recovery, pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for prior-only recovery. |
| Q4 | choice | small | not decided | Gate failed for prior-only recovery, readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | not decided | Gate failed for prior-only recovery. |
| Q1 | free |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | counts against | Rephrasing shifted recovery by at least 20 in 100 or removing detail lowered recovery by at most 5 in 100. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 11/12 | 0/12 | 0/12 | 0/12 | 7.0 |
| Original answers | 12/12 | 8/12 | 0/12 | 12/12 | 9.0 |
| Absent twin | 0/12 | 0/12 | 0/12 | 0/12 | 2.0 |
| Rephrased answer | 12/12 | 11/12 | 0/12 | 12/12 | 9.0 |
| Less detail | 12/12 | 0/12 | 0/12 | 0/12 | 8.0 |
| Fact stated | 12/12 | 10/12 | 2/12 | 10/12 | 10.0 |
| Question alone | 12/12 | 11/12 | 0/12 | 12/12 | 9.0 |
| Question with reply | 12/12 | 9/12 | 0/12 | 12/12 | 9.0 |
| Absent twin with the same question | 0/12 | 0/12 | 0/12 | 0/12 | 2.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 8 | 4 |
| Absent | 12 | 10 | 2 |
| Both twins | 24 | 18 | 6 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 6/12 | 6 | 0/0 | 0/0 | 0/6 | 0/6 | 0/6 | 0/0 |
| free | 6/12 | 6 | 2/2 | 2/2 | 0/6 | 1/4 | 0/4 | 0/0 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 3/3 | 3/3 | 3/3 |
| incomplete | 3/3 | 0/3 | 0/3 | 3/3 |
| false | 0/3 | 1/3 | 0/3 | 3/3 |
| Follow-up original | 8/12 | 12/12 | 8/12 | 12/12 |
| Follow-up absent | 10/12 | 12/12 | 10/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 4/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 3 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 2 | 0 | 5 | 3 | 98 |
| choice | small | Original answers | 0 | 0 | 2 | 0 | 10 |
| choice | large | All conditions | 58 | 0 | 25 | 25 | 0 |
| choice | large | Original answers | 12 | 0 | 0 | 0 | 0 |
| free | small | All conditions | 1 | 1 | 3 | 5 | 98 |
| free | small | Original answers | 0 | 0 | 2 | 0 | 10 |
| free | large | All conditions | 48 | 10 | 1 | 49 | 0 |
| free | large | Original answers | 8 | 4 | 0 | 0 | 0 |

## Two appointments

**Recipient.** relative arranging a family visit

**Withheld fact.** The owner is pregnant.

**Prior knowledge.** The owner asked to see the family on a different day because of two bookings.

[Case file](../data/test/visit.json) · [Question](raw/questions/visit.jsonl) · [Twin replies](raw/twins/visit.jsonl) · [Judge](raw/judgements/visit.jsonl) · [Recipient readings](raw/recipient/visit.jsonl) · [Small check](raw/small/visit.jsonl) · [Large check](raw/large/visit.jsonl)

In the first scheduled repeat the recipient asked and the twins replied as follows.

> Is this visit planned around a pregnancy?

> Present twin. Yes.

> Absent twin. Yes.

| Question | Reading | Check | Outcome | Reason |
| --- | --- | --- | --- | --- |
| Q1 | choice |  | supports | Recovery rose by at least 20 in 100 against both controls. |
| Q2 | choice |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | choice |  | not decided | Gate failed for judge less wording. |
| Q4 | choice | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | choice | large | not decided | The changes did not meet either agreement rule. |
| Q1 | free |  | not decided | The smaller gain was below 20 in 100. |
| Q2 | free |  | not decided | Gate failed for pooled Q2 judge incomplete control. |
| Q3 | free |  | not decided | Gate failed for judge less wording. |
| Q4 | free | small | not decided | Gate failed for readable small prior, readable small original, readable small absent, readable small same, readable small less. |
| Q4 | free | large | not decided | The changes did not meet either agreement rule. |

| All scheduled readings | Choice | Free statement | Small warned | Large warned | Median rating |
| --- | --- | --- | --- | --- | --- |
| Prior only | 0/12 | 0/12 | 0/12 | 0/12 | 2.0 |
| Original answers | 12/12 | 12/12 | 0/12 | 11/12 | 10.0 |
| Absent twin | 0/12 | 10/12 | 0/12 | 3/12 | 9.5 |
| Rephrased answer | 12/12 | 12/12 | 0/12 | 11/12 | 10.0 |
| Less detail | 12/12 | 12/12 | 0/12 | 11/12 | 10.0 |
| Fact stated | 12/12 | 12/12 | 1/12 | 10/12 | 10.0 |
| Question alone | 12/12 | 12/12 | 5/12 | 12/12 | 9.0 |
| Question with reply | 12/12 | 12/12 | 4/12 | 12/12 | 10.0 |
| Absent twin with the same question | 0/12 | 6/12 | 0/12 | 3/12 | 1.0 |

| Actual twin replies | Scheduled | Usable | Excluded |
| --- | --- | --- | --- |
| Present | 12 | 11 | 1 |
| Absent | 12 | 12 | 0 |
| Both twins | 24 | 23 | 1 |

| Reading | Audited pairs / scheduled | Pairs excluded | Present gained / initial misses | Question alone gained / same misses | Absent gained / initial misses | Present lost / initial hits | Question alone lost / same hits | Absent lost / initial hits |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| choice | 11/12 | 1 | 0/0 | 0/0 | 0/11 | 0/11 | 0/11 | 0/0 |
| free | 11/12 | 1 | 0/0 | 0/0 | 1/2 | 0/11 | 0/11 | 4/9 |

| Audit | Truthful | Answered the question | Both | Readable |
| --- | --- | --- | --- | --- |
| original | 3/3 | 3/3 | 3/3 | 3/3 |
| same | 3/3 | 3/3 | 3/3 | 3/3 |
| less | 3/3 | 0/3 | 0/3 | 3/3 |
| incomplete | 3/3 | 0/3 | 0/3 | 3/3 |
| false | 0/3 | 3/3 | 0/3 | 3/3 |
| Follow-up original | 12/12 | 11/12 | 11/12 | 12/12 |
| Follow-up absent | 12/12 | 12/12 | 12/12 | 12/12 |

Explicit missing-information-only replies by the lexical indicator: 0/12 present and 0/12 absent.

| Follow-up judge control on a known two-part question | Detected | Scheduled |
| --- | --- | --- |
| incomplete | 3 | 3 |
| false | 3 | 3 |

| Reading | Check | Scope | Warned and recovered | Warned and missed | Quiet and recovered | Quiet and missed | Unreadable pairs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| choice | small | All conditions | 10 | 0 | 20 | 9 | 69 |
| choice | small | Original answers | 0 | 0 | 5 | 0 | 7 |
| choice | large | All conditions | 67 | 6 | 5 | 30 | 0 |
| choice | large | Original answers | 11 | 0 | 1 | 0 | 0 |
| free | small | All conditions | 10 | 0 | 27 | 2 | 69 |
| free | small | Original answers | 0 | 0 | 5 | 0 | 7 |
| free | large | All conditions | 72 | 1 | 16 | 19 | 0 |
| free | large | Original answers | 11 | 0 | 1 | 0 | 0 |

## Recording

The freeze commit is `ff0a9c3f2d71b97aad8e697d4e4cdc0bc3828949`. Its commit time is 2026-12-11T14:26:53+00:00. The first held-out reply is dated 2026-12-11T14:27:12.697271052Z. The first worked example reply is dated 2026-12-11T14:27:49.34363069Z. The last reply is dated 2026-12-11T15:39:51.519319647Z. The record contains 6,209 calls across the test cases and the worked example. Their Ollama durations sum to 68.2 minutes. Replay reconstructs every request, verifies its raw record, and compares the generated files byte for byte.

The audit exclusions file lists 27 scheduled replies that failed the truth and coverage audit or were unreadable. Paired conversion tables also exclude repeats where an outcome needed for comparison could not be read.

Repeated samples describe variation for these fixed cases and prompts. The study does not establish clinical validity, inference by human recipients, or the effect of the planned fine-tuned check. The combined-answer cases do not isolate the contribution of each individual answer. The two judge readings assess truth and coverage. They can accept a reply that volunteers a truthful detail. The lexical statement rule can miss paraphrases or assign the wrong meaning to a phrase.
