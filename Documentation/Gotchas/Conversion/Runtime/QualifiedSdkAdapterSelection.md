# Keep measured adapter selection outside the public SDK

The public conversion functions compose format-neutral options. Even an import of a single measurement option from a format package ties that layer to the adapter.

[Queue candidate 1c01cc9d](https://github.com/TryUniCAD/Kit/actions/runs/53163386635/job/164629336150) passed the six Windows SDK cases but failed `CheckNoFormats`. The public conversion module imported the SOLIDWORKS option directly. Two other SDK modules selected concrete JSON and part adapters.

Keep the option check, target selection and conversion in `convert.Commands.Qualified`. Return control to the ordinary engine when the measurement is absent or the target has no measured route. A selected route must propagate validation failures without falling back to an ordinary write. The full candidate checks both the import boundary and the Windows file results.
