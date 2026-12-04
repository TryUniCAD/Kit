# Decode controlled Fusion attribute research records

The campaign retains fourteen API-authored native research inputs, exact public attribute observations and typed attribute trees. `re/CadCampaign20261204/FusionAttributes/DecodeAttributes.py` parses the observed API attribute grammar and independently serializes its semantic fields. It validates exact class versions, references, native values and payload consumption. No CAD runtime is used for this decoding process.

Run from the checkout:

```sh
uv run --locked python re/CadCampaign20261204/FusionAttributes/DecodeAttributes.py --corpus re/CadCampaign20261204/FusionAttributes/Corpus --native-report re/CadCampaign20261204/FusionAttributes/NativeObservations.json --output /tmp/UnusedAttributeVerification
```

Fourteen files cover 97 API attribute records and 35 attributes. The frozen discovery-derived grammar passed two independently authored cylinder holdouts with Unicode and repeated keys across owners. The observed API payloads cover 5,282 bytes with exact semantic reserialization and no residual API attribute bytes. Raw native property reports establish 276 field equalities; their hashes are recorded separately. Native public values are reproduced by the committed offline corpus check.

This remains research evidence. Four body-attribute inputs retain 548 unexplained tracking bytes in separate records. Full feature projection, remaining domains and production promotion are unfinished. Zero complete board features are claimed, and no writer or production decoder imports this corpus. `EvidenceIndex.json` records native report and archive hashes, the frozen grammar hash and the two packaging-only changes after freezing.
