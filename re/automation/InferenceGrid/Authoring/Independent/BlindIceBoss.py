# SPDX-License-Identifier: MIT
"""Project single blind ICE boss switches from the same typed end record."""
from hashlib import sha256
from struct import error as StructError

import BossMergeResult as boss
from BossDirectionState import LocalDimension, ReadDirections
from OperationFields import Require


def project(source, expected, step):
    attrs = step.attributes
    owner = attrs["native_object_id"]
    Require(type(owner) is int and owner > 0 and not step.suppressed
            and attrs.get("native_type") == "Extrusion" and attrs.get("end_condition") == "blind",
            "expected an active blind boss")
    raw = boss.ReadBytes(source)
    Require(sha256(raw).hexdigest() == expected, "working source changed")
    archive = boss.SldprtArchive.from_bytes(raw)
    Require(archive.format_version == 4 and boss.ContainerMo(archive.streams) == boss.GENERATION
            and boss.KitResolvedStream not in archive.streams, "unsupported archive")
    data = archive.require(boss.STREAM)
    model = boss.DecodeNative(archive.require("swXmlContents/KeyWords"), data,
                              Display=boss.ParseDisplay(archive.get(boss.KInformationStream)))
    feature, = [item for item in model.features if item.object_id == owner]
    operation, = [item for item in model.operations if item.object_id == owner]
    start, stop = feature.native_offset, feature.native_end
    Require(model.active_configuration_id == 0 and feature.class_name == "moICE_c"
            and feature.name == step.name and operation.kind == "join"
            and feature.native_stream == operation.native_stream == boss.STREAM
            and 0 < start < stop <= len(data)
            and (operation.family_code, operation.operation_code, operation.schema_code) == (320, 0, 64)
            and operation.termination_code == 0 and operation.direction_code in (0, 1)
            and operation.profile_id == attrs["profile_native_id"] and operation.profile_id in operation.dependencies,
            "ambiguous blind boss scope")
    root, = [item for item in boss.ParseClasses(data) if item.name == feature.class_name
             and item.offset + 6 + len(item.name) == start]
    candidate = boss.EndSpec(data, start, stop)
    Require(candidate is not None and candidate.termination_code == candidate.second_direction_code == 0
            and candidate.direction_code == operation.direction_code
            and boss.EndSpec(data, candidate.offset + 1, stop) is None,
            "expected a unique blind end")
    node, _ = boss.EndNode(archive, data, root.offset, candidate.offset, stop)
    flags = ReadDirections(data, operation, feature, node.StartOffset, node.EndOffset, node)
    Require(not flags["both_directions"] and flags["first_end_condition"] == 0, "not single blind")
    LocalDimension(node.FieldsValue["f18"])
    merge = boss.MergeField(data, operation, feature, node)
    Require(boss.ReadBytes(source) == raw, "working source changed during projection")
    base = dict(source=expected, owner_id=owner, registry_admission=False, native_acceptance="not_established")
    identity = dict(owner_id=owner, owner_name=feature.name)
    return (dict(base, status="provisional_merge", fields=dict(identity, merge=merge)),
            dict(base, status="provisional_direction_state", fields=dict(identity, **flags)))


def retry(source, expected, step, merge, direction):
    for result in (merge, direction):
        if (result.get("status") != "held" or result.get("source") != expected
                or result.get("owner_id") != step.attributes.get("native_object_id")
                or result.get("reason") != "unsupported merged boss end specification"):
            return merge, direction
    try:
        return project(source, expected, step)
    except (ValueError, KeyError, TypeError, OSError, IndexError, AttributeError, StructError, boss.BodyUnsupported):
        return merge, direction
