# Legacy sketch points can live in the configuration

A resolved profile can have no geometry markers and still own a populated
sketch. In the generation-10000 screw part, the profile points to a sketch
allocated by the configuration equation manager. The two streams share the
sketch's archive object index.

Follow the profile's typed sketch pointer to the configuration object. Check the
point slot against the counted archive array. A matching name or point
coordinate does not establish ownership.

[Field evidence](../../../../re/solidworks/records/LegacyConfigurationPointOwners.md)
