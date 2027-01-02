# Pinned gap configuration backup

`GapRecoveryBackup.py` creates a private backup from an independently pinned manifest and exact original configuration files. It checks the complete configuration graph through the offline rehearsal and rechecks the manifest, originals and copied bytes before publication. Legacy repair settings may omit `registry_sha256` when the manifest separately binds the same registry path to an independently established digest. Original configuration bytes remain unchanged. The [operator reference](../../../../Reference/Research/Supervisor/GapRecoveryRehearsal.md) gives the schema and commands.

The rehearsal reports `config_only_verified` because it does not establish rollout preflight or operational recovery. A synthetic process smoke exercised legacy backup and restore, byte preservation, and rejection of mismatched registry paths and pins, partial or extra sets, and changed source bytes. No live configuration, private validation data, native application or paid call was used.

Task `GapRecoveryBackup`, owner Codex, depends on PR #865. Scope: offline backup creation and legacy registry binding. Exit: reviewed delivery and synthetic process smoke. Live recovery and rollout acceptance remain separate.

Backup publication uses a non-replacing rename on Windows and Linux. Linux requires libc and filesystem support for `renameat2` with `RENAME_NOREPLACE`. The command refuses publication where an exclusive rename is unavailable.

A Windows Python 3.14 process smoke verified exact backup bytes and a competing process creating the destination immediately before rename. The competing directory survived, the command returned exit 2, and the staging directory was removed. Local verification covered Windows.
