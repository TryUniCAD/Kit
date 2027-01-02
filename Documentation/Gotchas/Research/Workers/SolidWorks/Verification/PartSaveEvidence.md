# Saved edit evidence needs exact status types and a later process

The [earlier comparator](https://github.com/TryUniCAD/Kit/blob/cf50ff911de1e140078a5c2343c36ccbba536b2f/re/automation/NativeAcceptance/PartSession.py) applied geometric tolerances to native save codes. A small nonzero fraction could match zero. A repeated JSON key in the save file could also replace the first result.

The worker and save record must each report exactly `[true, 0, 0]` with integer error and warning codes. Reject repeated fields in the request, response and save records. A failed save can still yield useful edit and restoration observations. Preserve these for diagnosis while retaining the failure.

Comparing identifiers alone cannot prove that the verifier started after the editor exited. Require ordered, disjoint handle timestamps and clean exits for the current batch. Keep the [distinct PID requirement for an editor and its verifier](DesktopNativeProcessIdReuse.md). Older pairs without lifetime evidence remain limited to historical comparisons.

[Integration inputs](../../../../../../tests/Research/PartSessions/PartLifetimeTests.py) combine a real retained pair with synthetic process and save metadata. They cannot establish a native pass.
