# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from types import MappingProxyType

# unprojected alternate attachments must remain absent in the admitted active boundary
KAttributedNullFields = MappingProxyType(
    {
        101: (
            "assembly",
            "attribute",
            "transform",
            "surface",
            "curve",
            "point",
            "mesh",
            "polyline",
            "lattice",
            "attdef_list",
            "index_map_offset",
            "index_map",
            "schema_embedding_map",
            "mesh_offset_data",
        ),
        12: (
            "lattice",
            "surface",
            "point",
            "mesh",
            "polyline",
            "key",
            "ref_instance",
            "boundary_lattice",
            "boundary_mesh",
            "boundary_polyline",
            "index_map_offset",
            "index_map",
            "node_id_index_map",
            "schema_embedding_map",
            "child",
            "lowest_node_id",
            "mesh_offset_data",
        ),
        13: ("attributes_features", "next", "edge", "vertex"),
        14: ("next_on_surface", "previous_on_surface"),
        15: ("next",),
        16: ("next_on_curve", "previous_on_curve"),
        17: ("attributes_features", "curve"),
        19: ("attributes_features", "frame", "owner"),
        29: ("attributes_features",),
        30: ("attributes_features",),
        50: ("attributes_features", "geometric_owner"),
        70: ("next", "previous"),
        74: ("next_block", "index_map_offset"),
        80: ("field_names",),
    }
)
