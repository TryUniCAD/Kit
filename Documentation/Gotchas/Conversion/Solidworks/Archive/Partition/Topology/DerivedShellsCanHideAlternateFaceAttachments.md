<!--
SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

This SPDX license identifier and copyright notice must not be
removed, altered, or obscured. Doing so is a material breach of
the PolyForm Strict License 1.0.0 and voids all licenses granted
to you under it immediately and permanently.
-->

# Derived shells can hide alternate face attachments

In the witnessed attributed active partition, the body-owned solid shell
starts its boundary at `face`. The separate void shell starts its boundary
at `front_face`. The complementary pointer on each shell is zero.

Setting either complementary pointer to a real face leaves the primary
chains and reference classes valid. The derived shell used by the neutral
builder can still look identical because that builder never consumes the
alternate pointers. When reading this bounded profile, resolve the native
shell roles and reject a populated complementary pointer before projection.

[Maintained attributed partition checks](../../../../../../../re/tooling/sw2026/attributed_read/CheckAttributedFaults.py)
