# The radial driver changes owner when exporting a pocket for editing

## Expectation

Keep every dimension owner unchanged when removing system features from the history.

## Actual behavior

A full [generated read](../../../../../../re/solidworks/measurements/2026/GeneratedPocketSolids01.json) uses a separate sketch feature as the owner of the radial D1. The editable projection omits those sketch steps.
The stock and cut each own another D1. Matching by display name can bind the wrong depth, and keeping the old profile step would leave an unresolved reference.

## Workaround

Retain the parameter ID and assign only the radial driver to the circle sketch itself.
Keep the stock and cut drivers on their extrusion steps, preserve the existing sketch relations and leave the free circle without a size driver.
For a combined edit, apply the complete ID map before checking stock depth and wall clearance.
The [edit readbacks](../../../../../../re/solidworks/measurements/2026/GeneratedPocketEdits01.json) record requested and observed values per ID.
