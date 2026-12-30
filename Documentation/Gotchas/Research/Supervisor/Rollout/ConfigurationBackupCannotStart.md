# A configuration backup alone cannot start the supervisor

The configuration rehearsal reports `config_only_verified` for every file that the supervisor configuration names. The supervisor also requires the exact bytes of `Guard/Status.json`, because `snapshot` pins them. The configuration backup does not contain this file. A restored supervisor without it stops at once.

The source checkout has two similar traps. A hand-selected list of modules missed `NativeAcceptance`, and the supervisor failed on import. A checkout without `core.longpaths` lost one deep evidence file on Windows, and the revision check refused it.

Back up `Status.json` with the work store. Pack the `re/automation` tree and the ignore files above it, and set `core.longpaths` in the restored checkout. Start the supervisor from the restored files to prove a backup.
