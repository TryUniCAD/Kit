from copy import deepcopy
from math import isfinite
from re import fullmatch

RECIPES = {
    'ref-plane-three-points': 'sw:family:reference:reference-plane',
    'ref-axis': 'sw:family:reference:reference-axis',
    'ref-point': 'sw:family:reference:reference-point',
    'ref-csys': 'sw:family:reference:coordinate-system',
    'ref-com': 'sw:family:reference:center-of-mass-reference',
    'ref-bounding-box': 'sw:family:reference:bounding-box',
    'ref-mate-reference': 'sw:family:reference:mate-reference',
    'plane-coincident': 'sw:family:planes:coincident-plane',
    'plane-offset': 'sw:family:planes:offset-plane',
    'plane-mid': 'sw:family:planes:mid-plane',
    'plane-angle': 'sw:family:planes:angled-plane',
    'plane-parallel': 'sw:family:planes:parallel-plane',
    'plane-perpendicular': 'sw:family:planes:perpendicular-plane',
    'plane-tangent': 'sw:family:planes:tangent-plane',
    'plane-projected': 'sw:family:planes:projected-plane',
    'plane-view': 'sw:family:planes:view-parallel-plane',
}


def CheckReference(case):
    if not isinstance(case, dict) or set(case) != {'id', 'recipe', 'parameters', 'edit', 'split'}:
        raise ValueError('reference case requires exactly id recipe parameters edit split')
    if not isinstance(case['id'], str) or fullmatch(r'[A-Za-z0-9_-]{1,48}', case['id']) is None:
        raise ValueError('invalid reference case identity')
    if not isinstance(case['recipe'], str) or case['recipe'] not in RECIPES:
        raise ValueError('unbound reference recipe')
    if case['split'] not in ('discovery', 'holdout'):
        raise ValueError('reference split must be discovery or holdout')
    names = {'seed_width_mm', 'seed_depth_mm', 'seed_height_mm'}
    if case['recipe'] in ('plane-tangent', 'plane-projected'):
        names = {'seed_radius_mm', 'seed_height_mm'}
    if case['recipe'] == 'plane-offset':
        names.add('offset_mm')
    if case['recipe'] == 'plane-angle':
        names.add('angle_deg')
    params = case['parameters']
    if not isinstance(params, dict) or set(params) != names:
        raise ValueError('reference parameters differ from bounded recipe')
    for key, value in params.items():
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError('reference parameters require finite real numbers')
        if key == 'offset_mm':
            valid = 0.0001 <= abs(value) <= 1000
        elif key == 'angle_deg':
            valid = 0.01 <= value <= 179.99
        else:
            valid = 0.01 <= value <= 1000
        if not valid:
            raise ValueError('reference parameter outside bounded domain: ' + key)
    edit = case['edit']
    if not isinstance(edit, dict) or set(edit) != {'parameter', 'value'} or edit['parameter'] not in params:
        raise ValueError('reference edit requires one owned driving parameter')
    if case['recipe'] == 'plane-projected' and edit['parameter'] != 'seed_radius_mm':
        raise ValueError('projected plane edit requires the cylinder radius')
    if edit['value'] == params[edit['parameter']]:
        raise ValueError('reference edit must change its parameter')
    edited = deepcopy(case)
    edited['parameters'][edit['parameter']] = edit['value']
    edited['edit'] = {'parameter': edit['parameter'], 'value': params[edit['parameter']]}
    for key, value in edited['parameters'].items():
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError('reference edit requires a finite real number')
        if key == 'offset_mm':
            valid = 0.0001 <= abs(value) <= 1000
            if value * params[key] < 0:
                raise ValueError('offset sign changes require an independently authored case')
        elif key == 'angle_deg':
            valid = 0.01 <= value <= 179.99
        else:
            valid = 0.01 <= value <= 1000
        if not valid:
            raise ValueError('reference edit outside bounded domain: ' + key)
    return deepcopy(case)


def ReferenceCases(recipes=None, split='discovery'):
    recipes = tuple(RECIPES) if recipes is None else tuple(recipes)
    if not recipes or len(set(recipes)) != len(recipes) or set(recipes) - set(RECIPES):
        raise ValueError('select unique bound reference recipes')
    result = []
    dimensions = ((40, 20, 10), (31.4159, 17.1234, 12.3456), (57.2718, 29.0101, 23.4242))
    if split == 'holdout':
        dimensions = ((43.619, 19.731, 13.827),)
    elif split != 'discovery':
        raise ValueError('unknown reference split')
    for recipe in recipes:
        for index, (width, depth, height) in enumerate(dimensions):
            params = {'seed_width_mm': width, 'seed_depth_mm': depth, 'seed_height_mm': height}
            if recipe in ('plane-tangent', 'plane-projected'):
                params = {'seed_radius_mm': depth / 2, 'seed_height_mm': height}
            edit_name = 'seed_radius_mm' if recipe in ('plane-tangent', 'plane-projected') else 'seed_height_mm'
            if recipe in ('ref-axis', 'ref-csys', 'ref-com', 'ref-bounding-box', 'plane-perpendicular'):
                edit_name = 'seed_width_mm'
            if recipe == 'plane-offset':
                params['offset_mm'] = (15, -27.1828, 42.4242)[index] if split == 'discovery' else -19.173
                edit_name = 'offset_mm'
            if recipe == 'plane-angle':
                params['angle_deg'] = (30, 67.1234, 113.2718)[index] if split == 'discovery' else 41.739
                edit_name = 'angle_deg'
            result.append(CheckReference({'id': recipe + '-' + split + '-' + str(index), 'recipe': recipe,
                'parameters': params, 'edit': {'parameter': edit_name, 'value': params[edit_name] * 1.2}, 'split': split}))
    return result


def CheckManifest(value):
    if not isinstance(value, dict) or set(value) != {'schema_version', 'cases'} or type(value['schema_version']) is not int or value['schema_version'] != 1:
        raise ValueError('invalid reference manifest')
    if not isinstance(value['cases'], list) or not 1 <= len(value['cases']) <= 128:
        raise ValueError('reference batch requires one to 128 cases')
    cases = [CheckReference(case) for case in value['cases']]
    if len({case['id'] for case in cases}) != len(cases):
        raise ValueError('duplicate reference case identities')
    return {'schema_version': 1, 'cases': cases}
