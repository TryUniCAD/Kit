# SPDX-License-Identifier: MIT
"""Observe the single body appearance row in a private manager replay."""
from ManagerPairReplay import check


def extend(context):
    from convert.adapters.solidworks.Archive.Bodies.NativeField import NativeField
    from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.ComponentFields import KComponentFields
    from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SavedHoleFields import KSavedHoleFields
    from convert.adapters.solidworks.Archive.Bodies.Layouts.Resolved.Saved.SharedLayouts import KSharedLayouts

    names = ('er.FUN_4bba8790', 'er.FUN_4bbaa6a0', 'moBEntRef_c', 'moEntityIdRep_c.FUN_4bba8de0',
             'moEntityId_c', 'moFRData_c', 'moFR_c', 'moFaceRef_c', 'moFromSktEntSurfIdRep_c', 'moSimpleSurfIdRep_c')
    check('moCompSolidBody_c' not in context.SchemasValue, 'appearance body already registered')
    context.LayoutsValue = {
        **{key: KSharedLayouts[key] if key in KSharedLayouts else KComponentFields[key] for key in names}, **context.LayoutsValue,
        'moCompSolidBody_c': KSavedHoleFields['moCompSolidBody_c'],
        'moCompRef_c': KComponentFields['moCompRef_c'],
        'moComponent_c': (NativeField('Node', 'component_reference'),),
    }
    context.SchemasValue = {**{key: (1,) for key in ('moCompSolidBody_c', 'moFR_c', 'moFaceRef_c',
                            'moFromSktEntSurfIdRep_c', 'moSimpleSurfIdRep_c')}, **context.SchemasValue}


def inspect_row(data, entries):
    from ClassIdentity import ReadTag, RuntimeClass

    def nodes(name):
        return [entry.EntryValue for entry in entries.values()
                if getattr(entry.EntryValue, 'ClassValue', None) == RuntimeClass(name, 1)]

    configuration, = nodes('moPartConfiguration_c')
    row, = configuration.FieldsValue['fca8']
    body, = nodes('moCompSolidBody_c')
    unit, = nodes('moUnitComponent_c')
    face, = nodes('moFaceRef_c')
    check(row['body'] is body and row['state'] == 0 and row['vis'] is None, 'appearance row differs')
    check(body.FieldsValue['f58'] is unit and body.FieldsValue['f0'] is face, 'body references differ')
    for node in (body, unit, face):
        check(entries[node.IndexValue].EntryValue is node, 'appearance map identity differs')
        check(configuration.StartOffset < node.StartOffset < node.EndOffset <= body.EndOffset <= configuration.EndOffset,
              'appearance span escapes owner')
    payload = unit.StartOffset + ReadTag(data, unit.StartOffset).size
    check(body.StartOffset + ReadTag(data, body.StartOffset).size == unit.StartOffset
          and payload + 3 == unit.EndOffset <= face.StartOffset and data[payload:unit.EndOffset] == bytes(3)
          and unit.FieldsValue['component_reference'] is None and unit.FieldsValue['has_ext'] == 0,
          'expected a null component reference and no extension')
    return dict(body_slot=body.IndexValue, unit_slot=unit.IndexValue, face_slot=face.IndexValue,
                start=body.StartOffset, end=body.EndOffset, null_offset=payload, extension_offset=payload + 2)
