# Worker files can change during isolated writer rebuilds

A successful owner comparison only establishes agreement when its inputs are
read. Isolated regeneration takes place afterwards. A changed worker log leaves
the recorded observation digest unchanged, so rereading the observation alone
misses the discrepancy. Repeat the owner comparison including worker custody
after the builds and retain the original handoff digest. A synthetic replacement
of the final worker log during the build caused the packing command to hold.
