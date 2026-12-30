# A saved face can have different persistent reference bytes

A byte comparison would have rejected all 44 positive P04 support observations on 2026-12-30.
In the [licensed comparison](../../../../../Changes/Research/Controller/Admission/PairedSourceReplay.md#check-the-cut-at-four-history-stages), SOLIDWORKS resolved each archived reference at four stages of each of eleven parts.
The original face matched the newly observed support in every case. The five other boss faces stayed distinct.
None of the 264 archived byte arrays equaled the newly obtained support bytes.

[SOLIDWORKS documents](https://help.solidworks.com/2026/English/api/sldworksapi/SolidWorks.Interop.sldworks~SolidWorks.Interop.sldworks.IModelDocExtension~GetPersistReference3.html) that a persistent reference's internal representation can change.
The measurements do not identify the cause of the byte differences.

Keep the reference scoped to the exact saved part. Resolve it with `GetObjectByPersistReference3` and check its return state.
Compare the entities with `IsSame` and their references with `IsSamePersistentID`.
Check the owning feature and the other boss faces. Compare area at the same history stage.
Keep raw identifiers with the operator and use hashes for file integrity only.
