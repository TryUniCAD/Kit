# Gap configuration recovery rehearsal

The offline rehearsal restores the pinned supervisor configuration set into a fresh private directory and verifies the restored bytes. It rejects missing, extra or tampered configuration entries and never writes to the live installation. The [operator reference](../../../../Reference/Research/Supervisor/GapRecoveryRehearsal.md) specifies the manifest, invocation and limits.

A synthetic process smoke exercised a complete five-file configuration, missing and tampered files, an extra file, an existing destination and a destination inside the live installation. The synthetic live guard remained unchanged. This does not establish operational rollback or CAD acceptance.

Task `GapRecoveryRehearsal` is owned by Codex and depends on PR #823. Its scope is the offline configuration rehearsal. Its exit requires a reviewed PR and a successful synthetic process smoke. Live rollback and recovery acceptance remain separate work.
