# A free deployment lock does not prove that a cutover lock is abandoned

Recovery held the deployment lock and removed `.CutoverLock` as abandoned. The standalone promoter did not use the deployment lock, so its live lock and temporary pointer could be removed.

A folder records no owner, and an owner file written after `mkdir` leaves a gap without an owner. Prepare the folder with its owner file and rename it to the lock name. Use one lock that the system releases for every program that moves the pointer. Remove leftovers only when their name matches the journal of the ended run.
