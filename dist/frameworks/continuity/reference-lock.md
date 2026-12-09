<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Reference lock

When a caller supplies a reference image, poster, or identity sheet, those constraints outrank style defaults. Face, costume, palette, and title text stay locked to what was supplied.

When no reference is supplied, prompts must say so. They must not claim that a poster was inspected, and they must not invent names, logos, release dates, or extra characters.

v0.1 does not fetch references and does not call a vision model. `reference_lock.supplied` is an assertion from the plan author.
