# SPDX-License-Identifier: MIT
"""Read an ordinary sketch hole's depth from its native end-owned parameter."""

from hashlib import sha256
from math import isfinite
from pathlib import Path
from struct import error as StructError, unpack_from

from OperationFields import ReadBytes, Require
from SketchHoleEndSpec import ReadOwned
from TypedHoleDepthPath import CompileDepthPath, DepthPath, RequireDepthPath


_RESOLVE_DEPTH = CompileDepthPath(DepthPath())


def ReadDepth(record, data, stream, source_path=None):
    if source_path is not None:
        RequireDepthPath(source_path)
    scalar = DepthPath()["scalar"]
    field, encoding, unit = scalar["field"], scalar["encoding"], scalar["unit"]
    from convert.adapters.solidworks.Archive.Objects.RuntimeClass import RuntimeClass
    from convert.adapters.solidworks.Archive.Views.RequireScalar import RequireScalar
    from convert.adapters.solidworks.Core.TypedResolved.NativeRows import NativeRows
    from convert.adapters.solidworks.Core.TypedResolved.ReadNativeName import ReadNativeName
    from convert.adapters.solidworks.Core.TypedResolved.RequireNative import RequireNative

    def checked(node, record_class, schema):
        node = RequireNative(node, record_class)
        Require(node.ClassValue == RuntimeClass(record_class, schema), "unsupported sketch-hole depth record schema")
        return node

    owners, native_value = _RESOLVE_DEPTH(record, checked, NativeRows)
    dimension, parameter = owners[-2:]
    dimension_id = dimension.FieldsValue.get("f50")
    Require(type(dimension_id) is int and dimension_id >= 0, "sketch-hole depth dimension has no identity")
    value = RequireScalar(native_value)
    Require(isfinite(value * 1000) and value > 0, "invalid blind sketch-hole depth")
    offset = parameter.EndOffset - 9
    Require(0 <= parameter.StartOffset < offset and parameter.EndOffset <= len(data)
            and data[offset + 8] == 0
            and unpack_from("<d", data, offset)[0] == value, "sketch-hole depth scalar span differs")
    return value, dict(stream=stream, slot="f818.f18.f850.o.ff0.f28.f58", field=field, offset=offset,
                       length=8, encoding=encoding, unit=unit, dimension_id=dimension_id,
                       parameter_name=ReadNativeName(parameter),
                       owners=[dict(record_class=node.ClassValue.NameValue, schema=1, offset=node.StartOffset,
                                    end=node.EndOffset) for node in owners])


def Extract(raw, owner_id, *, source_path=None):
    """Return the serialized hole ending and its conditional scalar depth."""
    fields, record, data = ReadOwned(raw, owner_id)
    if fields["termination"] == "through_all":
        return dict(fields, depth_m=None, depth_mm=None, depth_provenance=None)
    depth, proof = ReadDepth(record, data, fields["provenance"]["stream"], source_path)
    return dict(fields, depth_m=depth, depth_mm=depth * 1000, depth_provenance=proof)


def Project(path, source_sha256, owner_id):
    """Return one source-pinned provisional ending and depth observation."""
    result = dict(status="held", source=source_sha256, owner_id=owner_id, publication=False,
                  native_acceptance="not_established")
    try:
        file = Path(path).absolute()
        raw = ReadBytes(file)
        Require(sha256(raw).hexdigest() == source_sha256, "working sketch-hole source pin changed")
        fields = Extract(raw, owner_id)
        Require(ReadBytes(file) == raw, "working sketch-hole source changed during decode")
        return dict(result, status="provisional", termination=fields["termination"], depth_m=fields["depth_m"],
                    depth_mm=fields["depth_mm"], fields=fields)
    except (ValueError, KeyError, TypeError, OSError, StructError) as error:
        return dict(result, reason=str(error)[:240])
