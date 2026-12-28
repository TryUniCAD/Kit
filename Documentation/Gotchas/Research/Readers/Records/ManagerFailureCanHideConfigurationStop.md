# A manager failure can hide an earlier configuration stop

The ordinary class walk can retain a partial configuration map and try
to build the manager link. If the manager then raises, the configuration
call never returns its earlier stop to the caller. A null record-level
`configuration_stop` can therefore accompany a truncated configuration.

A synthetic configuration stopped at byte 14. The manager then rejected
`moSMAndFPFeatIdPair` schema 1. Only the manager exception reached the
original outer handler. Check the [setup details](../../../../Changes/Research/Working/Offline/ClassSetupStops.md)
on the same record before choosing a reader change. Keep the reference
unresolved until the ordinary walk establishes its typed owner.
