# Ambiguous fields can survive a measured part import

A strict document read validates the resulting graph. Comparing that graph with a generated part might therefore seem sufficient to detect every change.

The JSON parser can replace an earlier value when a key repeats. The [wire field resolver](../../../../src/interchange/serialization/Wire.py) can also map `Metadata` and `metadata` to the same constructor argument. [Record construction](../../../../src/interchange/serialization/DecodeRecord.py) can then lose one value. A [filtered read](../../../../src/interchange/document/Models/DocumentCaps.py) can remove an unused native payload capability. Finally, a string enum and a plain string can compare equal despite different wire representations.

For measured imports, compare the complete input with the serialized model before reconstruction. Ignore object key order and spacing. Reject duplicate fields in both the part document and its measurement. Preserve the two typed length records separately when restoring baseline depth. [Document cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdWireTests.py) and [receipt cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdProofTests.py) exercise these refusals through the CLI.

A second metadata object can also erase the original locator. Testing for that locator after decoding misses the earlier values.
Check duplicate keys and aliases on all Kit JSON inputs to the part writer before selecting the restoration path.
The [authored input cases](../../../../tests/Convert/Solidworks/PlainWriting/ColdSdkFieldsTests.py) retain an ordinary measured write and reject both conflicting spellings.
