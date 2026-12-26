# Restore saved sheet boundary parents

When a feature consumes a sheet, the SOLIDWORKS reader compares its saved
derived edges with the selected sheet's saved boundary. A match uses the
source feature identity, creation stamp, edge class and source ordinal.
The reader follows the matched sheet's saved parent aliases and adds the
boundary sketch and its support to the existing body dependencies.

This path requires matching saved edge identities and a resolved source
profile. The original repair matched two native saves and moved the
surface cut structure result from partial to read. The reader runs
offline and uses no captured data at runtime.
