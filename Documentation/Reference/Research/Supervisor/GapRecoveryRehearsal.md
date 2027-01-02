# Gap configuration recovery rehearsal

`GapRecoveryRehearsal.py` restores a pinned backup of supervisor configuration into a new private directory and checks every restored byte. It does not start a supervisor or modify the installation. Keep the existing stop fence and live ledgers in place.

## Prepare a backup

Put the backed-up JSON files in one directory with a manifest. Each file entry has the original absolute path, its simple backup filename and the SHA-256 of its exact bytes. The `supervisor` path must name `Guard/SupervisorConfig.json` under the live root. Pin the manifest bytes separately and retain that digest outside the backup. For example, the following is a schema sketch; replace all paths and digests with real values and list every referenced configuration:

```json
{
  "supervisor": "C:/installation/Guard/SupervisorConfig.json",
  "files": [
    {
      "original": "C:/installation/Guard/SupervisorConfig.json",
      "backup": "supervisor.json",
      "sha256": "<64 lowercase hex characters>"
    }
  ]
}
```

The manifest must include the supervisor, each worker config, gap progress and repair configs, the repair registry config, and its pinned guard config when `owner_repo` is present. Their existing pins and the repair-to-gap binding must match. For a legacy repair config without `registry_sha256`, independently establish the registry digest and add `"registry_binding": {"path": "<absolute registry path>", "sha256": "<digest>"}` to the manifest. The path must resolve to the repair config's `registry_config`; if the repair config also has a pin, both pins must agree. Never derive the trusted digest merely from the bytes being backed up. Extra entries, missing entries, malformed JSON, duplicate keys and pin mismatches block the rehearsal. It verifies this defined configuration set; it does not discover arbitrary external dependencies or authenticate the separately supplied manifest digest.

Create the backup from the pinned manifest and the exact original files with:

```text
python -IB re/automation/InferenceGrid/Authoring/Independent/GapRecoveryBackup.py --manifest <absolute-manifest> --manifest-sha256 <digest> --live-root <absolute-installation> --destination <absolute-new-backup-directory>
```

The command checks the complete set with the rehearsal, rechecks source and backup bytes, then publishes the private directory. It preserves the manifest and configuration bytes without modifying the installation. Keep source files stable until publication and retain the independent manifest digest outside the backup. A failure leaves no published backup; a process interruption can leave a private temporary directory in the destination parent.

Use a private destination parent on Windows or Linux. Linux requires libc and filesystem support for `renameat2` with `RENAME_NOREPLACE`. If another process creates the destination before publication, the command returns exit 2 and preserves that directory.

## Run

Choose a trusted, access-controlled parent outside both the backup and installation. The destination must not exist. On Windows the new directory uses a protected owner-only access control list; on other systems it is created with mode 0700, subject to a more restrictive umask.

```text
python -IB re/automation/InferenceGrid/Authoring/Independent/GapRecoveryRehearsal.py --manifest <absolute-manifest> --manifest-sha256 <digest> --live-root <absolute-installation> --destination <absolute-new-directory>
```

Exit 0 reports `config_only_verified` and creates `Inventory.json` with the original paths, restored names and hashes. This status does not mean rollout preflight passed. Exit 2 reports a blocker. An interrupted or failed write can leave an incomplete private directory; inspect and remove it manually before retrying with a fresh name. The files retain their original bytes and can still contain live paths. Do not execute them from the rehearsal directory. This is an offline configuration recovery check, not a deployment, rollback, restored ledger, native acceptance or proof of recovery for unlisted dependencies. Use the [rollout preflight](GapRolloutPreflight.md) separately before any deployment decision.
