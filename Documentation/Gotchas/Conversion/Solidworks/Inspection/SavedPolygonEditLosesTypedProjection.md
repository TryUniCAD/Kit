# Saved polygon edits can lose typed projection

## Expectation

A newly authored seven-line blind boss remains fully decoded after a driving-depth edit, save and fresh reopen.

## Actual behavior

The campaign's independently native-built controls passed their initial semantic comparisons.
Their saved edits retained correct geometry in SOLIDWORKS but failed reader comparison.
For the first source, SOLIDWORKS measured an exact depth of 10.703 mm.
The reader exposed the displayed 10.7 mm value instead.
It also represented the closing line as unavailable native spline geometry and lost the saved body's numerical projection.
The original and edited Kit-generated candidates passed their own edit and reopen checks.

The first failed file reaches the typed prism binder, then raises `KeyError: BODY_MATCH` during saved body association.
The typed projection catches that exception and returns the earlier incomplete model.
This fallback loses the exact typed depth and complete line-loop projection together.
The legitimate absence condition for this saved body attribute still needs a proven rule.

## Workaround and evidence

Retain the failed edited file and preserve every unavailable or failed check.
Do not treat matching initial geometry as saved-edit acceptance.
Run the existing deterministic file-scope inference with independent native controls.

The retained first failed input has SHA-256 `0a586ffa0954d8fbf01d820246e9f17957c35752beea8543fed547da72165846`.
Inference recovered `0.010703000000000002` m at offset 10456 in `Contents/Config-0-ResolvedFeatures`.
Its generated raw scalar reader remains research evidence.
The public-reader replay reported `no_verified_patch`.
Complete typed sketch and body recovery remain unfinished.

See the [campaign change entry](../../../../Changes/Research/Automation/SolidWorksSerialTen.md).
