<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Saved fin incidence lists can reverse surface rotation

The saved P03 active partition records a finite `next_at_vx` list
for each vertex. The list ends with a null reference. The surface
rotation follows a different pair of links and closes on the start.
At five of eight vertices the two orders are opposite. Both orders
cover the same three owner fins. The pocket-specific order comparison
refuses this part.

Validate the finite incidence list and surface rotation independently.
Check the vertex owner and exact fin set in each path. Preserve both
orders. Use the actual face loops when projecting oriented geometry.
[Saved owner graph](../../../../Changes/Research/Solidworks/SolidworksSavedActiveOwnerResearch.md)
