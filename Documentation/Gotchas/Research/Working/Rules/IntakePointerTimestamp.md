# Intake timestamps can trigger redundant ticket checks

The repair dispatcher watches the size and modification time of Current.json
along with other inputs. Replacing an unchanged pointer during a wake can
therefore trigger a full ticket export and a controller database transaction
while another task is running.

Keep the [published pointer](../../../../Changes/Research/Working/Rules/StableIntakePointer.md)
in place when the full canonical record matches. Keep the reservation checks
enabled on every actual change.
