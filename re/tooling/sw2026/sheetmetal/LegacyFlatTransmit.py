"""Typed research replay of native individual-body Parasolid transmit files."""

from builders.EmptyPartition import terminate
from convert.Geometry.Parasolid import ParaHeaderData, ParaStream
from para.Partition import HEADER, SCHEMAS, Node, decode_active, references, write_node

SCHEMA = 'SCH_3701250_37102_13006'
DESCRIPTION = ': TRANSMIT FILE created by modeller version 3701250'
MAX_NATIVE_SIZE = 16 * 1024 * 1024


def validate_nodes(nodes):
    if type(nodes) is not tuple or not nodes or nodes[0].kind != 12:
        raise ValueError('native individual-body transmit must begin at BODY')
    indices = {node.index for node in nodes}
    if len(indices) != len(nodes) or any(index <= 0 for index in indices):
        raise ValueError('native individual-body transmit has duplicate or null node indexes')
    for node in nodes:
        schema = SCHEMAS.get(node.kind)
        if schema is None or node.fields.keys() != {field.name for field in schema.current}:
            raise ValueError(f'incomplete or unsupported native body node kind {node.kind}')
        outside = {target for target in references(node) if target not in indices}
        if not outside:
            continue
        # A single-body transmit can omit neighboring BODY and attribute-definition list nodes.
        allowed = node.fields['next'] if node.kind in (12, 80) else None
        if outside != {allowed} or any(
            outside.intersection(node.fields[field.name] if field.count else (node.fields[field.name],))
            for field in schema.current if field.encoding == 'p' and field.name != 'next'
        ):
            raise ValueError(f'native body node {node.index} references an absent target')


def read_native_transmit(payload: bytes) -> tuple[Node, ...]:
    if not 0 < len(payload) <= MAX_NATIVE_SIZE:
        raise ValueError('native individual-body transmit exceeds the supported extent')
    header = ParaHeaderData(payload)
    if header is None or (header.schema, header.description) != (SCHEMA, DESCRIPTION):
        raise ValueError('unsupported native individual-body transmit profile')
    nodes = decode_active(payload[header.body_offset:])
    validate_nodes(nodes)
    return nodes


def write_native_transmit(nodes: tuple[Node, ...]) -> bytes:
    validate_nodes(nodes)
    result = bytearray(HEADER)
    seen = set()
    for node in nodes:
        write_node(result, node, seen)
        if len(result) > MAX_NATIVE_SIZE:
            raise ValueError('native individual-body transmit exceeds the supported extent')
    terminate(result)
    payload = ParaStream(result, SCHEMA, DESCRIPTION.encode('ascii'))
    if len(payload) > MAX_NATIVE_SIZE:
        raise ValueError('native individual-body transmit exceeds the supported extent')
    return payload
