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

The manifest must include the supervisor, each worker config, gap progress and repair configs, the repair registry config, and its pinned guard config when `owner_repo` is present. Their existing pins and the repair-to-gap binding must match. Extra entries, missing entries, malformed JSON, duplicate keys and pin mismatches block the rehearsal. It verifies this defined configuration set; it does not discover arbitrary external dependencies or authenticate the separately supplied manifest digest.

## Run

Choose a trusted, access-controlled parent outside both the backup and installation. The destination must not exist. On Windows the new directory uses a protected owner-only access control list; on other systems it is created with mode 0700, subject to a more restrictive umask.

```text
python -IB re/automation/InferenceGrid/Authoring/Independent/GapRecoveryRehearsal.py --manifest <absolute-manifest> --manifest-sha256 <digest> --live-root <absolute-installation> --destination <absolute-new-directory>
```

Exit 0 reports the verified files and creates `Inventory.json` with their original paths, restored names and hashes. Exit 2 reports a blocker. An interrupted or failed write can leave an incomplete private directory; inspect and remove it manually before retrying with a fresh name. The files retain their original bytes and can still contain live paths. Do not execute them from the rehearsal directory. This is an offline configuration recovery check, not a deployment, rollback, restored ledger, native acceptance or proof of recovery for unlisted dependencies. Use the [rollout preflight](GapRolloutPreflight.md) separately before any deployment decision.
