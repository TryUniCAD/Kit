# Writer contract regression runs checkout code

The generated regression calls `CheckContract.py`. That script puts the checkout
on the public CLI's Python path and runs the codec on the host. A contract with
pinned files and measurements does not isolate a supplied replacement module.

Use the [sandboxed qualification and replay procedure](../../../Reference/Research/Writers/CodecWriterQualification.md#qualify-and-replay-a-supplied-candidate)
before accepting any supplied candidate into a trusted checkout.
