# F. Master Prompt V16 and V17

Status: not cleared for publication. Nothing from either body is in this repository.

## What is public

- V16 and V17 are two separate versions of a master prompt for style identity STY-11 in a third-party source (SRC-002). Their rights status is unknown.
- The public tree holds only pointers: [prompts/masters/v16.json](../prompts/masters/v16.json), [prompts/masters/v17.json](../prompts/masters/v17.json) and [prompts/masters/manifest.json](../prompts/masters/manifest.json). Each pointer records the version, the style ID, a source line range and a hash, with `body_included: false`.
- The two versions are kept separate. Neither is canonical and V17 is not preferred over V16.

## What to do when a user asks for V16 or V17

Say that the bodies are not public. Offer the project-authored skeleton below instead and do not try to reconstruct either master.

## Project-authored prompt skeleton (available now)

Label: Creative recommendation. This is the structure FACTORY.md uses. It is not derived from V16 or V17.

1. Format line: duration target, aspect ratio and the target model, marked untested.
2. Identity lock: who appears, with the exact details from the user's reference.
3. World: place, time of day, weather, palette and light quality.
4. Shot list: for each shot, time window, shot size and angle, one dominant action, one camera instruction, light and sound.
5. Finish: closing image or title, and any text that must appear exactly as given.
6. Negative constraints: what must not happen.

Back to [the library](README.md).
