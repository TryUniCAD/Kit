# Verify first use of an installed Kit wheel

## Run the example

Follow [getting started](../../GettingStarted.md#try-kit-json-without-a-cad-file) in an application project or the [installation check](../../Tasks/Install.md#verify-the-installation-with-kit-json) in a checkout.
Use a fresh directory. The [example](../../Examples/FirstUse.py) builds a document with one active [configuration](../../Gotchas/Interchange/DocumentNeedsConfiguration.md) and a 25 mm width.
The public `convert` function saves it as `Width.json` with carriers disabled.
The script reports the transfers and compares the reopened document with its input.
Run `kit decode Width.json -o Inspection.json` to inspect the length and unit independently.

The minimal repository instructions keep `--no-default-groups` on subsequent commands.
The [CLI guide](../../Tasks/CommandLine.md#before-you-start) distinguishes the installed launcher and full CLI module from the SDK module.

## Verification

The [first-use check](../../../tests/Convert/Runtime/FirstUseTests.py) runs in the existing complete suite.
It builds the wheel offline, installs it in a temporary environment with the cached, locked runtime dependency and runs the installed commands outside the checkout.
Only the example is copied into the working directory. No guide text runs as code.
The check verifies package origin, the public import, console version and format, file size, transfer modes, source digest and decoded document.
It also verifies that inspection leaves the saved file unchanged.

At [the tested revision](https://github.com/TryUniCAD/Kit/commit/2b9b026d9b46656a8a868102941f3a82f9afcc54), all 11 focused first-use, API metadata and CLI version checks passed on both Python 3.11.15 and 3.14.6 on macOS.
The minimal checkout procedure and a separate application project using the local wheel printed `Width 25.0 mm` on Python 3.14.6.
The saved document and the inspection report agreed. The check measures the byte count on each run.
The application project produced 1,748 bytes with SHA-256 `f9108af8648b07aae76e88a11b753d96d92aa49ce7e0c3383949033eaf980a7a`.
See [PR #951](https://github.com/TryUniCAD/Kit/pull/951) for CI and review evidence by revision.

## Limits

This checks the local wheel and a neutral Kit JSON operation. It does not test a published release or a native CAD conversion.
The sample has no feature history. No vendor application or external asset is required.
Representative-user, narrow-view and accessibility evaluations remain open under [B11](../../Maintenance/ConversionBacklog.md#b11-firstuseverification).
