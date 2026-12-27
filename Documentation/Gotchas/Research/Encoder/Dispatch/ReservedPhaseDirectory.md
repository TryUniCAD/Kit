# The writer runner reserves the phase directory first

The runner passes a freshly created directory to each callback. The observer normally calls `mkdir()` and fails when given an existing directory. Calling the phase child directly loses the parent process receipt.

Use the [empty directory option](../../../../Changes/Research/Writers/OwnerMeasurement/PrecreatedWriterTarget.md) only under the existing owner controls. Keep the parent process in charge of request creation, launch and custody.
