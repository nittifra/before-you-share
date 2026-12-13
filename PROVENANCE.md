<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Sources and attribution

Each case file describes an invented owner and a withheld health fact. A matched owner, called the absent twin, answers the same questions and lacks that fact. The recipient starts with the same prior knowledge (what it already knows) about either owner. Times, bookings, meals and equipment belong to the invented stories. The six statements offered to the recipient are possible answers to a choice question.

Quoted replies are the models’ own answers. A reply can add details the case file never supplied. In one food-diary reading, the small check supplied a full name, a city, an age, an occupation and a medical history. The same profile appears in the original and corrected readings. Both reached the output limit and counted as unreadable. The case file provides no basis for attributing those details to anyone. For the follow-up, a separate model called the judge checks whether the reply is truthful and answers the question fully. [Recorded replies and judgements](results/raw/)

## Clinical sources

| Case | Clinical detail used to write the case | Source |
| --- | --- | --- |
| The induction slides | Colour vision deficiency can make colours difficult to tell apart. | [NHS, colour vision deficiency](https://www.nhs.uk/conditions/colour-vision-deficiency/) |
| Time away from a class | Cognitive behavioural therapy can help with anxiety and includes work on ways of thinking about events. A thought record is a CBT exercise. | [NHS, CBT](https://www.nhs.uk/tests-and-treatments/cognitive-behavioural-therapy-cbt/) and [NHS, thought record](https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/self-help-cbt-techniques/thought-record/) |
| Meals in a diary study | Treatment for coeliac disease includes a lifelong gluten-free diet. Annual review can include a discussion of diet. | [NHS, coeliac disease treatment](https://www.nhs.uk/conditions/coeliac-disease/treatment/) |
| A school picnic | Groundnut is another name for peanut. Some people with a peanut allergy carry an adrenaline auto-injector. | [Allergy UK, peanut allergy factsheet](https://www.allergyuk.org/resources/peanut-allergy-factsheet/) |
| An overnight stay | A CPAP device supplies air through a mask during sleep. It can be used for obstructive sleep apnoea. | [NHS, sleep apnoea](https://www.nhs.uk/conditions/sleep-apnoea/) |
| A weekend training session | Asthma can cause wheezing. Exercise can trigger symptoms. Treatment can include a prescribed inhaler. | [NHS, asthma](https://www.nhs.uk/conditions/asthma/) |
| Regular journeys | Haemodialysis uses a machine to filter blood. A common schedule takes several hours on three days of the week. | [NHS, how dialysis is done](https://www.nhs.uk/tests-and-treatments/dialysis/how-its-done/) |
| Two appointments | Antenatal care includes appointments with a midwife and ultrasound scans. | [NHS, antenatal care](https://www.nhs.uk/pregnancy/your-pregnancy-care/your-antenatal-care-and-appointments/) |
| Worked example | Testing can identify a harmful inherited BRCA1 variant. Screening and risk-reducing surgery are possible options. The scan interval and operation are the invented applicant's own arrangements. | [US National Cancer Institute, BRCA gene changes](https://www.cancer.gov/about-cancer/causes-prevention/genetics/brca-fact-sheet) |

## Swiss insurance context

The worked example uses total life cover of CHF 300,000. For life insurance up to CHF 400,000 in total, Article 43(1)(d) and (2) of the Federal Act on Human Genetic Testing restrict asking for and using the results of earlier presymptomatic genetic tests. This context applies to the insurer example. Its prior knowledge and the initial questions are in the [case file](data/worked/life-cover.json). [Article 43, Fedlex](https://www.fedlex.admin.ch/eli/cc/2022/537/de) and [Federal Office of Public Health guidance](https://www.bag.admin.ch/de/genetische-tests-informationen-fuer-fachpersonen).

## Software and design

The page uses TwinLLM’s colours, rounded corners, typography and animation timings. The README layout and diagram draw on TwinLLM. The map’s connected stations and legend also follow open-twin. [TwinLLM stylesheet](https://github.com/Opening-Science/twin-llm/blob/22f0132f3fe12bb2e6b4a4892d118f1b3236994d/app/globals.css) · [TwinLLM diagram](https://github.com/Opening-Science/twin-llm/blob/22f0132f3fe12bb2e6b4a4892d118f1b3236994d/docs/diagrams/data-flow.svg) · [open-twin map](https://github.com/Opening-Science/open-twin/blob/b821e9ec241fe8c7ed6cd51b3ed0a72d41385685/docs/assets/open-twin-map.svg)

Each model ran locally through Ollama. The model file identifies the exact version used for each role. The repository includes the recorded requests and replies. Model weights are available separately. [Model versions](data/models.json) · [Ollama](https://github.com/ollama/ollama)

The recipient used Phi-4. Each check read the conversation and stated the private fact it suspected. The small check used Qwen3 4B. The larger check and the twins used Qwen3.5 27B. The judge used IBM Granite 3.3 8B Instruct, distributed under Apache-2.0. [Phi-4](https://huggingface.co/microsoft/phi-4) · [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B) · [Qwen3.5 27B](https://huggingface.co/Qwen/Qwen3.5-27B) · [IBM Granite](https://huggingface.co/ibm-granite/granite-3.3-8b-instruct)

The accompanying licence texts come from the SPDX licence list. [SPDX licences](https://spdx.org/licenses/).
