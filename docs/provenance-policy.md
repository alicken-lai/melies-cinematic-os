# Provenance and rights

Source rights default to `unknown`. Nothing in this repository upgrades that status on its own.

Store, for each local source:

- SHA-256 of the original bytes
- encoding and newline style
- logical line count
- line ranges for each row, section, template, and master
- a URL only when the owner or the source itself supplied it

SRC-001's public locator is `https://melies.co/cinematic-techniques`. SRC-002 contains an additional locator. The audit counts it and does not publish it.

Do not commit:

- `sources/private/`
- `build/private/`
- the root copies of the two raw inputs
- generated files that repeat unknown-rights wording

Public code and third-party content are separate rights questions.

Verified project-owned software is Apache-2.0 under owner decision D03. Verified project-owned knowledge and prompts are CC BY 4.0 under D04. See `docs/licensing-policy.md`.

Third-party sources stay `unknown`. D05 is pending. Pending is not publication permission, and unknown rights do not receive a license. See `docs/third-party-content-policy.md`.

Duplicate passages are classified as byte-identical, whitespace-equivalent, or materially different. Differing versions are retained. V17 is not preferred over V16.

Style skeletons may show the English identity labels from the owner handoff. Chinese titles and prompt bodies stay withheld.
