# Windows custody publication needs time for acknowledgment

The Windows custody smoke expects a successful publication and release before exercising expiry separately. A short lease also measures Windows process scheduling and disk flush latency. The two-second success case in the original fixture reported a terminal lease in hosted CI. Its traceback did not retain the terminal marker. [Hosted failure](https://github.com/TryUniCAD/Kit/actions/runs/53305412519/job/165080862534)

A local Windows process check delayed the caller by 2.1 seconds after the guard acknowledged the commit. The original fixture produced the same exception and recorded both `Committed1.json` and `Expired.json`. This reproduces one way to reach the CI traceback.

Stage the synthetic transition before requesting custody and allow ten seconds for the positive case. Stage synthetic child identity before entering the short overrun leases. The dedicated expiry and overrun cases keep their original lease durations. Record terminal marker details when a check fails.
