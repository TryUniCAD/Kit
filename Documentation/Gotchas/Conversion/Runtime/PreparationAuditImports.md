# The first preparation can import a document validator

An in-memory part can be constructed before Python has loaded its validators. The [validation entry point](../../../../src/interchange/document/Validation/DocumentValidate.py) imports the assembly, feature and reference validators on its first call. A guard around archive preparation can therefore see Python open a module before the encoder runs.

Initialize the document modules and text codecs at process startup as the [standard view audit](../../../../re/tooling/sw2026/CheckStdViewRounding.py) does. In the [family driver](../../../../re/tooling/sw2026/CheckPartSdk.py), do this before installing the preparation guard. Do not warm up with a trial write, read any example output or exempt module paths from the guard. Keep compressor selection and every call to the native preparation function inside the audited region.
