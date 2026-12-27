# Isolated Python omits the script directory

The documented isolated invocation of the backup inspector could fail to
import BackupExposure before parsing its options. Running with the checkout
on PYTHONPATH masked the missing sibling import path.

The [inspector](../../../Changes/Research/Supervisor/Catalogue/Scheduling/Validation/InspectExposureBackup.md)
and comparison command add their resolved tools directory explicitly.
Exercise the documented commands with isolated Python and no injected path.
