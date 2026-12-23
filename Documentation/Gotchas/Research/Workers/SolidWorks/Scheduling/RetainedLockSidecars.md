# A confirmed owned exit can leave SOLIDWORKS lock sidecars

SOLIDWORKS 34.4.1 left six filenames beginning with `~$` beside each
six-archive P01 case after the native phase exited. These files are transient
document locks. They do not appear in the independent native archive roster.
A whole-directory checksum can reject valid retained evidence when Windows or
SOLIDWORKS removes a stale lock.

Seal the case configuration, phase owners, measurements, receipts, controls
and the native archives named in those receipts. Revalidate their content on
resume.

[Licensed interruption receipt](../../../../../../re/automation/Acceptance/CatalogueGroupCheckpoints20261205/InterruptResume.json)
