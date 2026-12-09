# Original knowledge architecture

MÉLIÈS Cinematic OS keeps the source taxonomy in `knowledge/taxonomy.json`. The independent taxonomy is `knowledge/original/taxonomy.json`. It has 18 categories and may grow. Its identifiers use the `MCO-` namespace, for example `MCO-CAM-0001`.

## Layers

Each original record separates three layers:

- General filmmaking knowledge: the bilingual definition and technical principles.
- An AI-generation heuristic: the English prompt and negative constraints. This is not model evidence.
- Empirical model evidence: empty in this pilot. Google Flow remains `capability_unverified`.

## Publication

`publication_blockers` refuses a record that lacks provenance, research evidence, technical review, a resolved originality status, approved rights, approved publication, a CC BY 4.0 license, or human review. An agent draft cannot pass on its own.

Public search reads approved source records plus original records that pass that gate. The pilot has no such record, so public retrieval does not return MCO ids. Private search can see the drafts when `--private` is set.

Pending text is not copied into `dist/techniques.json`. That file carries counts only. The counts for 100, 250, 500, and 1,000 techniques are later targets, not results.

## Provenance

Research sources live in `research/source-registry.json`. Private source labels are not written into mapping exports. An overlap check may store a private technique id next to an MCO id. It does not store the source wording.

Style compatibility on these drafts is unreviewed. Candidate lists are empty rather than filled with guesses.
