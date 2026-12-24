# Legacy configuration point owners

Run the pinned SOLIDWORKS reader and inspect the external point attributes.
Generation-10000 profiles can reference a sketch stored with the configuration
equations. The reader follows the profile's sketch pointer and the first equation's
dimension handle. It checks the allocated sketch slot, the counted point table,
and the point number in the external label.

The 58-part comparison added two links, both to the screw part's Sketch1.
The links select point 25 at slot 24 and point 32 at slot 28. Ten input
mutations withheld the affected links while preserving their local coordinates.
The pinned read still reports 118 unresolved fields and incomplete portable
semantics. The reader withholds the link for other archive layouts.

[Field and verification evidence](../../../../../../re/solidworks/records/LegacyConfigurationPointOwners.md)
