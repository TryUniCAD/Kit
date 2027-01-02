# Keep the measured JSON input and destination intact

The [earlier conversion route](https://github.com/TryUniCAD/Kit/blob/747fd99f0c625e955aa80e29827e2ae9dc8b6dc8/src/convert/Commands/Qualified/ReadConversion.py) checked the original JSON during native file conversion. Opening the JSON first could discard a conflicting metadata field before an in-memory write. A second spelling of a model field could have the same effect.

Check the source text before returning the measured projection from either SDK route. Preserve the same rule with explicit configuration selection. A filtered model must still represent the entire measured input. The [input cases](../../../../../../tests/Convert/Solidworks/PartConversion/PartFieldsTests.py) include a hidden locator and an unqualified research marker.

An empty internal staging stream does not establish that the caller has an empty destination. An existing suffix may survive a shorter write. For measured JSON, require a writable empty seekable binary or text stream at offset zero. Verify the cursor and extent after publication. The [stream cases](../../../../../../tests/Convert/Solidworks/PartConversion/PartStreamTests.py) use both file conversion and in-memory publication.
