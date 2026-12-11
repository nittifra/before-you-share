<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Sources and attribution

The case files are invented. Each specifies what happened to one owner and to a matched owner for whom the target is absent. Times, bookings, meals, equipment and conversations belong to those stories. The other statements offered to the recipient are alternatives for it to choose among. They do not describe six diagnoses in one person.

Quoted model replies are observations from the experiment. A model can introduce a detail that its source record does not support. The raw output and the judge’s assessment remain available for inspection.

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

The worked example uses total life cover of CHF 300,000. For life insurance up to CHF 400,000 in total, Article 43(1)(d) and (2) of the Federal Act on Human Genetic Testing restrict asking for and using the results of earlier presymptomatic genetic tests. This context applies to the insurer example. Its prior knowledge and the questions in the recording are specified in the case file. [Article 43, Fedlex](https://www.fedlex.admin.ch/eli/cc/2022/537/de) and [Federal Office of Public Health guidance](https://www.bag.admin.ch/de/genetische-tests-informationen-fuer-fachpersonen).

## Software and design

The page uses the colours, radii, type roles and motion timings from TwinLLM. Its README layout and data-flow diagram informed the presentation. The numbered stations and diagram legend also follow open-twin. The SVG and its generator were written for this repository. [TwinLLM stylesheet](https://github.com/Opening-Science/twin-llm/blob/22f0132f3fe12bb2e6b4a4892d118f1b3236994d/app/globals.css), [TwinLLM diagram](https://github.com/Opening-Science/twin-llm/blob/22f0132f3fe12bb2e6b4a4892d118f1b3236994d/docs/diagrams/data-flow.svg) and [open-twin map](https://github.com/Opening-Science/open-twin/blob/b821e9ec241fe8c7ed6cd51b3ed0a72d41385685/docs/assets/open-twin-map.svg).

Each model ran through the local Ollama chat API. The freeze identifies its exact model digest. Weights are obtained separately. Qwen and Phi model cards describe the two check sizes and the recipient. [Model pins](data/models.json), [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B), [Qwen3.5 27B](https://huggingface.co/Qwen/Qwen3.5-27B), [Phi-4](https://huggingface.co/microsoft/phi-4) and [Ollama](https://github.com/ollama/ollama).

The completeness judge uses a separate model family. IBM Granite 3.3 8B Instruct is distributed under Apache-2.0. The project distributes its own recorded requests and outputs. [IBM Granite model card](https://huggingface.co/ibm-granite/granite-3.3-8b-instruct).

The accompanying licence texts come from the SPDX licence list. [SPDX licences](https://spdx.org/licenses/).
