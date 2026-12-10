# Usage example (illustrative)

This example is illustrative. The request and the result were written by the project to show the workflow. They were not generated on, or tested with, any video model, and the result is not a measured outcome.

## The user's message to an AI assistant

> Read https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/feat/v0.2-ai-knowledge-interface/FACTORY.md and follow it.
> Concept: an old lighthouse keeper's last night before the lighthouse is automated.
> Target model: Seedance. Duration: 15 seconds. Style: AUTO. No reference image.

## What the assistant loads

FACTORY.md, `library/README.md`, `library/styles.md`, `library/narrative-five-stage.md`, `library/retention-first-three-seconds.md`, `library/model-adaptation.md`, and the category pages `FRM.md`, `CAM.md`, `LGT.md` and `SND.md`. Nothing else.

## The assistant's answer

**Summary.** Mode: TRAILER (a story with an emotional turn). Style: none; no registered style title fits a quiet maritime drama, so the look is built from general principles. Target: Seedance (untested guidance). Duration: 15 s editorial target. Reference: none supplied, so the keeper is described in words only.

**Techniques used.** Extreme long shot (MCO-FRM-0006), close-up (MCO-FRM-0003), dolly (MCO-CAM-0003), practical lighting (MCO-LGT-0007), silhouette lighting (MCO-LGT-0010), rack focus (MCO-OFX-0001), sound bridge (MCO-SND-0004). Opening approach: close detail. Five-stage frame applied.

**Timeline.**

| Time | Stage | Shot | Dominant action | Camera | Light and sound |
| --- | --- | --- | --- | --- | --- |
| 0 to 1 s | STOP | extreme close-up | a weathered hand turns a brass key in the lamp mechanism | static | warm lamp glow; a metallic click |
| 1 to 3 s | STAY | medium shot | the keeper, seventies, grey beard, navy wool sweater, looks at a printed notice taped to the wall | slow dolly in | practical desk lamp; wind outside |
| 3 to 8 s | FEEL | close-up | he runs a thumb along the lens glass of the great lamp | rack focus from his hand to his face | rotating beam passes across his face; low hum of the mechanism |
| 8 to 12 s | FINISH | wide shot on the gallery outside | he steps out and watches the beam sweep the dark sea | static | silhouette against the beam; waves rise in the mix |
| 12 to 15 s | SEND | extreme long shot | the lighthouse alone on its rock as the beam turns | static | moonlit blue; the hum carries over as a sound bridge, then stops |

**Final prompt (one block per shot, to paste in order).**

1. Extreme close-up of an old man's weathered hand turning a brass key inside a lighthouse lamp mechanism at night, warm amber glow, static camera, a single metallic click.
2. Medium shot of the same man, in his seventies with a grey beard and a navy wool sweater, standing in a small lighthouse room and reading a printed notice taped to the wall, slow dolly in toward him, light from a desk lamp, wind against the windows.
3. Close-up of the same man, grey beard, navy wool sweater, running his thumb along the thick glass lens of a large lighthouse lamp, focus shifts from his hand to his face as the rotating beam passes across it, low mechanical hum.
4. Wide shot on the outdoor gallery of a lighthouse at night: the same man, grey beard, navy wool sweater, steps out and stands still, silhouetted against the sweeping beam over a dark sea, static camera, waves louder.
5. Extreme long shot of a lone lighthouse on a rock at sea under moonlight, its beam turning slowly, static camera, cool blue tones, the mechanical hum fades to silence.

**Negative constraints.** No extra people; no change to the man's face, beard or sweater between shots; no readable text on the notice; no camera shake; no lens flares on the beam; no contradictory camera moves within a shot.

**Target-model caveats.** Seedance capabilities are untested here: the 15-second total is an editorial target, and the five shots may need to be generated separately and edited together. Sound is requested, not guaranteed; keep the sound notes for post-production if the tool produces no audio. Identity may drift between shots; compare each shot with shot 2.
