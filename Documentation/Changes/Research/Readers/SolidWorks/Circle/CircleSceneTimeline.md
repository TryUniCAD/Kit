# Standalone circle scene timeline

The standalone SOLIDWORKS circle reader places Lights and Cameras and its
four ordered lights at their resolved-feature environment alias. It reads
the actual scene node names from the configuration archive and checks that
the configuration owns the alias before reordering existing rows. Each
matched row gains a source name span. The environment also gains its
resolved alias span.

The same standalone grammar checks the saved exploded-view manager has no
views. An unnamed index entry with no feature payload moves to
`solidworks.keyword_only_exploded_views` source metadata. Named, owned,
nonempty or referenced entries stay in the compatibility timeline.

The strict SDK matched the full 24-row roster and order in all 640 Run32 files
and 80 held-out Run35 files, including repeated saves, changed diameter, inch
display and YZ support. The rule covers the existing standalone circular sketch grammar.
The verified roster and order leave opaque scene payloads and native
translation qualification unresolved.
