# A single parameter still needs a configuration

A document with one length and no design variants might appear to need no configuration.
The first [installed example](../../Examples/FirstUse.py) attempt used `configurations=()`.
The JSON reader raised `CadDocumentValidationError` with `document has no configuration` before writing the destination.

Include a configuration when constructing the document.
The example uses `configurations=(Configuration("default", "Default", active=True),)`.
The [document validator](../../../src/interchange/document/Validation/DocumentValidate.py) also requires content such as a parameter or feature history.
See the [installation check](../../Tasks/Install.md#verify-the-installation-with-kit-json) for the readback steps.
