# Original checkpoint paths remain part of capture custody

## Expectation

A recovered native bundle can be relocated and treated as the original capture.

## Actual behavior

Desktop checkpoints bind group manifests, configuration paths, native owner
records and retained documents to the original capture directory. A copied
archive alone does not reproduce those bindings or its original controller
acceptance. Recovery JSON with a success boolean is insufficient.

## Workaround

Preserve the original directory and source checkouts. Use
[captured native reverification](../../../Changes/Research/Workers/CapturedNativeReverification.md)
to independently reproduce the original rejected verdict and the corrected
verifier verdict. Publish a supplemental controller receipt in a new store,
retaining the original failed records unchanged. Relocation requires a separate
custody protocol and is outside this workflow.
