# Records that survive a loss can be newer than the backup

Recovery treated a missing `Store` as a loss of the complete installation. It then restored each file of the last backup, also `Exposure.sqlite` and `Guard/Status.json`, which are outside the store and had survived. Exposure rows that were added after the backup disappeared.

Restore only absent files. Compare each surviving file with the backup and hold when it lacks history. The first restored file creates the store folder again, so the folder does not prove that a restore finished. Record the loss in the journal until the last file is back.
