# Editing a description while the reviewer is running

A link added to a pull request during its opening assessment can invalidate publication, even when both branches remain unchanged. The [opening run for the axis work](https://github.com/TryUniCAD/Kit/actions/runs/53248839953/job/164901280011) stopped in the revision check after a documentation link was added. The error names the head or live base. [CheckPull](../../../../../.github/scripts/Review/CheckPull.py) also compares the title and description with the selected snapshot.

Finish description updates before requesting reassessment. Keep the description stable while the run is active. If publication fails, check the exact title, body, repository, authorization, head and base, then request review of the final revision. An unpublished assessment supplies no approval.
