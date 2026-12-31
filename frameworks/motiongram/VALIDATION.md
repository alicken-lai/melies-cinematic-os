# MOTIONGRAM v0.1 Micro-PoC validation
- Base commit: a3ca6429f12fe0a1fb558fdcbfbcebdba2880152 (Director v5.8.4).
- New Director v5.8.5; Module 18 v1.2 unchanged in core schema and gate; independent motion refinement.
- Source coverage: three user images inspected; 50 candidates mapped; 16 reuse, 10 parameters, 5 existing modifiers, 12 compounds, 6 extensions, 1 alias. CTA 120/10 families, CVL 36/6 catalogs, CINEGRAM 18 operators, Module 18 ten dimensions reviewed.
- `python -m unittest discover -s tests -p 'test_motiongram.py' -q`: 31/31 PASS.
- `python -m unittest discover -s tests -p 'test_camera*.py' -q`: 22/22 PASS after correcting live camera-asset manifest hashes (pre-existing drift in topaz-bass.txt and engine/rights.py; those files themselves unchanged).
- Existing release-manifest.json is a historical/stale whole-tree seal, not reissued as a new full release. Full repository validation/pytest not run; pytest not installed and baseline release manifest does not cover current tree. Only targeted checks are claimed.
- No real film/model API, Blender, cross-project adapter execution, audio synthesis or measured anti-fixation benefit. Budget NT$0. User images not committed.
