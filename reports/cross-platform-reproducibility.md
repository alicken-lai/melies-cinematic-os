# Cross-platform reproducibility (D20)

## Policy

- Project-owned text, including every generated JSON, Markdown and text export, is UTF-8 with LF line endings and a final newline. `engine/jsonio.py` writes canonical JSON (sorted keys, two-space indent, `ensure_ascii=False`) and converts CRLF to LF in text.
- `.gitattributes` sets `* text=auto eol=lf`. The `eol` attribute overrides `core.autocrlf`, so a Windows clone checks out the same bytes as a Linux CI runner.
- Archives, images, PDF, video and font files are `binary` and are never converted.
- `sources/private/**` is `-text`. Those raw sources are gitignored; if git ever examines one, its original bytes are kept. SRC-002 and SRC-003 are CRLF files and stay CRLF; their registered SHA-256 values still match.
- Historical review packages under `build/review` are gitignored binaries and are never rebuilt.

## Four different hashes

| Hash | What it covers | Where it is used |
| --- | --- | --- |
| Git blob id | SHA-1 of the normalized object stored in Git (LF content) | Git history; independent of the checkout setting |
| Checkout file SHA-256 | The bytes on disk after checkout | `reports/release-manifest.json` per-file digests and the clean-environment copy |
| Canonical content SHA-256 | Canonical JSON of a parsed record (`content_sha256`, `stable_record_sha256`, `component_sha256`) | Review-event binding; independent of newlines and key order on disk |
| Detached manifest SHA-256 | The bytes of `reports/release-manifest.json` | `build/evidence/release-manifest.sha256`, outside the manifest |

Before D20, a clone made with `core.autocrlf=true` produced CRLF files, so their checkout SHA-256 no longer matched the release manifest even though the Git blobs and the canonical content hashes were unchanged.

## Renormalization audit

`git add --renormalize .` was evaluated in a fresh clone of the repository at the PB-002G head, file by file, before anything was committed:

| Clone setting | Files with CRLF before the attributes | Files with CRLF after | Blobs changed by renormalization | Checkout bytes differing from the stored blobs |
| --- | --- | --- | --- | --- |
| `core.autocrlf=true` | 227 of 227 | 0 | 0 | 0 |
| `core.autocrlf=false` | 0 of 227 | 0 | 0 | 0 |

Every tracked blob was already LF, so the attributes change no stored content; they change only what a CRLF-converting checkout writes. The checkout SHA-256 of every file was identical between the two settings after the attributes were applied. No renormalization commit is needed.

## Automated checks

`tests/test_pb002h.py` builds throwaway repositories and checks:

- identical LF checkouts under `core.autocrlf=true` and `false` with the project attributes, with Traditional Chinese content intact and archives byte-identical;
- without attributes, `autocrlf=true` changes checkout bytes while the Git blob id and the canonical content hash stay the same, and a blob id is not a SHA-256 of the file;
- `sources/private/**` resolves to `text: unset`;
- CRLF input is written back as canonical LF UTF-8;
- every tracked file in this checkout is LF in the index and in the working tree.

The release audit separately rebuilds the public export twice and compares every byte, and runs the public test suite in a clean copy that contains no private sources.
