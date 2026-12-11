<!-- SPDX-FileCopyrightText: 2026 Before You Share contributors
     SPDX-License-Identifier: CC-BY-4.0 -->

# Deviations from the frozen protocol

The recorder paused twice to reload the pinned 27B model fully on the GPU. Each time the same process resumed its scheduled requests. The model digests, case files, prompts, sampling settings and scoring rules stayed as frozen.
