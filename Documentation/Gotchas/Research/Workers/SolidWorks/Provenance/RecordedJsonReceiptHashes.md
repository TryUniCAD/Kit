# Recorded JSON receipt hashes require explicit byte encoding

A copied CRLF JSON receipt is normalized to LF when staged as text, changing its SHA256 despite identical parsed values. The original forensic receipt must remain unchanged. The neutral draft publication therefore wraps its independently authored payload with the original UTF-8/CRLF encoding, raw SHA256 and canonical-payload SHA256. Reconstructing the declared original serialization reproduces the raw authority hash 6856d282bea92967c68ae1e56664275ba4431596220e2bb55f9e0382a0215790 exactly.

Verify both the staged canonical wrapper and the reconstructed original bytes. Do not silently substitute the normalized copy for the original receipt, rewrite historical hashes or weaken whitespace checks. The licensed-host original remains private and unchanged; this wrapper contains independently authored metadata only.
