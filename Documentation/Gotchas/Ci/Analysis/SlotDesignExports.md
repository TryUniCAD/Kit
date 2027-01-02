# Slot design exports and code scanning

Importing a design class under its own name let SDK callers use it through the public module. The [Python analysis](https://github.com/TryUniCAD/Kit/actions/runs/53295743755/job/165050382209) on `c9e9a4cb2f3adb98323d75a6488ce061a672de61` flagged those three imports and an alias used only by other modules.

The public entry point checks the exact three design types before construction so a subclass cannot silently discard additional fields. The design module uses its own union when classifying the four slot constructions. Preserve the public import path when moving the classification function. The [export measurements](../../../Changes/Solidworks/Inspection/Parts/Curves/StandaloneSlotSketches.md#evidence) record the unchanged document bytes.
