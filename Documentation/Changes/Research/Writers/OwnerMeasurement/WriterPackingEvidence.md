# Offline writer packing evidence

`PrepareWriterPackingEvidence.py` rechecks a pinned six-phase owner handoff and
its two isolated guarded rebuilds before normalizing the observations and their
custody for a later packing step. The output preserves each phase's observed
states and numeric checks, the source and derivative pins, and the owner and
rebuild evidence pins. A changed input or incomplete evidence is held without
publishing an output directory.

See the [qualification guide](../../../../Reference/Research/Writers/CodecWriterQualification.md#normalize-owner-evidence-for-packing)
for the command inputs. The legacy packer expects a five-phase observer result
and its own custody layout. The intermediate records this hold and does not
claim a successful measurement, produce a receipt, or alter the packer.

Verification: the command's help and a synthetic incomplete-evidence refusal
were exercised as separate Python processes. No CAD application or held-out
part was used. Full packing and native acceptance remain unverified.
