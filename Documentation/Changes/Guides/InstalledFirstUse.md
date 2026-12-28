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

Local checks exercised the wheel on Python 3.11 and 3.14.
The minimal checkout procedure on Python 3.14 printed `Width 25.0 mm` and both JSON documents agreed.
The byte count is measured on each run.

## Limits

This checks the local wheel and a neutral Kit JSON operation. It does not test a published release or a native CAD conversion.
The sample has no feature history. No vendor application or external asset is required.
Representative-user, narrow-view and accessibility evaluations remain open under [B11](../../Maintenance/ConversionBacklog.md#b11-firstuseverification).
