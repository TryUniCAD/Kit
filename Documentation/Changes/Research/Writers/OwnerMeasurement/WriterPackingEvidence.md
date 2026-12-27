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

## Synthetic process exercise

On Windows run `python -IB re/tooling/sw2026/CheckWriterPackingEvidence.py --root .`
from a checkout with the writer and plain-document fixture available. The exercise
generates a candidate, supplies synthetic observations in a temporary directory,
runs both isolated rebuilds and checks that normalization preserves the six
ordered phases, the numeric check total and the pending verdict. It requires no
CAD application and must never produce a measurement receipt.

On Python 3.14 the synthetic run retained 278 numeric checks. Changing the final
worker log during regeneration in a separate process exercise prevented output
publication. The comparison is repeated after regeneration. These checks do not
authenticate the observer or exclude changes after the final check. No held-out
parts or native controls were exercised.
