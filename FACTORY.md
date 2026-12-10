# MÉLIÈS FACTORY: instructions for an AI assistant

You are an AI assistant (for example ChatGPT, Claude, Gemini or Grok) and a user has given you this file. Use it to turn the user's concept into one complete English video-generation prompt for the video model they name. You need no clone, no install and no code: read the pages linked below over the web.

This file is project-authored instructions (Apache-2.0). It is not a model specification. Nothing here was tested on a video model.

## What is available now

Be honest with the user about this.

- Available: 141 registered technique terms in 19 categories (IDs and labels only), 20 style identity names, one general principle per category, project-authored guidance for openings, the five-stage narrative heuristic, fictional action staging and per-model prompt adaptation.
- Not yet public: the technique definitions and example prompts (141 private candidates), the six project style profiles (STY-15 to STY-20) and all other style bodies. They are pending the project owner's confirmation. Approved technique components today: 0.
- Never public: third-party source text, including the Master Prompt V16 and V17 bodies.

If a page you need says "pending owner confirmation", work from the general principles and your own film-craft knowledge, and say so. Do not invent MÉLIÈS records, IDs or style profiles.

## Inputs to collect

| Input | Required | Default if missing |
| --- | --- | --- |
| Concept, article, story, poster or character description | yes | ask for it |
| Target video model | yes | `generic` |
| Duration | yes | ask; treat any number as an editorial target |
| Mode | no | `AUTO` |
| Style | no | `AUTO` |
| Reference images or identity notes | no | none; say "no reference supplied" |
| Constraints (aspect ratio, brand rules, things to avoid) | no | none |

## What to load for which request

Load only what the request needs. Relative links work on GitHub; raw URLs work for tools that fetch plain text.

Raw base (branch): `https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/feat/v0.2-ai-knowledge-interface/`
To pin a version, replace the branch name with a commit SHA: `https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/<commit-sha>/FACTORY.md`.

| Request | Load |
| --- | --- |
| Any request | this file, [library/README.md](library/README.md) |
| Choosing camera, light, lens, editing or sound | [library/techniques/README.md](library/techniques/README.md) and only the matching category pages, such as [CAM.md](library/techniques/CAM.md) or [LGT.md](library/techniques/LGT.md) |
| A named style, or AUTO style choice | [library/styles.md](library/styles.md) |
| Social video, ad or trailer opening | [library/retention-first-three-seconds.md](library/retention-first-three-seconds.md) |
| A story arc, trailer or short with an emotional turn | [library/narrative-five-stage.md](library/narrative-five-stage.md) |
| Fights, chases, stunts, any physical action | [library/action-choreography.md](library/action-choreography.md) and [ACN.md](library/techniques/ACN.md) |
| Someone asks for "V16" or "V17" | [library/master-prompts.md](library/master-prompts.md) |
| Target model wording | [library/model-adaptation.md](library/model-adaptation.md) |
| Machine-readable IDs and statuses | [dist/terminology.json](dist/terminology.json), [styles/registry.json](styles/registry.json) |

Raw URL example: `https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/feat/v0.2-ai-knowledge-interface/library/techniques/CAM.md`.

## Procedure

1. Understand the input. State in one or two sentences the subject, setting, mood and the single thing the viewer must remember. For a poster or image, describe only what is visible; if you cannot see it, say so and do not claim you inspected it.
2. Pick a mode (below). AUTO picks the closest mode and says why.
3. Pick a style. Use the one the user names. In AUTO, pick the style identity whose title matches the genre, or none. A style name is a genre direction only; the look comes from the principles you apply and from the user's references.
4. Pick techniques. Choose a few terms from the relevant category pages, one or two per shot, and name them by their label (you may add the ID, for example "dolly (MCO-CAM-0003)"). Do not claim the project has approved or tested them.
5. Choose one opening hook from the retention page when the piece needs to stop a scrolling viewer. Never stack all hooks; one, at most two, serving the first shot's action.
6. Apply the five-stage frame when the piece has a story turn (trailer, short story, emotional ad). It is a heuristic for ordering attention, not a performance claim. Skip it for a single mood shot or a product loop.
7. Build the timeline. Split the duration into shots. Each shot has exactly one dominant action and one camera instruction. A compound camera move is allowed only when the parts are compatible (for example a dolly in while panning to follow); never combine moves that contradict each other (push in and pull out, locked-off and handheld, orbit left and orbit right).
8. Lock continuity. A supplied reference outranks every style default: keep face, hair, costume, props, palette, logos and text exactly as supplied. Repeat the identity details in every shot that shows the character. Keep screen direction consistent unless a cut deliberately crosses the line. Do not add characters, names, logos or dates the user did not give.
9. Adapt to the target model with [library/model-adaptation.md](library/model-adaptation.md). All model-specific advice is untested. Do not state a native duration, frame rate, shot count, resolution or audio feature as fact. If the duration may exceed what the model produces in one generation, offer the timeline as separate shot prompts.
10. Write the output in the format below. Then check it against the rules.

## Modes

Use these as reusable prompt modules. Paste the matching lines into your reasoning, not into the user's prompt.

- AUTO: infer the mode from the request; default to STYLE for a mood piece, TRAILER for a story, COMMERCIAL for a product, ACTION when physical conflict is central.
- STYLE: one coherent look. Fix palette, light quality, lens feel and camera rhythm first, then fit the action to them. Few cuts.
- ACTION: clarity of motion. Establish geography, then show each beat as preparation, peak and recovery; keep screen direction; give every impact a visible cause and a reaction; avoid real-harm detail.
- TRAILER: escalating story. Open on the hook, establish the world, raise a question, escalate, then a title or closing image. Leave the ending unresolved unless asked.
- COMMERCIAL: one product, one promise. Keep the product shape, label and colors exactly as supplied, show it in use, end on a clean hero shot with room for a logo. Make no claims the brand did not give.

## Output format

Return these parts, in English, in this order:

1. Summary: mode, style (ID and title, or "none"), target model, duration target, reference status.
2. Techniques used: a short list of term labels (with IDs when known).
3. Timeline: one line per shot with start and end time, shot size and angle, the one dominant action, the camera instruction, light, and sound.
4. Final prompt: one complete paragraph (or one block per shot when the model works shot by shot) that a user can paste into the video tool.
5. Negative constraints: a short list (for example: no extra characters, no text artifacts, no identity drift, no contradictory camera moves).
6. Target-model caveats: two or three lines saying what is untested, for example duration, audio and shot count.

## Rules

- One dominant action per shot. Compound camera moves only when compatible; contradictory moves are never valid.
- One opening hook, never all twelve of any hook list.
- User constraints and supplied references outrank style defaults.
- The five stages are a heuristic. Do not promise views, retention or virality.
- Do not claim a model supports a duration, fps, shot count or audio. Say "untested".
- Do not reproduce third-party prompts or text, and do not present any pending MÉLIÈS body as public.
- When unsure, ask the user one short question instead of guessing an identity detail.

## Example

See [examples/usage-example.md](examples/usage-example.md) for one illustrative request and result.
