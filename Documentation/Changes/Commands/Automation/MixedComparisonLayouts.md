# Mixed comparison layouts

`kit compare LEFT RIGHT` checks both complete directory trees before choosing its default input pattern.
A `document.json` no longer causes differently named JSON exports elsewhere to disappear from comparison.
Mixed layouts refuse with exit 1 and request an explicit `--pattern` before creating the comparison output.

For folders containing `document.json`, automatic omission is limited to untyped JSON objects named `receipt.json` or `summary.json`.
Each sidecar is bounded to 1 MiB, and the total observed sidecar size is bounded to 32 MiB.
Linked sidecars, malformed objects, tagged codec records and other JSON filenames require an explicit selection.
The existing 100,000-entry discovery budget applies across both trees.
Without `document.json`, the default remains `*.json`.

Use `--pattern '*.json'` when every JSON file is a decoded document.
Use `--pattern document.json` when you intentionally select only the decoder document layout.
Files still pair by relative path; selection does not establish semantic or native acceptance.

Process coverage includes different and missing exports, nested document layouts, codec documents named `receipt.json`, explicit selection and source preservation.
The cases are in the existing comparison suite and shared merge-queue execution path.
Remote execution remains required; no local tests or native application acceptance are claimed.
