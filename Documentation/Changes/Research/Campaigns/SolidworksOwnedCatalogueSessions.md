# Preserve existing SOLIDWORKS sessions during catalogue capture

Catalogue capture now attaches through the launched process's exact running-object-table moniker.
It does not query the generic active application.
The existing executable, creation-time, desktop-session and returned process-ID checks remain required.

The native launcher records unrelated process IDs and creation times before starting its owned application.
It closes only that owned application and records the unrelated inventory afterward.
An inventory change fails the phase.
The shared oracle mutex remains required.

This change removes the idle-host restriction while retaining explicit application ownership and source pins.
Private native API measurements already demonstrated exact-PID isolation on the same host.
The modified catalogue launcher still requires native Windows compilation and measurement evidence.
The campaign keeps those stages separate from offline planner checks and complete decoding acceptance.
