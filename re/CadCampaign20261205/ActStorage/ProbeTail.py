import ctypes
from ctypes import wintypes
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import sys
import traceback
from zipfile import ZipFile

import adsk.fusion


AUTOMATION = Path.home() / '.kit/campaigns/CadCampaign20261204/IntegratedSource-c002199a/re/automation'
PINS = {
    'FusionMeasure': 'ee0931a6c023025b568ca8f0b89880a5a8413d8514ad48caea3576fb2149995e',
    'FusionBrep': '0ea4c6a4b57a3e097124ee4e2dc456351809e3baeb097dbd7391630e7e0489dd',
    'FusionSemantics': 'ce721d1683163493f9594d36acf64642e449bb8f444e4df26d842c76c34e75ae',
}
INPUTS = {
    'Original.f3d': 'fb8a71fce113f44bdc8e8a8f32e362d834ec24001ac3909bf1423478108f68e8',
    'Trimmed.f3d': 'a2e7cf5df019abf0d8be708880f2db81717c15f50997e04814702fffcea1c379',
}
BUNDLE = '5e370bdecb27487df41cccffd3c26fc15033fa262e4d6c5de62668bfa08c2efc'
owned = []
report = {'schema': 1, 'scope': 'one ACT trailing-storage removal', 'completed_features': 0, 'native_conversion_qualified': False, 'api_calls': [], 'stages': [], 'errors': []}


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def near(actual, expected):
    if isinstance(expected, (list, tuple)):
        return len(actual) == len(expected) and all(near(a, b) for a, b in zip(actual, expected, strict=True))
    return math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-7)


def observe(document, label, delta=0.0):
    design = adsk.fusion.Design.cast(document.products.itemByProductType('DesignProductType'))
    require(design is not None and design.designType == adsk.fusion.DesignTypes.ParametricDesignType, 'parametric design required')
    require(design.computeAll() is True, 'computeAll failed')
    reading = capture.MeasureDesign(design)
    require(len(reading['bodies']) == 1 and len(reading['features']) == 3, 'source feature or body census changed')
    require(all(v['health'] == int(adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState) and not v['message'] and not v['suppressed'] for v in reading['features']), 'feature health failed')
    require(reading['semantics']['gaps'] == ['feature:2:RecipeFeature:unsupported authored feature MoveFeature'], 'unexpected generic native semantic gap')
    body = reading['bodies'][0]
    require(body['name'] == 'SeedBody' and (body['faces'], body['edges'], body['vertices']) == (6, 12, 8), 'body identity or topology changed')
    require(near(body['volume_mm3'], 8000.0) and near(body['center_mm'], [35.0 + delta, 10.0, 5.0]), 'native volume or center differs')
    require(near(body['bounds_mm'], [[15.0 + delta, 0.0, 0.0], [55.0 + delta, 20.0, 10.0]]), 'native bounds differ')
    reading['surface_area_mm2'] = sum(value.area * 100 for value in design.rootComponent.bRepBodies)
    require(near(reading['surface_area_mm2'], 2800.0), 'native area differs')
    feature = design.rootComponent.features.moveFeatures.item(0)
    position = design.timeline.markerPosition
    try:
        require(feature.timelineObject.rollTo(True) is True, 'move definition rollback failed')
        definition = adsk.fusion.MoveFeatureTranslateXYZDefinition.cast(feature.definition)
        require(definition is not None, 'expected XYZ move definition')
        require(near([definition.xDistance.value * 10, definition.yDistance.value * 10, definition.zDistance.value * 10], [15.0 + delta, 0.0, 0.0]), 'native move values differ')
        reading['supplementary_move_definition'] = {'type': definition.objectType, 'design_space': definition.isDesignSpace, 'x': definition.xDistance.expression, 'y': definition.yDistance.expression, 'z': definition.zDistance.expression, 'input_entities': [{'type': value.objectType, 'name': adsk.fusion.BRepBody.cast(value).name} for value in feature.inputEntities]}
        require(len(reading['supplementary_move_definition']['input_entities']) == 1, 'move source census differs')
    finally:
        design.timeline.markerPosition = position
    require(design.computeAll() is True, 'move definition restoration failed')
    report['stages'].append({'id': label, 'observed': reading})
    return design


def reopen(path):
    require(app.documents.count == 0, 'owned window is not empty')
    document = app.importManager.importToNewDocument(app.importManager.createFusionArchiveImportOptions(str(path)))
    require(document is not None, 'archive import failed')
    owned.append(document)
    return document


def close(document):
    document.close(False)
    owned.remove(document)
    require(app.documents.count == 0, 'owned document did not close')


try:
    require(app.version == '2706.1.17' and app.documents.count == 0, 'fresh pinned Fusion window required')
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    kernel.GetProcessTimes.restype = wintypes.BOOL
    times = [wintypes.FILETIME() for _ in range(4)]
    require(kernel.GetProcessTimes(kernel.GetCurrentProcess(), *(ctypes.byref(v) for v in times)), 'process identity read failed')
    kernel.ProcessIdToSessionId.argtypes = [wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    kernel.ProcessIdToSessionId.restype = wintypes.BOOL
    session = wintypes.DWORD()
    require(kernel.ProcessIdToSessionId(os.getpid(), ctypes.byref(session)), 'session read failed')
    kernel.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD)]
    kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL
    image = ctypes.create_unicode_buffer(32768)
    length = wintypes.DWORD(len(image))
    require(kernel.QueryFullProcessImageNameW(kernel.GetCurrentProcess(), 0, image, ctypes.byref(length)), 'executable read failed')
    report['process'] = {'pid': os.getpid(), 'creation_filetime': times[0].dwHighDateTime << 32 | times[0].dwLowDateTime, 'build': app.version, 'session_id': session.value, 'executable_name': Path(image.value).name}
    require(Path(image.value).name.casefold() == 'fusion360.exe' and session.value == 1, 'owned desktop actor differs')
    sys.path.insert(0, str(AUTOMATION))
    modules = {name: importlib.import_module('NativeAcceptance.' + name) for name in PINS}
    require(all(digest(Path(modules[name].__file__)) == expected for name, expected in PINS.items()), 'native helper pins differ')
    capture = modules['FusionMeasure']
    bundles = [path for path in work.rglob('*.f3d') if digest(path) == BUNDLE]
    require(len(bundles) == 1, 'exact input bundle is unavailable')
    directory = work / 'TailProbeInputs'
    directory.mkdir()
    with ZipFile(bundles[0]) as archive:
        require(set(archive.namelist()) == set(INPUTS), 'unexpected bundle members')
        for name, expected in INPUTS.items():
            payload = archive.read(name)
            require(len(payload) < 16 * 1024 * 1024 and hashlib.sha256(payload).hexdigest() == expected, 'input bytes differ')
            (directory / name).write_bytes(payload)
    document = reopen(directory / 'Original.f3d')
    observe(document, 'healthy_control_before')
    close(document)
    document = reopen(directory / 'Trimmed.f3d')
    design = observe(document, 'candidate_rebuilt')
    parameter = design.userParameters.itemByName('dx_mm')
    require(parameter is not None and near(parameter.value, 1.5), 'driving parameter differs')
    expression = parameter.expression
    try:
        parameter.expression = '15.125 mm'
        report['api_calls'].append({'call': 'UserParameter.expression=', 'name': 'dx_mm', 'expression': '15.125 mm'})
        observe(document, 'candidate_driving_edit', 0.125)
    finally:
        parameter.expression = expression
        report['api_calls'].append({'call': 'UserParameter.expression=', 'name': 'dx_mm', 'expression': expression, 'stage': 'restore'})
    observe(document, 'candidate_restored')
    close(document)
except Exception:
    report['errors'].append(traceback.format_exc())
finally:
    for document in list(owned):
        try:
            close(document)
        except Exception:
            report['errors'].append(traceback.format_exc())
    if 'directory' in globals() and (directory / 'Original.f3d').exists():
        try:
            document = reopen(directory / 'Original.f3d')
            observe(document, 'healthy_control_after')
            close(document)
            require(all(digest(directory / name) == expected for name, expected in INPUTS.items()), 'immutable inputs changed')
        except Exception:
            report['errors'].append(traceback.format_exc())
    report['documents_after'] = app.documents.count
    report['status'] = 'completed' if not report['errors'] and len(report['stages']) == 5 and not owned and app.documents.count == 0 else 'failed'
    (work / 'TailProbeReport.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    result = {'status': report['status'], 'report': 'TailProbeReport.json', 'errors': report['errors'], 'process': report.get('process'), 'completed_features': 0, 'native_conversion_qualified': False}
