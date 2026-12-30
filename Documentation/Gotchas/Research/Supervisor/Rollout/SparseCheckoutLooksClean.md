# A sparse checkout reports missing files as clean

The supervisor and the reader can use the same revision and the same checkout folder. The supervisor pack contains only `re/automation`. `git status -- src` returned nothing for that checkout, although `src` was absent, because git marks such files with `skip-worktree`. The reader was accepted without its source.

An empty status does not prove that a file exists. Require the tag `H` from `git ls-files -v` for each expected file. Build a shared checkout from the packs of both roles.
