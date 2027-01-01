# Validation (2027-01-01)
- 22 independent stdlib unittest cases PASS (invalid beta includes four subtests).
- Original fixture: engine plan-check PASS, 360 editorial frames; capability unverified unchanged.
- Four CPU Cycles images: 640x360, 48 samples, fixed seed 17, no denoising (installed Blender lacks OIDN). Visual inspection done. EVIDENCE.json includes image SHA-256, display-luma contrast/edge proxy and analytic outputs.
- A→B: near/mid/far contrast decreases 21.4% / 24.3% / 30.5% relative to their own baseline. A→C: near/mid/far edge-gradient change -24.9% / +0.02% / -16.4%. This is evidence for the two controlled local renderer factors, not a photographic-likeness score. C and D keep focus on middle target. D combines the two factors; no uniform blur/overlay.
- Baseline repository release verifier has 63 historical errors including unclassified paths, stale release path inventory and hash drift. Existing pytest dependency unavailable; full pytest suite NOT_RUN. Do not claim overall release PASS. This is a review candidate, not merged production.
- Generator A/B/C/D on same model/seed/reference, live-action/video, human blind evaluation, sensor/perception accuracy, external model integration NOT_RUN. Technical target is geometry/control isolation; synthetic materials are intentionally simplistic.
- No paid calls, private source import, model execution, music, or added timeline. No claim of external memory sync unless independent ingress verification succeeds.
