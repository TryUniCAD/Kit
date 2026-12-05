# Git text normalization changes receipt hashes

Research tools on Windows can write a JSON receipt with CRLF line endings. Its captured SHA-256 then differs from the LF bytes committed by the repository text rules, even when every parsed JSON value is identical. Checking only the working file can miss the publication difference.

Preserve the captured digest and original private receipt. Before publishing, compare the actual Git blob with the recorded bytes. Record a separate custody mapping for proven CRLF-to-LF-only changes and require parsed JSON equality. Never rewrite a historical index or treat an unexplained mismatch as normalization. New stages can serialize canonical LF bytes before sealing their indices, while retaining raw source-report hashes separately. CAD inputs and vendor binary bytes must remain unchanged.

The [offset-plane custody mapping](../../../../../re/CadCampaign20261204/SolidWorksOffsetPlaneSemantics/Production/CommittedCustody.json) and [lifetime-observation mapping](../../../../../re/CadCampaign20261204/ReferenceNative/LifetimeObservation/CommittedCustody.json) bind the two measured cases; their production source bytes did not change.
