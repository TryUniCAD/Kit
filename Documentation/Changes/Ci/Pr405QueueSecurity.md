# PR 405 queue security repair

Candidate `5ffb7813230e5157b0105727353a0dab26ac6cfb` failed Python CodeQL with five findings outside the native dispatch change.

The legacy appearance child now reads its JSON request from standard input and writes only fixed `Definition.bin` and `Properties.bin` names in the parent-selected output directory. The parent retains its existing request and output arguments. No file paths cross the child command-line boundary. Fresh-process replay, scalar editing and malformed-request refusal remain in the complete suite.

Review slot selection uses a public slot name. Credential persistence validates that public name against the exact supported grammar before passing the name to `gh secret set`. Credential contents remain supplied through standard input. This incorporates the bounded repair from `621282fb5dfc7c9e781a7b2f62001f9da342a210`.

Verification: the failure is recorded in [the candidate job](https://github.com/TryUniCAD/Kit/actions/runs/46471019762/job/142033712748). Current-head PR CI, configured approval and fresh merge-group security acceptance are pending. Native CAD acceptance is unchanged and unclaimed by this repair. Project synchronization remains pending because project access is unavailable.
