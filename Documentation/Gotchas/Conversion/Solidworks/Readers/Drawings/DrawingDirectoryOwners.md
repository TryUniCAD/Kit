# A drawing directory can list one part for several views

## Expectation

A drawing with two saved views has two external model rows and each supplies the selected configuration.

## Observation

The [12 saved directories](../../../../../../re/solidworks/SheetInventory/SavedDirectories.json) each contain one unconfigured kind 2 part. In the two-sheet controls, the same part occurs once per sheet in the independent view index. The standard view control has four views. All 21 indexed paths across the corpus match the corresponding saved directory members. A positional pairing would drop owners or attach the wrong configuration.

## Handling

Join the full saved model path to the directory, retain every sheet and view owner, and read each configuration from that view's own index entry. Do not combine parts by basename. The [same-name case](../../../../../../tests/Convert/Solidworks/Drawing/LinkTests.py) varies only the directory of one indexed model and supplies two independent directory members.
