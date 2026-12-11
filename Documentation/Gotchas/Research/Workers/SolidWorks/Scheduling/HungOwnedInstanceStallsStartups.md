# A hung owned SOLIDWORKS stalls every new SOLIDWORKS start

## Expectation

A start that never registers its owned automation object looks like a fault in that start, an add-in or the attach code. Retrying the start, staggering it or disabling an add-in should clear it.

## Observed behavior

The fault is in a different, already attached SOLIDWORKS instance. Its UI thread stops pumping messages: in the observed cases it spun at one full core during authoring. While it is hung, every new SLDWORKS process stays on the splash window at about 50 MB working set, 0.15–0.4 s CPU and 7 threads. It never registers in the running object table. One send-to-all-windows step in early startup appears to wait on the hung window; each attached instance owns an `OleDdeWndClass` DDE server window.

Canary evidence from 2026-12-11 for bundle `d2278c989`:

- Canary 1: owned pid 8176 (revolve-midplane author) attached at 09:45:49 and hung. All 11 later starts, from 09:46:15 to 09:58:30, stalled at the splash window. The first start after pid 8176 was killed at 10:20:17 attached in 7 s. That canary was archived as a CAM add-in hang. Disabling the CAM startup add-ins did not change the next canary.
- Canary 2: owned pid 34440 (P02, `diameter_mm` 10.0, author) attached at 10:26:41 and hung for 764 s. All 10 starts from 10:27:35 to 10:37:55 stalled. The first start after pid 34440 exited attached in 9 s. The same group hung again in pid 20376 and pid 44328. `IsHungAppWindow` was true on every window of the UI thread, and that thread alone used the CPU.

The `owned_rot` value in an attach failure is a poll counter, not a count of ROT entries. A value near 575 only means that the attach loop polled for 120 s.

## Workaround

Detect hangs by window state on the owned, attached process, not by attach timeouts. The [owned hang watchdog](../../../../../Changes/Research/Supervisor/Catalogue/OwnedHangWatchdog.md) stops only the hung owned process and holds new launches while any owned instance is hung. A start that fails while a sibling was hung does not use one of its group's attempts.
