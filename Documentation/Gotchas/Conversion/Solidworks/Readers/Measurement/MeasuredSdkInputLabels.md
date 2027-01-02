# Measured SDK input labels

Both SDK routes should produce identical JSON for the same input form. Comparing raw bytes with an anonymous stream also compares their provenance. The [part reader](../../../../../../src/convert/adapters/solidworks/Core/Adapter.py) identifies bytes as `<memory>` and an anonymous stream as `<stream>`. Measured projection keeps the label.

The [first queue run](https://github.com/TryUniCAD/Kit/actions/runs/53293401174/job/165043203697) compared a stream conversion with a typed read from bytes. That equality failed in six families. Compare direct conversion and typed publication byte for byte within each input form. Across forms, verify both labels explicitly and require every remaining field to match. Keep the original label on every published model.
