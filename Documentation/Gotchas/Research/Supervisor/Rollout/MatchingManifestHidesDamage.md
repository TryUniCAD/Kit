# A matching manifest can hide damaged files

The name of a runtime backup identifies its manifest. Damage to a file inside the backup leaves that name unchanged. A new copy with the same manifest used to be discarded.

Check the manifest and each file before reusing the directory. Move a damaged directory aside and install the new copy. The [deployment check](../../../../Changes/Research/Supervisor/Rollout/DeployStagedGeneration.md) checks every file in `damagedcopy`.
