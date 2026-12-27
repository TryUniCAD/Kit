# Owner measurement evidence is not a legacy observer result

The legacy packer expects its five-phase observer result and corresponding
request, record and log layout. The owner handoff instead records six separately
owned phases, including a final control after reopen, with independent worker
custody and guarded rebuild evidence. Renaming or dropping a phase does not
produce the observer's attestation.

Use the [offline normalization procedure](../../../Reference/Research/Writers/CodecWriterQualification.md#normalize-owner-evidence-for-packing)
to reverify the available evidence and retain the packing hold. Do not feed the
intermediate to the legacy packer as if it were the observer result.
