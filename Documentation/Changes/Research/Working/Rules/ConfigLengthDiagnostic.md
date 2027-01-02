# Config-0 length parameter diagnostic

The independent class identification worker adds a separate Config-0 trial to
`walk_stop.manager_pair.configuration_trial` when the supplied manager replay
reaches the schema-1 `moLengthParameter_c` stop. The original configuration
stop, ordinary map, feature walk and class decisions remain unchanged. The trial
uses only the four observed resolved layouts, one schema and two virtual entries.
It reports the stream hash, cursor, counter, observed parameter map slots and
`f18` target slots, plus any trial stop. These slots are discovered from the
map; they are not assigned fixed meanings. Failed setup is held.

A guarded offline process smoke on the two cross-break training saves used
reader `4e408c4ebe49f6057fd63ee7dd2276daee17b94b`. Both trials consumed the
configuration stream and reached counter 113, matching the feature base. Each
observed a schema-1 length parameter in slot 71 referencing slot 72. The
original manager and configuration stops remained visible. The separate manager
walk reached eight feature roots and stopped at `moCutListFolder_c`. Both
truncated Config-0 streams and schema-2 mutations produced a trial stop. The
training selection, pins, reservations and guard checks were retained.

This is partial training evidence, not a general reader rule or native
acceptance. No unseen inputs or original parts were tested. It does not change
production code or establish feature IDs.

## Combined training replay

The diagnostic from revision 499ce82582 combined cleanly with the manager
appearance change cf2195ba1b. On the two cross-break originals, the complete
configuration map counter was 113 with slot 71 referencing 72. Both flat-pattern
originals instead had counter 116 with slot 72 referencing 73. All four
configuration streams had zero remaining bytes and the counter matched the
feature stream base. The resolved walk still stopped at the cut-list folder.
This combined diagnostic does not establish a complete resolved map.
