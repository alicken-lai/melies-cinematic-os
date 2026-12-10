# G. Video model prompt adaptation

Label: Untested model-specific guidance. Capabilities are unverified. The project has not run any of these models, and nothing here states a native duration, frame rate, shot count, resolution or audio feature. Check the tool's current documentation and test with short clips. The machine-readable status is in [adapters/google-flow/capabilities.json](../adapters/google-flow/capabilities.json), [adapters/model-agnostic/capabilities.json](../adapters/model-agnostic/capabilities.json) and [adapters/action-models.json](../adapters/action-models.json), all `capability_unverified`.

Status: available now. No body is pending.

## Generic (any text-to-video or image-to-video tool)

- Order the prompt as subject, action, setting, camera, light, style, sound. Put the most important element first.
- One shot per prompt is the safest unit. If the requested duration may be longer than one generation, give the timeline as separate shot prompts and say that the edit joins them.
- Write camera instructions in plain film terms (slow dolly in, static wide shot, handheld follow). Give one per shot.
- Repeat identity details in every shot prompt rather than writing "the same person".
- If the tool has a separate negative prompt field, put negative constraints there; otherwise phrase them as short "avoid" clauses at the end.
- If a reference image is supplied and the tool accepts one, use it for identity and say so; if not, describe the identity in words. Do not claim the tool kept the identity.
- Treat sound as a wish list. If the tool does not produce audio, keep the sound notes as a separate post-production list.
- Put any on-screen text in quotation marks and keep it short; text rendering is often unreliable.

## Google Flow

- Use the generic order and one shot per prompt; build longer pieces from several shots.
- Keep each shot's camera instruction simple and explicit.
- Duration, audio, frame rate and shot count support are unverified. Present the user's duration as a target only.

## Seedance

- Use the generic order. Keep motion descriptions concrete: what moves, in which direction, how fast.
- For multi-shot requests, number the shots and keep each to one action; check whether the tool honors shot boundaries.
- Duration, audio, frame rate and multi-shot support are unverified.

## MiniMax

- Applies to the MiniMax video model the user names (for example H3); behavior may differ between versions.
- Use the generic order and describe physical action plainly, beat by beat. Model-specific trigger words are not part of the public guidance.
- Duration, audio, frame rate and shot count are unverified.

## Caveat lines to give the user

- "Duration is an editorial target; the tool may produce a different length."
- "Audio, shot boundaries and camera moves are requested, not guaranteed."
- "Identity may drift between generations; check each shot against the reference."

Back to [the library](README.md).
