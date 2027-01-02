# Weighted fixture overlap requires six admission slots

The weighted supervisor smoke starts two workers in each of three stages and checks that all six lifetimes overlap. Its peers wait for the other stages at a filesystem rendezvous.

On a host with fewer than six logical CPU slots, the supervisor's CPU admission limit makes the rendezvous unreachable. The fixture records two workers in each stage over the run, then fails the simultaneous overlap check. With per-stage limits greater than two, a stage can also consume slots needed by peers waiting for their second worker.

Run the supervisor in its own fixture process with a fixed six-slot CPU sample and two slots per stage. Memory measurements, claims, worker processes, and lifetime checks still use the normal supervisor path. The six-slot sample applies only to this smoke.

[Merge queue evidence](https://github.com/TryUniCAD/Kit/actions/runs/53318398031)
