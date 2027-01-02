# Mixed feature owners can lose their common fields in mypy

Planes, sketches and feature steps each expose `id` and `name`. Unpacking their sequences into one unannotated tuple let mypy infer their common parent `ModelBase`, which declares neither field. [The axis candidate](https://github.com/TryUniCAD/Kit/actions/runs/53248829143/job/164901112495) failed at both lookups.

Keep the concrete owner union in the tuple annotation as in [CheckAxisIds](../../../../src/convert/adapters/solidworks/Core/Preparation/JoinedAxis/CheckAxisStep.py). This retains typed access to both properties without adding broad attributes to the common base.
