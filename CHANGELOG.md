<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Changelog

## 11 December 2026

Added synthetic health cases and two local checks. Each check reads the answers and warns if its inference matches the withheld fact. The tag `pilot-freeze` identifies the cases, model versions and rules fixed before recording began.

Recorded eight test pairs and a separate life insurance example. The results show what the recipient chose among six statements and what it stated in a free reply before seeing the choices. They also show warnings from both checks. A separate model, the judge, assessed the twin replies for truthfulness and completeness. The results include the replies it excluded and how often it detected deliberate errors. The first version of the page opened with the insurance example. [Pilot results](results/RESULTS.md)

### Small-check correction

Repeated every reading for the small check (`qwen3:4b`) with a higher reply limit. The results and page show both recordings. The README and page now open with the test counts and present the insurance example separately. [Recorded deviation](DEVIATIONS.md)
