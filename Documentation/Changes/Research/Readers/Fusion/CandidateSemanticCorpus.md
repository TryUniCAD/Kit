# Bind semantic research inputs to the current candidate

The semantic delivery adds an offline manifest preparation command for its 18
existing Fusion controls. It verifies the committed current candidate tree,
original asset blob IDs, sizes, SHA-256 digests and prefixes through the existing
research corpus functions. Each working input must also equal its committed blob.

After the source and inputs are committed, choose an unused manifest path:

```sh
python re/CadCampaign20261204/SemanticDelivery/CandidateCorpus.py \
  --root "$PWD" --output /tmp/UnusedSemanticCorpus.json

kit research --root "$PWD" --offline fusion \
  --manifest /tmp/UnusedSemanticCorpus.json \
  --asset re/CadCampaign20261204/FusionNative/Inputs/HoleBaseline.f3d \
  --allow-partial --output /tmp/UnusedSemanticHole
```

The new manifest names the exact current commit as `source_revision`. It retains
the original corpus path, digest and historical source revision separately. The
original corpus, native reports, receipts and recorded source identities remain
unchanged. This separates historical capture provenance from the Git tree that
provides the current unchanged input blobs.

The command requires the research pipeline's complete commit/tree graph and
refuses uncommitted inputs, changed working copies, changed roster, mismatched
blobs and an existing output file. The normal research reader still verifies
committed inputs and hashes the actual SDK source before and after decoding. No
new CI hydration authority or native CAD execution is introduced.

The Hole CLI integration uses this command before its existing explicit partial
research read. Strict refusal, unqualified research status, absent current bodies
and native/direct-FreeCAD writer refusal remain unchanged. Current source/data
assembly and final committed-revision CLI verification are recorded in the
[semantic delivery register](../../../../../re/CadCampaign20261204/SemanticDelivery/Register.json).
Until those checks pass, this entry records an implementation under verification.
No complete feature family, native writer or conversion acceptance is claimed.
