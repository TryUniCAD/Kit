# Interrupted offline gap installation can leave a silent stop

## Expectation

The offline gap watchdog reports an interrupted installation that leaves its supervisor stopped.

## Actual behavior

`C:/Users/jdhar/KitGap/Live/Keep.py` exits immediately when `Guard/Stop.json` exists. It emits no alert or log for that condition. An operator reported an installation interrupted at 07:01 on 26 December 2026 that left this marker in place. The report has not been independently replayed.

## Workaround

Inspect the marker and installation state before an authorized operator decides whether to resume. Never remove an unfamiliar stop marker automatically. A proposed watchdog alert is kept outside the live installation for review.
