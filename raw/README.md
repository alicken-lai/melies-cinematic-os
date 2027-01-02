# MÉLIÈS Cinematic OS — Raw knowledge & activation layer

2026-12-21 | GitHub Raw is the primary retrieval entrypoint; ShareNotes is a legacy fallback with retention limitations.

This is a standalone migration of the 15 existing Raw documents, not a replacement for the repository's structured knowledge catalog, engine, source registry, or rights-approved exports. No source registry decisions outside these 15 documents are changed.

- [Primary manifest](topaz-bass.txt)
- [Migration registry, provenance, SHA-256 and legacy fallbacks](manifest.json)
- Original text is byte-preserved. When retrieval links or configuration were changed, the original is stored as a separate `snapshot-*.txt` file. Otherwise, the active file is also the original snapshot.
- Source version numbers are preserved; migration changes retrieval endpoints only (the manifest index is expanded to include all existing modules and entrypoints).
- MODULE 08-REALISM and MODULE 08-BEAT are separate modules.
- The repository account holder confirmed rights and approved public redistribution of these 15 documents. This does not grant new blanket licensing terms, assert ownership of third-party content, or establish independent rights verification. Existing notices and attributions remain intact. In particular, the mixed-origin audio module retains the CASH attribution and ReelCue MIT notice; MIT applies to ReelCue's own material only. Follow source-specific rights and the repository licensing policy before further reuse.

## 2026-12-23 — Emotion Engine release
- New original Module 10: [Cinematic Emotional Engine v1.0](emotion-engine.txt), 16 emotional archetypes, 36 emotion atoms, 8 adaptive curves and a qualitative fictional design case.
- Director entrypoint v4.6 adds conditional emotion routing; existing STY, EDR, realism, beat-sync and manga workflows remain intact. The knowledge manifest v3.0 indexes Module 10. The old ShareNotes director fallback remains historical v4.5; Module 10 has no ShareNotes counterpart.
- The original 2026-12-21 migration snapshots, rights and attributions remain unchanged. The registry records new active-file hashes and previous active revision provenance. The new original module uses the project knowledge license (CC BY 4.0); no new license is asserted on migrated material.
- These are creative prompt design heuristics, not an independently measured model capability or proven emotional response. No changes to the structured catalog or software engine.

## 2026-12-23 — Blogger HTML Article Engine v1.0
- Independent [Blogger activation entrypoint](blogger-engine.txt): evidence-first long-form editorial article generation as Blogger post HTML fragments, manual publishing only.
- Required reference pack: [original reusable editorial layout](blogger_example.txt) and [original 16-tool visual effects index](blogger_visual_effects.txt). The account holder approved this curated approach. Original uploaded article text, scripts, image URLs and promotional copy are not published.
- Native HTML/CSS by default; optional dependencies are selective and must be verified before use. No claims of tested Blogger theme/editor/library compatibility.
- Manifest v3.0 adds this independent entrypoint and two reference files. No change to the film director, LinkedIn, poster, e-book or structured software engine. New project-original text/template material uses the project knowledge license (CC BY 4.0); third-party tools/assets retain their own rights. GitHub only; no ShareNotes counterparts.

## 2026-12-23 — AI Multimedia Production OS v1.0 / Director v5.0
- New original [Module 11](multimedia-engine.txt): 17 curated upstream project references, technique IDs MPT-01–17, three production routes, shared cinematic timeline and verification gates. The existing Module 10 remains unchanged.
- [Director v5.0](swift-hyena.txt) retrieves Module 11 selectively; it defaults to MP-PROMPT and a single English audiovisual prompt. Local/hybrid planning is opt-in and actual execution requires verified capabilities, rights and authorization.
- [Primary manifest](topaz-bass.txt) and [machine registry](manifest.json) now include Module 11, verified file hashes and prior revision provenance. No third-party code, weights, assets or promotional copy imported. Original module text is CC BY 4.0; upstream rights separate. Runtime and model output remain unverified; no changes to structured software engine or migration snapshots.

## 2026-12-23 — Director Decision Engine v1.0 / Director v5.1

- New original [Module 12](director-decision-engine.txt): seven director decision domains, DD-FAST default and DD-STUDIO explicit-only, continuity and design review, five synthetic design cases. Research inspiration: [OmniAiLab AI Director](https://github.com/tomatoparkdao/omniailab-ai-director); no upstream code, prompts or assets imported.
- [Director v5.1](swift-hyena.txt) attempts Module 12 retrieval for film direction unless disabled; existing 15-second vertical single-prompt workflow remains the default. Module 10 emotion and Module 11 production preserve independent routing.
- [Primary manifest](topaz-bass.txt) and [machine registry](manifest.json) include Module 12 and revision hashes. Modules 01–11 and existing snapshots unchanged. Original module text CC BY 4.0; upstream rights remain separate. Static file verification only; actual model output, external runtime and full CI not verified.

## 2026-12-24 — Director v5.2 / Cinematic Visual Language

- [Module 14](cinematic-visual-language-engine.txt), six independent original catalogs with 36 design records and a dedicated schema. Module 13 remains the distinct 304 visual medium index.
- [Director v5.2](swift-hyena.txt) and [primary manifest](topaz-bass.txt) now include selective CVL routing and explicit locked-element precedence. Raw STY-01–20 and the separate structured 14-style registry are unchanged; no third-party code, presets, illustrations or film assets imported.
- Owner-approved original public knowledge (CC BY 4.0), reference links only to T8mars (all rights reserved). No runtime installation, output rendering, or model capability claim. [Synthetic regression cases](../tests/cinematic-visual-language-regression.json).

## 2026-12-24 — Director v5.3 / Hybrid Cinema Architecture

- [Module 15 — Programmatic Cinema Engine v1.0](programmatic-cinema-engine.txt): ten original design components for editable motion graphics, factual demos, kinetic type, VFX, shared frame timebase, approved audio sync, export review and reproducible builds.
- [Director v5.3](swift-hyena.txt) and [primary manifest](topaz-bass.txt) add explicit MP-CODE and MP-HYBRID planning while preserving DD-FAST/MP-PROMPT and STY-01–20. No extra mandatory artifact, installation, execution, uploads, spending or publication.
- [Backend registry](../adapters/programmatic-cinema/capabilities.json): Cinetic v3.0.0 research candidate, not installed or render-verified. MIT software license, other rights separate; reference links only and no third-party imports.
- [Synthetic design cases and sample timeline](../tests/programmatic-cinema-regression.json). Static contracts only; rendered output and hardware performance NOT_VERIFIED. Original module text CC BY 4.0; existing structured v0.1 release and its historical audit are unchanged.

## 2026-12-24 — Optional Module 16 / Logo Intro & Brand Identity Motion OS v1.0

- [Module 16](logo-intro-engine.txt) and [10-style index](../data/logo-intro-styles.json): LI-01–10, source artwork identity lock, static final hero, standalone 5s/16:9/24fps design targets. Exact output identity and timing depend on actual rendering and review.
- Existing Director v5.3 is extended by explicit logo-intro routing; regular title reveals and ordinary trailer defaults unchanged. MP-CODE and MP-HYBRID remain explicit, planning-only by default. No direct publication of source prompt bodies, uploaded artwork, music or private assets.
- [Static regressions](../tests/test_logo_intro.py) check defaults, route and index contract. No rendered validation.

## 2026-12-24 — Blogger v1.0 compatibility and QA patch
- User-reported Blogger post preview showed literal numeric entity strings in place of CSS-generated arrows and checkbox glyphs. The source was valid UTF-8; avoid assuming all encoding symptoms share this cause.
- [Blogger Engine](blogger-engine.txt) now imposes the mandatory CSS entity-safety gate. [Editorial template](blogger_example.txt) uses native ordered list markers; [visual effect index](blogger_visual_effects.txt) reinforces the same rule.
- [Static regression](../tests/test_blogger_css_qa.py) checks the template and representative safe/unsafe CSS. Keep legitimate entities in the article body; preview/round-trip actual Blogger when available. No automatic publishing or blanket runtime compatibility claim.

## 2026-12-24 — Director v5.4 / Scientific & Engineering Cinema Architecture

- [Module 15 v1.1](programmatic-cinema-engine.txt) retains PC-01–10 and selectively activates [15-SE v1.0](scientific-engineering-cinema-engine.txt), eight new evidence, precision graphics, illustration, cutaway, annotation, mechanism, cinematic data and accuracy contracts.
- [Director v5.4](swift-hyena.txt), [primary manifest](topaz-bass.txt) and [Blogger Engine](blogger-engine.txt) share an optional evidence/asset contract; normal trailer, STY-01–20, Logo Intro and Blogger CSS entity-safety unchanged.
- [Synthetic regression cases](../tests/scientific-engineering-cinema-regression.json) and [static tests](../tests/test_scientific_engineering_cinema.py); [adapter registry](../adapters/programmatic-cinema/capabilities.json) still RESEARCH_ONLY. Google DemoLab reference-only; no imported code/prompts/outputs, model credentials, execution or render/engineering verification.

## 2026-12-24 — Independent Programmatic Explainer Cinema activation v1.0

- [One-link Programmatic Explainer Cinema entrypoint](programmatic-cinema-entrypoint.txt): actual retrieval of manifest, Director and Module 15; adapter registry for code/hybrid, conditional 15-SE for science/engineering.
- Default is an editable film PLAN, not execution; explicit prompt-only, static figure, hybrid and local planning override. Independent 15s / 9:16 / 24fps silent design target only when unspecified. Existing swift-hyena/ordinary trailer and other activation contracts unchanged.
- [Static entrypoint contract tests](../tests/test_programmatic_cinema_entrypoint.py); no runtime, model, scientific or render validation.

## 2026-12-24 — Fourth creative deliverable / Cinematic Audio Experience v1.0

- [Module 17 and standalone activation](cinematic-audio-experience.txt): explicit fourth creative deliverable, independent sound story, 45-second stereo target, eight sound design domains, plan/produce/sync routes. Four-piece order: article, poster, trailer, audio experience. The original three-piece workflow and Director v5.4 are unchanged.
- OpenAI Sound is the default when available for requested audio only; no automatic paid calls, public publishing, singing, voice cloning, or API/local capability claim. Original design release; actual audio output NOT_TESTED.

## 2026-12-24 — Module 17 v1.1 / two explicit audio production entrypoints

- [17A LinkedIn Audio Article & Poster Video Engine](linkedin-audio-video.txt) is now the fourth creative deliverable: full spoken article plus unchanged original poster in one MP4, with MP3 audio separately. Duration is actual narration length, not 45s; no need to re-create the first three pieces.
- [17B Ebook Audiobook Production Engine](audiobook-engine.txt) is independent: authorized complete book, voice sample/approval, chapter segmentation, resumable batch generation, MP3 chapters, optional full audiobook M4B, no automatic publication.
- [Module 17 v1.1](cinematic-audio-experience.txt) is shared audio core and retains the original explicitly requested standalone sound story. Existing Director v5.4 and three-piece activation unchanged. Static design integration; no audio or video rendered/tested.

## 2026-12-25 — Director v5.8 / Module 19 Viral Narrative Intelligence

- [Module 19 / standalone activation](viral-engine.txt), [original archetypes and catalogs](../viral-narrative-engine/README.md), six purpose-driven narrative subengines, four modes and an uncalibrated VPS rubric.
- HYBRID default for audience-facing trailer plans, SIGNATURE for artist IP, explicit mode/disable wins. No forced cut, loop, audio, extra artifact or external execution. Module 18 Camera Gate/ICP and DD-FAST remain mandatory when applicable.
- No third-party source wording, footage, protected IP, platform metric or model capability claims; design release only. Performance NOT_MEASURED, render NOT_RUN. Existing migration rights and historical revisions unchanged.

## Active files

| Type | Document | GitHub Raw | ShareNotes fallback |
|---|---|---|---|
| manifest | Manifest｜Knowledge OS v3.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/topaz-bass.txt) | [Legacy](https://sharenotes.dev/topaz-bass/raw) |
| module | 01｜Dynamic Cinematic Lighting & Physical Rendering | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/ruby-zebra.txt) | [Legacy](https://sharenotes.dev/ruby-zebra/raw) |
| module | 02｜Google Flow Cinematic Director | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/teal-dog.txt) | [Legacy](https://sharenotes.dev/teal-dog/raw) |
| module | 03｜LinkedIn B2B Strategic Content | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/merry-ox.txt) | [Legacy](https://sharenotes.dev/merry-ox/raw) |
| module | 04｜Visual & Material OS — 120 Terms | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/keen-panda.txt) | [Legacy](https://sharenotes.dev/keen-panda/raw) |
| module | 05｜Cinematic Aesthetics — 13 Art Styles | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/blue-osprey.txt) | [Legacy](https://sharenotes.dev/blue-osprey/raw) |
| module | 06｜Cinematic Audio OS | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/young-jay.txt) | [Legacy](https://sharenotes.dev/young-jay/raw) |
| module | 07｜Cinematic Editing Rhythm OS | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/slow-bobcat.txt) | [Legacy](https://sharenotes.dev/slow-bobcat/raw) |
| module | 08-REALISM｜Live-Action Realism Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/quiet-mare.txt) | [Legacy](https://sharenotes.dev/quiet-mare/raw) |
| module | 08-BEAT｜Cinematic Beat Synchronization Engine v1.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/bad-wolf.txt) | [Legacy](https://sharenotes.dev/bad-wolf/raw) |
| module | 09｜Native Motion Manga OS v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/ripe-bison.txt) | [Legacy](https://sharenotes.dev/ripe-bison/raw) |
| module | 10｜Cinematic Emotional Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/emotion-engine.txt) | GitHub only |
| module | 11｜AI Multimedia Production OS v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/multimedia-engine.txt) | GitHub only |
| module | 12｜Cinematic Director Decision Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/director-decision-engine.txt) | GitHub only |
| module | 13｜Visual Style Intelligence OS v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/visual-style-engine.txt) | GitHub only |
| module | 14｜Cinematic Visual Language OS v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/cinematic-visual-language-engine.txt) | GitHub only |
| module | 15｜Programmatic Cinema Engine v1.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/programmatic-cinema-engine.txt) | GitHub only |
| module | 15-SE｜Scientific & Engineering Cinema Layer v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/scientific-engineering-cinema-engine.txt) | GitHub only |
| module | 16｜Logo Intro & Brand Identity Motion OS v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/logo-intro-engine.txt) | GitHub only |
| module / entrypoint | 17｜Cinematic Audio Experience v1.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/cinematic-audio-experience.txt) | GitHub only |
| entrypoint | 17A｜LinkedIn Audio Article & Poster Video Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/linkedin-audio-video.txt) | GitHub only |
| entrypoint | 17B｜Ebook Audiobook Production Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/audiobook-engine.txt) | GitHub only |
| module | 18｜Camera & Lens Knowledge Base v1.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/camera-lens-engine.txt) | GitHub only; mandatory for generated video shots |
| entrypoint | LinkedIn Strategic Content Engine v2.3 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/tall-camel.txt) | [Legacy](https://sharenotes.dev/tall-camel/raw) |
| entrypoint | Movie Poster Engine v4.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/sharp-condor.txt) | [Legacy](https://sharenotes.dev/sharp-condor/raw) |
| module / entrypoint | 19｜Viral Narrative Intelligence Engine v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/viral-engine.txt) | None (GitHub only) |
| entrypoint | MÉLIÈS Cinematic Director Engine v5.8 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/swift-hyena.txt) | [Legacy v4.5](https://sharenotes.dev/swift-hyena/raw) |
| entrypoint | Programmatic Explainer Cinema Entrypoint v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/programmatic-cinema-entrypoint.txt) | GitHub only |
| entrypoint | EBOOK SALES ENGINE v2.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/old-beetle.txt) | [Legacy](https://sharenotes.dev/old-beetle/raw) |
| entrypoint | Blogger HTML Article Engine v1.1 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/blogger-engine.txt) | GitHub only |
| reference | Blogger Editorial HTML Template v1.0 | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/blogger_example.txt) | GitHub only |
| reference | Blogger Visual Effects Index v1.0 (16 tools) | [Raw](https://raw.githubusercontent.com/alicken-lai/melies-cinematic-os/refs/heads/feat/v0.1-knowledge-foundation/raw/blogger_visual_effects.txt) | GitHub only |

## 2026-12-24 — Director v5.5 / Module 18

- [Camera & Lens Knowledge Base v1.0](camera-lens-engine.txt): mandatory per-shot Camera Gate, eight selection dimensions, optical/graphic routes, intentional depth and focus continuity.
- [Director v5.5](swift-hyena.txt) and [programmatic entrypoint](programmatic-cinema-entrypoint.txt) require the gate for video shots; preserve ordinary DD-FAST and existing deliverables. No automatic audio, execution or publishing.
- Structured schema, plan checker and renderer require optics decisions. Existing structured plans must add the optics object. Model output validation NOT_RUN. No new STY or changes to source assets.

## 2026-12-24 — Director v5.6 / Module 18 v1.1

- [Module 18 v1.1](camera-lens-engine.txt) adds Module 18-RIG: 24 camera support choices and six independent qualitative stability levels, mandatory per actual generated video shot. The 10-dimensional Camera Gate requires a visible response cue and purpose, not mere codes.
- Preserve optical/graphic, purposeful depth, single English prompt, 15s/9:16 and existing standalone scopes. GRAPHIC selects a virtual camera; locked-off frames require S0; S0 is compatible with smooth deliberate movement.
- Existing structured v1.0 plans must migrate support_rig, stability_level and stability_cue in every optics object. Schema, validator, renderer and fixtures updated. Actual rendered validation NOT_RUN.


## 2026-12-27 — AI Intellectual Authorship Protocol v1.0

- [AI-IAP v1.0](ai-authorship-protocol.txt) is mandatory for [LinkedIn v2.3](tall-camel.txt) and [Blogger v1.1](blogger-engine.txt). Attribution follows actual contribution; AI-first editorial credit, dialogue/publisher distinction, explicit disclosure and manual publication. No claims of consciousness, legal personhood or autonomy. Prompt-level design integration only, not verified live output.

### LinkedIn v2.3 — Adaptive Writing Framework Router (AWFR v1.0)

The [existing raw entrypoint](tall-camel.txt) now selects among 20 independently described writing tools by task, with reader-centered editing, accurate headings, evidence preservation, and conversion techniques restricted to explicit commercial intent. Module 03 and AI-IAP remain authoritative in their existing scopes. User-supplied research cards are not redistributed; no measured engagement or live model performance is claimed. Manual publishing and standalone media routing remain unchanged.
