<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Contributing

Use invented people and conversations in examples. When reporting a problem, include the commit, the command you ran and the output you saw. For a proposed change, explain how someone else can check its effect.

Run `./run.sh` from the repository root to replay the pilot offline. The frozen recorder’s direct replay command rebuilds the first release and can overwrite the current result files. Use the wrapper above to verify the published version. The [CI workflow](.github/workflows/ci.yml) lists the other checks.

The tag `pilot-freeze` identifies the cases and scoring rules fixed before recording began. When reporting a correction, name that tag, identify the affected records and explain what changed. [Deviations](DEVIATIONS.md)

The [code of conduct](CODE_OF_CONDUCT.md) applies to discussions and changes.
