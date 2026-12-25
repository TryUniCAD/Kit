# A void hold outlived every accepted repair

**Expectation:** an accepted repair releases its recipe, so the owner captures it again.

**Actual behavior:** a recipe whose role was voided twice was held from the void rows alone. Those rows had no expiry. An accepted repair retired the charge and was marked as used, but the hold stayed. `boundary-boss` and `boundary-cut` consumed over 160 accepted repairs each without one new capture, while the unchanged hold kept producing repair tickets.

**Workaround:** `Retire` in `RegistryQualification.py` moves the void rows of a repaired recipe to `void_released` in the same transaction that records the repair. A void without a later repair still counts, so two new voids hold the recipe again.

On a copy of the live ledger, one repair naming the 15 held recipes left both boundary recipes held before the change. After it, all 15 were released, and the same repair released nothing a second time.
