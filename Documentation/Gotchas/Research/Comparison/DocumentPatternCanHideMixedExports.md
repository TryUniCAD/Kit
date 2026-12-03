# A document filename can hide mixed exports

## Expectation

Automatic folder comparison considers every decoded document unless the user selects a narrower pattern.

## Actual behavior

PR #457 initially selected `document.json` immediately after finding one matching filename in either tree.
Differently named exports could then be omitted from both comparison inputs, allowing a false equality result.
The [current-head review](https://github.com/TryUniCAD/Kit/pull/457#pullrequestreview-6175515599) identified this selection defect.

## Workaround

The shortcut now checks both complete trees and refuses mixed layouts unless `--pattern` is explicit.
Only bounded untyped receipts and summaries are omitted automatically.
Use `--pattern '*.json'` for document-only folders, or select `document.json` intentionally when keeping decoder sidecars.
See the [behavior and verification record](../../../Changes/Commands/Automation/MixedComparisonLayouts.md).
