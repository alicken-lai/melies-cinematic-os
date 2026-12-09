# Action cinema architecture

Action planning sits beside the existing shot plan. It does not replace camera checks, style selection, retrieval, or the publication gate.

An action sequence is a fictional staged plan. It names a duration, characters, props, geography, and beats. Each beat has a start, an end, a visible action, a staged reaction, continuity, camera, light, environment, and sound. The validator rejects timeline gaps, overlaps, unknown identities, unexplained place changes, and contradictory camera moves. A beat of two or three seconds is optional.

`engine.action.render_action_prompt` writes a deterministic planning prompt. A valid plan is not evidence that a video model can generate the shot. Model capability stays `capability_unverified` until this repository has local evidence.

The first three seconds of the synthetic fixture are a readable bow. The five narrative labels STOP, STAY, FEEL, FINISH, and SEND are a heuristic. Existing technique retrieval and style selection remain available to the caller. This module does not call a model.
