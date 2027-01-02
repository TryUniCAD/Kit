# The keyword stream begins before the XML declaration

A caller that parses `swXmlContents/KeyWords` as a standalone XML file
can get a syntax error at byte zero. The [native frame](../../../../../../src/convert/adapters/solidworks/Archive/Construction/Metadata/FrameKeywords.py)
includes a leading 0x86 byte before the UTF-8 declaration. The enclosing
stream and its XML payload have different starting positions.

Use [the adapter reader](../../../../../../src/convert/adapters/solidworks/Core/Native.py)
to locate and parse the document element. Retain the complete stream for
byte comparisons. The [ring readback](../../../../../../tests/Convert/Solidworks/RingBoss/RingOwners.py)
uses the parsed dimension owners and keeps the original bytes intact.
