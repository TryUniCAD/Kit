# Bound offset planes require transfer accounting

The FreeCAD adapter excludes legacy reference features whose native type is `plane` or `sketch` from required-feature transfer accounting. A dedicated live `OffsetPlane` can retain that native type, so applying the same exclusion first would silently omit an unsupported live construction.

Check the dedicated definition before the legacy exclusion. Treat its transfer as required and let the existing unsupported-feature boundary refuse the write. Keep the static-reference policy unchanged. Do not rely on research metadata to enforce this boundary because callers can remove metadata.

Complete-document checks exercise direct and public writer calls with and without metadata. They require refusal with target bytes and position unchanged. This accounting change adds no FreeCAD construction support.
