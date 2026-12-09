# First public batch technical review (PB-002F)

This report lists which mandatory corrections were applied to each of the ten records and the hashes of the final versions.
It is not a review decision. PM technical recommendations on the previous version are recommendations only and need re-review against the final hashes below.
No review event has been recorded. All technical, rights, and publication statuses stay pending.

| ID | Name | Prior PM recommendation | L1 SHA-256 | L2 SHA-256 |
| --- | --- | --- | --- | --- |
| MCO-CAM-0001 | Pan | approve_l1_subject_to_final_corrections | 37829daa765b66c1ca10efdb97d44598480e1e033d75f6af8009e9d339c999c2 | ab1719c470e88950825a9dd416582dc12d326e5d417c8ace0a70e75b0f6d32f0 |
| MCO-CAM-0002 | Tilt | approve_l1_subject_to_final_corrections | d9ee2aea164771ef2677975c6d384cd31d2fa22d3a644cc18d23d7cfcf34b0ea | 9780f53671f411ef4815ee6a4a1fb47930c501d1984fc08f604aa148828a9320 |
| MCO-CAM-0003 | Dolly | approve_l1_subject_to_final_corrections | ff5519d54ba0ea55c6e65e21c35d09939cbdca9c6b7ef1e2df64b55d792d5343 | 50b1c79cf1ae4f3bf299459345f6c49ed15a3011f894bc24c691708ab111ad98 |
| MCO-CAM-0005 | Zoom | revision_required | 74c2cf4e9fc27cb8360d17e3c3c728ba5c7436ed6222e2a870f5209bbf59fe82 | 61336ec1fc3c137c7647a6210841fa7e0d8b68c43c4a3fdccbb303dcf2366711 |
| MCO-FRM-0003 | Close-up | approve_l1_subject_to_final_corrections | 1ff902ba1f41d67968664cc97576a22e5270f757ea1bd4206830d4e719b31edb | d6e5e5eb40989447a2fa00b27352c70160c8b698702af761072bdacf6213877f |
| MCO-FRM-0002 | Medium shot | approve_l1_subject_to_final_corrections | f3f0719fe69d98f0ed2d41813fadadc766e1df8cc141e17014154d493ad4393c | 4234674603de3cbecb88aac16e5e4ccc48d8d0c4220619605ef1ebdd419994a3 |
| MCO-FRM-0001 | Long shot | revision_required | ab007591181abf19650d672e63ce65088091abbccb2758daa859d60305751469 | 027e687ebfd974c10ccd69522043ef765022371943dec04f31a5e018b455904b |
| MCO-OPT-0001 | Depth of field | revision_required | 86c3890cd694046225d0aadff01bc8a01a846258666fd9a703545acfb281c08b | 9bf90d456c0ad4594fd6eb92d890e37bff900c24fce65eadc0234cac04cee403 |
| MCO-OFX-0001 | Rack focus | approve_l1_subject_to_final_corrections | 462465e44cec6c2f0bb391ade68aba13af7007fc5dd8555f250ebfedcbe57b50 | 918a36e5419ddbb1c086462644b3bb99e6ae5e8c744c174c3b30926a5dcc6b2d |
| MCO-ANG-0003 | Eye-level angle | revision_required | 27dcc6ddef225918dec323f0f39142c024a4dbbacd0825ea90e2650265a18f10 | 6f064fa8478d2e1b625f85568d39364c3fd595f131ad409e0624e7790299ac10 |

## Corrections applied

- Pan: removed the horizon-slides-sideways implication, described changing horizontal composition and rotation in place.
- Tilt: separated the direction of viewing motion from the rotation axis and removed the vertical-lines claim.
- Dolly: described viewpoint displacement and conditional parallax, any path, and the difference from a zoom.
- Zoom: separated focal length, field of view, and magnification from viewpoint-dependent perspective.
- Long shot: separated full-figure framing, extreme long shots, and establishing views.
- Close-up: shallow focus and a blurred background are optional.
- Depth of field: acceptable sharpness (circle of confusion), comparison conditions, and focus-distance assumptions.
- Eye-level angle: removed the horizon requirement, defined subject-relative height, separated height from facing direction.
- Medium shot and Rack focus: kept the valid definitions, reviewed the optional constraints, improved the prompts.
- All ten: the verification caveat moved from the prompt into prompt_caveat, and a second prompt was added.

Model effects remain untested and heuristic. No L3 evidence exists, which does not block L1.
