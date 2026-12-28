# SPDX-License-Identifier: MIT
"""Answer one offline gap that needs a class, a deciding field, a missing control, a recipe or a full folder read. Never captures or accepts."""
import argparse
from itertools import combinations
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]
from Records import digest
from GapExperiments import Recipes
from GapIntake import dependencies, fingerprint
from GapProgress import atomic, gap_identity
from ReaderStopWorker import NAMES, Gate, exposed, locate, relative, require, staged
from WorkingFiles import CheckedReader, Hash
import TypedStops

RECIPES = ROOT / 're/automation/CaptureTools/Catalogue/Recipes'
PROGRAMS = ROOT / 're/automation/CaptureTools/Catalogue/SolidWorks/Programs'
CAPTURE_TOOLS = ROOT / 're/automation/CaptureTools'
API = ROOT / 're/solidworks/PlannerCatalog/Sources/ApiSnapshot.json'
SCOPES = ('parent_audit', 'training_audit')
BASELINES = ('baseline-a', 'baseline-b')
UNIT = 'units-inch'
TITLES = {'design_decision': 'Which field selects the recipe', 'identify_class': 'Which class the record has',
          'incomplete_controls': 'Which controls are missing', 'missing_primitive': 'Which recipe can author the record',
          'read_folder_record': 'What the folder record stores'}
VALUE_TYPES = {2: 'short', 3: 'long', 4: 'float', 5: 'double', 8: 'string', 11: 'boolean', 22: 'int', 29: 'enumeration'}
LIMIT = ('This report reads retained parts only. It does not change the reader, does not close the gap, authorizes no capture '
         'and establishes no native acceptance.')
SET_ASIDE = ('This gap needs no owner while its parts stay the same. The records are not decoded and nothing is published from them. '
             'This report reads retained parts only. It does not change the reader, authorizes no capture and establishes no native acceptance.')
FAILURES = (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError, RuntimeError, ImportError, subprocess.SubprocessError)


class Changed(Exception):
    """A retained save differs from what this job was named for. No refusal handler may take it for a missing save."""


class Captures(Gate):
    """Admit training saves listed by a capture roster, next to the intake copies the inherited gate admits."""
    def __init__(self, store, intake, rosters, returned=None):
        super().__init__(store, intake)
        self.rows, self.refused, self.pins, self.kept, self.held, self.given, self.sizes, self.frozen = {}, [], {}, {}, {}, set(), None, None
        for path in (*rosters, *([returned] if returned else [])):
            raw = path.read_bytes()
            self.pins[str(path)] = TypedStops.digest(raw)
            roster = json.loads(raw)
            require(roster.get('training_only') is True and roster.get('qualification') is False, 'capture roster is not training only')
            for row in roster['roster']:
                if row['scope'] in SCOPES:
                    self.rows.setdefault(row['recipe'], []).append(row)
                    if path is returned:
                        self.given.add(id(row))
        for recipe, rows in self.rows.items():
            rows.sort(key=lambda row: (row['role'], self.save(row), row['sha256']))

    @staticmethod
    def save(row):
        return Path(row['file']).stem.removeprefix(row['recipe'] + '-solidworks-')

    def permitted(self, row):
        """Refuse a reserved save by its names and recorded hash, before any file beside it is opened."""
        require(not NAMES.search(row['recipe']) and not NAMES.search(row['file']), 'path names a reserved set')
        require(not TypedStops.excluded(row['file'], self.reserved), 'corpus marks it holdout or quarantine')
        self.admit_pin(row['sha256'])

    def reserved_sizes(self):
        """Sizes of all reserved parts, from the corpus manifest, the Git index and the intake folder. No reserved part is opened to learn them."""
        if self.sizes is None:
            assets = json.loads(TypedStops.MANIFEST.read_bytes())['assets']
            listed = subprocess.run(['git', 'cat-file', '--batch-check=%(objectsize)'], cwd=ROOT, input='\n'.join(sorted(self.reserved_blobs())),
                                    capture_output=True, text=True, check=True).stdout.split()
            known = {a['sha256']: a['size_bytes'] for a in assets}
            held = exposed(self.store)
            for pin in held - set(known):
                copy = self.intake / 'Parts' / (pin + '.SLDPRT') if self.intake else None
                require(copy is not None and copy.is_file(), f'the exposure store reserves {pin[:16]}, whose size is unknown, so no roster save can be told from it')
                known[pin] = copy.stat().st_size
            self.sizes = {known[pin] for pin in self.reserved['hashes'] | held} | {int(size) for size in listed}
        return self.sizes

    def freeze(self):
        """Fix what this gate decides for every listed save. Return one digest for the configured and one for the returned saves."""
        states = self.states(), self.states(given=True)
        self.frozen = {tuple(state[:4]): state[4:] for part in states for state in part}
        return tuple(map(digest, states))

    def agree(self, row, place, found):
        """End the run when a save reads differently than before, even if its first state returns later."""
        if self.frozen is not None and self.frozen[row['recipe'], row['file'], row['sha256'], row['measurement']][place] != found:
            raise Changed(f"the retained save {row['file']} changed during the run")

    def capture(self, row):
        """Return the verified bytes of one roster save, or raise why it is refused."""
        try:
            raw = self.opened(row)
        except FAILURES as error:
            self.agree(row, 0, str(error))
            raise
        self.agree(row, 0, None)
        return raw

    def opened(self, row):
        """Every check but that of the bytes themselves precedes the open."""
        self.permitted(row)
        path, pin = Path(row['file']), row['sha256']
        authored = self.measurement(row)
        require(authored is not None, f"its measurements do not show that {row['recipe']} authored it")
        size = next(save['size_bytes'] for save in authored['saves'] if save['sha256'] == pin)
        copy = self.intake / 'Parts' / (pin + '.SLDPRT') if self.intake else None
        copied = copy is not None and copy.is_file()
        path = copy if copied else path
        # A roster and its measurements can both be wrong. A copy of a reserved part keeps its size under any name and claimed hash.
        require(path.stat().st_size not in self.reserved_sizes(), 'it has the size of a reserved part')
        require(path.stat().st_size == size, 'its size differs from the authored save')
        if copied:
            self.admit(pin, copy)
        require(path.is_absolute() and path.suffix.lower() == '.sldprt' and path.resolve(strict=True) == path
                and stat.S_ISREG(path.lstat().st_mode), 'not a regular part file at its canonical path')
        raw = path.read_bytes()
        require(TypedStops.digest(raw) == pin, 'source bytes differ from the roster hash')
        require(TypedStops.hashlib.sha1(b'blob %d\0' % len(raw) + raw).hexdigest() not in self.reserved_blobs(),
                'a reserved repository part has the same bytes')
        return raw

    def retained(self, recipe):
        """Return the save names with a verified part, and why the listed parts of every other name were refused."""
        if recipe not in self.kept:
            kept, refused, held = set(), [], {}
            for row in self.rows.get(recipe, ()):
                name = self.save(row)
                if name in kept:
                    continue
                try:
                    # One part under two names is one capture, so it cannot show which fields change between captures.
                    require(row['sha256'] not in held, f"same bytes as the save {held.get(row['sha256'])}")
                    self.capture(row)
                    kept.add(name)
                    held[row['sha256']] = name
                except FAILURES as error:
                    refused.append({'save': name, 'sha256': row['sha256'], 'reason': str(error)[:200]})
            self.kept[recipe] = sorted(kept), [row for row in refused if row['save'] not in kept]
            self.held[recipe] = held
        return self.kept[recipe]

    def driving(self, recipe, case):
        """Return the retained save names with a verified part whose own program edits the target."""
        kept, _ = self.retained(recipe)
        found = set()
        for row in self.rows.get(recipe, ()):
            name = self.save(row)
            if name in kept and name not in found and self.held[recipe].get(row['sha256'], name) == name and driven(self, row, case):
                try:
                    self.capture(row)
                    found.add(name)
                except FAILURES:
                    continue
        return found

    def author(self, pin):
        """Return the one recipe whose verified saves hold these bytes, or why none can be named."""
        recipes, reason = set(), None
        for row in (row for rows in self.rows.values() for row in rows if row['sha256'] == pin):
            try:
                self.capture(row)
                recipes.add(row['recipe'])
            except FAILURES as error:
                reason = str(error)[:200]
        if len(recipes) > 1:
            return None, 'listed under several recipes: ' + ', '.join(sorted(recipes))
        return next(iter(recipes), None), None if recipes else reason

    def measured(self, recipe):
        """Return the healthy feature types and measured values recorded beside the first save of a recipe."""
        for row in self.rows.get(recipe, ()):
            authored = self.measurement(row)
            if authored is not None:
                return authored, row['measurement']
        return None, None

    def measurement(self, row):
        """Return the measurements beside one save if they carry the roster hash and show that the recipe authored this file."""
        try:
            self.permitted(row)
            raw = Path(row['file']).with_name('measurements.json').read_bytes()
            require(TypedStops.digest(raw) == row['measurement'], 'measurements differ from the roster hash')
            authored = json.loads(raw)
            if (authored['configured_case']['recipe'] != row['recipe']
                    or (Path(row['file']).name, row['sha256']) not in {(s['file'], s['sha256']) for s in authored['saves']}):
                authored = None
        except FAILURES:
            authored = None
        self.agree(row, 1, authored is not None)
        return authored

    def states(self, given=False):
        """State what this gate gives a decision for every configured or every returned save. Verified bytes are already named by the roster hash."""
        found = []
        for recipe, rows in sorted(self.rows.items()):
            for row in rows:
                if (id(row) in self.given) is not given:
                    continue
                try:
                    self.capture(row)
                    refusal = None
                except FAILURES as error:
                    refusal = str(error)
                found.append([recipe, row['file'], row['sha256'], row['measurement'], refusal, self.measurement(row) is not None])
        return found


def program_of(recipe):
    from CaptureTools.Catalogue.Recipes.CompileRecipe import CompileRecipe
    from CaptureTools.Catalogue.Recipes.RecipeRegistry import KRecipeBuilders
    if recipe not in KRecipeBuilders:
        return None
    try:
        return CompileRecipe({'recipe': recipe, 'parameters': {}, 'options': {}})
    except ValueError:
        return None


def target_name(case):
    return case['options']['program']['operation'].get('feature_name') or 'RecipeFeature'


def drives_target(save, case):
    """An edit of a supporting sketch or plane says nothing about which bytes hold the target's own setting."""
    if case is None or not save.startswith('edit-'):
        return False
    return case['options']['program']['bindings'].get(save.split('-')[1], {}).get('owner') == target_name(case)


def driven(gate, row, case):
    """The program recorded with this save decides. The catalogue counts only for a save that recorded none."""
    save = gate.save(row)
    authored = gate.measurement(row) if save.startswith('edit-') else None
    if authored and 'program' in authored['configured_case'].get('options', {}):
        case = authored['configured_case']
    return drives_target(save, case)


def find(value, wanted):
    """Yield measured scalars in system units whose key means the same as a documented property."""
    if isinstance(value, dict):
        for key, item in value.items():
            if re.sub('_(m|rad)$', '', key).replace('_', '').lower() == wanted.lower() and isinstance(item, (bool, int, float)):
                yield item
            yield from find(item, wanted)
    elif isinstance(value, list):
        for item in value:
            yield from find(item, wanted)


def native_type(measured, name):
    if measured is None:
        return None
    trees, waiting = [], [measured['observations']]
    while waiting:
        value = waiting.pop()
        if isinstance(value, dict):
            trees += [value['feature_tree']] if isinstance(value.get('feature_tree'), list) else []
            waiting += value.values()
        elif isinstance(value, list):
            waiting += value
    types = {row['type'] for tree in trees for row in tree if row.get('name') == name and row.get('error_code') == 0}
    return types.pop() if len(types) == 1 else None


# ---- records of retained saves

def saves(gate, recipe, limit):
    """Read the target record of each admitted save of one recipe."""
    import RecordClasses
    case = program_of(recipe)
    found, refused = [], []
    if case is None:
        return found, [{'recipe': recipe, 'reason': 'the catalogue cannot compile this recipe'}]
    rows, seen = gate.rows.get(recipe, []), set()
    # One save of each distinct state comes first, so a small limit still covers edits and the unit change.
    rows = sorted(rows, key=lambda row: (sum(gate.save(r) == gate.save(row) for r in rows[:rows.index(row)]), rows.index(row)))
    for row in rows:
        if len(found) == limit:
            break
        if row['sha256'] in seen:
            continue
        try:
            part = RecordClasses.read(gate.capture(row))
            ids = [f.object_id for f in part.model.features if f.name == target_name(case)]
            require(len(ids) == 1, f'{len(ids)} features are named {target_name(case)}')
            found.append((row, RecordClasses.record(part, ids[0])))
            seen.add(row['sha256'])
        except FAILURES as error:
            refused.append({'recipe': recipe, 'sha256': row['sha256'], 'reason': str(error)[:200]})
    return found, [row for row in refused if row['sha256'] not in seen]


def shared(values):
    values = set(values)
    return values.pop() if len(values) == 1 else None


def separate(records, readbacks, edited):
    """Find what differs between every two recipes, strongest evidence first. Only a proven selector may choose a recipe."""
    import RecordClasses as R
    offsets = {}
    for recipe, items in records.items():
        for found in items:
            for name, (at, _, _) in found.part.defined.items():
                if found.body <= at < found.end:
                    offsets.setdefault(at - found.body, set()).add(recipe)
    lead = None
    for offset in sorted(o for o, seen in offsets.items() if len(seen) == len(records)):
        values = {recipe: shared(R.class_at(found, offset) for found in items) for recipe, items in records.items()}
        if None not in values.values() and len(set(values.values())) == len(values):
            field = shared(R.field_at(found, offset) for items in records.values() for found in items)
            tag = {'kind': 'class_tag', 'offset_after_name': offset, 'values': values, 'reader_field': field, 'proven': field is not None}
            if tag['proven']:
                return tag
            lead = lead or tag
    if lead:
        return lead
    found = integers(records, readbacks)
    matched = [lead for lead in found if lead['equals_readback']]
    numbers = {'integer_leads': (matched + [lead for lead in found if not lead['equals_readback']])[:8], 'integer_lead_count': len(found)}
    # Two recipes give two small numbers, which a counter can match by chance. Three distinct values at one place are accepted.
    if len(matched) == 1 and len(records) > 2:
        return {'kind': 'integer', 'proven': True, **matched[0]}
    names = sorted({name for items in records.values() for found in items for name, (at, _, _) in found.part.defined.items()
                    if found.body <= at < found.end})
    facts = {name: {recipe: shared(R.status(found, name) for found in items) for recipe, items in records.items()} for name in names}
    known = [name for name in names if set(facts[name].values()) == {R.PRESENT, R.ABSENT}]
    for size in range(1, min(len(known), 4) + 1):
        fits = [chosen for chosen in combinations(known, size)
                if len({tuple(facts[name][recipe] for name in chosen) for recipe in records}) == len(records)]
        if fits:
            return {'kind': 'class_presence', 'classes': {name: facts[name] for name in fits[0]}, 'equally_good': [list(f) for f in fits[1:9]],
                    'proven': len(fits) == 1 and not set(records) - edited, 'without_an_edited_save': sorted(set(records) - edited), **numbers}
    return {'kind': None, 'proven': False, **numbers,
            'undecided_classes': [name for name in names if None in facts[name].values() or R.UNKNOWN in facts[name].values()],
            'unseparated': [[a, b] for a, b in combinations(sorted(records), 2) if not any(facts[name][a] != facts[name][b] for name in known)]}


def place(found, anchor, offset):
    """Resolve an offset from the end of the name, the end of the record or a class definition tag inside it."""
    base = {'name end': found.body, 'record end': found.end}.get(anchor)
    if base is None:
        base = found.part.defined.get(anchor, (-1,))[0]
        if not found.body <= base < found.end:
            return None
    return base + offset if found.body <= base + offset <= found.end - 4 else None


def integers(records, readbacks):
    """List small integers that are constant within a recipe and differ between recipes, and any equal native readback."""
    items = [found for group in records.values() for found in group]
    tags = set.intersection(*({name for name, (at, _, _) in f.part.defined.items() if f.body <= at < f.end} for f in items))
    size = min(f.end - f.body for f in items)
    result, seen = [], set()
    for anchor, offsets in [('name end', range(size)), ('record end', range(-size, 0)), *((tag, range(-1500, 1500)) for tag in sorted(tags))]:
        for offset in offsets:
            places = tuple(place(f, anchor, offset) for f in items)
            if None in places or places in seen:
                continue
            seen.add(places)
            read = iter([int.from_bytes(f.part.data[at:at + 4], 'little') for f, at in zip(items, places)])
            values = {recipe: shared([next(read) for _ in group]) for recipe, group in records.items()}
            if None not in values.values() and len(set(values.values())) == len(values) and max(values.values()) < 256:
                result.append({'anchor': anchor, 'offset': offset, 'values': values,
                               'equals_readback': sorted(name for name, measured in readbacks.items() if measured == values)})
    return result


def readback(gate, recipes):
    """Collect measured native integers that have one value within each recipe and differ between all of them."""
    def collect(value, found):
        if isinstance(value, dict):
            for key, item in value.items():
                if type(item) is int:
                    found.setdefault(key, set()).add(item)
                collect(item, found)
        elif isinstance(value, list):
            for item in value:
                collect(item, found)
        return found
    measured = {recipe: gate.measured(recipe)[0] for recipe in recipes}
    if None in measured.values():
        return {}
    found = {recipe: collect(record['observations'], {}) for recipe, record in measured.items()}
    keys = set.intersection(*map(set, found.values()))
    rows = {key: {recipe: shared(found[recipe][key]) for recipe in recipes} for key in sorted(keys)}
    return {key: row for key, row in rows.items() if None not in row.values() and len(set(row.values())) == len(row)}


def choose(selector, found):
    """Apply a selector to one live record without preferring any recipe when nothing matches."""
    import RecordClasses as R
    if selector['kind'] == 'class_presence':
        value = {name: R.status(found, name) for name in selector['classes']}
        recipes = next(iter(selector['classes'].values()))
        return {'value': value, 'recipes': [r for r in recipes if all(value[name] == facts[r] for name, facts in selector['classes'].items())]}
    if selector['kind'] == 'class_tag':
        value, field = R.class_at(found, selector['offset_after_name']), R.field_at(found, selector['offset_after_name'])
    else:
        at, field = place(found, selector['anchor'], selector['offset']), None
        value = None if at is None else int.from_bytes(found.part.data[at:at + 4], 'little')
    # The same class at the same distance can belong to another field, so a proven field must hold the live tag too.
    same = selector.get('reader_field') in (None, field)
    return {'value': value, 'reader_field': field, 'recipes': [recipe for recipe, expected in selector['values'].items() if same and expected == value]}


def described(selector):
    if selector['kind'] == 'class_tag':
        return f"the class tag {selector['offset_after_name']} bytes after the record name" + (f" ({selector['reader_field']})" if selector['reader_field'] else '')
    if selector['kind'] == 'integer':
        return f"the 32-bit integer at {selector['offset']} bytes from the {selector['anchor']}, equal to the measured {', '.join(selector['equals_readback'])},"
    return 'the presence of ' + ', '.join(selector['classes'])


def compare(gate, recipes, limit):
    records, used, refused = {}, {}, []
    for recipe in recipes:
        found, held = saves(gate, recipe, limit)
        refused += held
        if found:
            records[recipe] = [item for _, item in found]
        case = program_of(recipe)
        used[recipe] = [{'save': gate.save(row), 'role': row['role'], 'sha256': row['sha256'], 'drives_target': driven(gate, row, case)}
                        for row, _ in found]
    absent = [recipe for recipe in recipes if recipe not in records]
    edited = {recipe for recipe, rows in used.items() if any(row['drives_target'] for row in rows)}
    selector = ({'kind': None, 'proven': False, 'without_readable_saves': absent} if absent or len(records) < 2
                else separate(records, readback(gate, recipes), edited))
    if selector['proven']:
        # The limit bounds the search only. Every listed save must be readable and agree, and one save cannot show a stable value.
        against = []
        for recipe in recipes:
            every, held = saves(gate, recipe, len(gate.rows[recipe]))
            against += held + [{'recipe': recipe, 'sha256': row['sha256'], 'reason': 'the field does not select this recipe'}
                               for row, item in every if choose(selector, item)['recipes'] != [recipe]]
            against += [{'recipe': recipe, 'reason': 'fewer than two readable saves'}] if len(every) < 2 else []
        if against:
            selector.update(proven=False, against=against)
    return {'selector': selector, 'saves': used, 'refused': refused}


# ---- controls and frozen capture requests

def documented():
    """Index the documented SOLIDWORKS members once."""
    library, = [l for l in json.loads(API.read_bytes())['libraries'] if l['name'] == 'SldWorks']
    return {t['name']: t['functions'] for t in library['types'] if t['functions']}


def interface(kind, operation, api):
    """Find the feature data interface an existing program already casts this native type to, or its exact documented name."""
    if operation.get('definition') in api:
        return operation['definition']
    pattern = re.compile(r'GetTypeName2\(\)\s*==\s*"' + re.escape(kind or '\0') + r'"\s*&&\s*\w+\.GetDefinition\(\)\s+is\s+(I\w+)')
    names = {name for path in sorted(PROGRAMS.glob('*.cs')) for name in pattern.findall(path.read_text(encoding='utf-8'))}
    if not names:
        names = {name for name in api if re.fullmatch(r'I\w+FeatureData\d*', name) and same_words(words(kind), name)}
        names = {max(names, key=lambda n: (len(n), n))} if names else names
    return names.pop() if len(names) == 1 else None


def driving_edit(name, api, measured):
    """Pick a documented setting whose current value was measured on this recipe. An enumeration value is never invented."""
    settable = {f['name']: f['parameters'][0]['type']['vartype'] for f in api.get(name, ())
                if f['invkind'] == 4 and len(f['parameters']) == 1 and f['parameters'][0]['type'].get('vartype') in VALUE_TYPES}
    options = []
    for member, kind in sorted(settable.items()):
        value = shared(find(measured['observations'], member)) if measured else None
        option = {'property': member, 'type': VALUE_TYPES[kind], 'measured': value}
        if kind == 11 and isinstance(value, bool):
            option['edit'] = not value
        elif kind == 5 and type(value) in (int, float) and value:
            option['edit'] = round(value * 1.25, 9)
        options.append(option)
    # A dimension moves its field without changing the topology, so it comes before a switch.
    return min((o for o in options if 'edit' in o), key=lambda o: o['type'] == 'boolean', default=None), options


def controls(gate, recipe, api):
    """State which controls the catalogue and the retained saves already give one recipe, and freeze a request for the rest."""
    case = program_of(recipe)
    if case is None:
        return {'recipe': recipe, 'status': 'no_program'}
    program = case['options']['program']
    measured, pin = gate.measured(recipe)
    kind = native_type(measured, target_name(case)) or program['operation'].get('type')
    kept, refused = gate.retained(recipe)
    driving = gate.driving(recipe, case)
    edits = [{'parameter': e['parameter'], 'value': e['value'], 'owner': program['bindings'].get(e['parameter'], {}).get('owner')}
             for e in program['edits']]
    variants = [v['name'] for v in program['variants']]
    result = {'recipe': recipe, 'native_type': kind, 'target': target_name(case), 'measurement_sha256': pin,
              'program': {'edits': edits, 'variants': variants}, 'retained_saves': kept, 'refused_saves': refused}
    missing = [name for name, there in (('two baseline saves', set(BASELINES) <= set(kept)), ('one driving edit', driving),
                                        ('unit change', UNIT in kept)) if not there]
    result['missing'] = missing
    result['edits_of_other_features'] = [s for s in kept if s.startswith('edit-') and s not in driving]
    if not missing:
        return dict(result, status='complete')
    states, changes, open_ = [{'save': name, 'change': None} for name in BASELINES], [], []
    if 'one driving edit' in missing:
        owned = next((e for e in edits if e['owner'] == target_name(case)), None)
        if owned:
            states.append({'save': f"edit-{owned['parameter']}-{owned['value']}", 'change': {'parameter': owned['parameter'], 'value': owned['value']}})
        else:
            name = interface(kind, program['operation'], api)
            chosen, options = driving_edit(name, api, measured)
            result['documented_settings'] = {'interface': name, 'settings': options}
            if chosen:
                states.append({'save': f"edit-{chosen['property']}-{json.dumps(chosen['edit'])}",
                               'change': {'owner': target_name(case), 'interface': name, 'property': chosen['property'],
                                          'from': chosen['measured'], 'to': chosen['edit']}})
                changes.append(f"add an edit of {name}.{chosen['property']} on {target_name(case)} through GetDefinition and ModifyDefinition, "
                               f"and read {chosen['property']} back after reopening")
            else:
                open_.append(f"no documented setting of {name or 'an interface for ' + str(kind)} has a measured value to change, "
                             'so the driving edit needs a design choice')
    if 'unit change' in missing:
        states.append({'save': UNIT, 'change': {'length_unit': 'inch', 'from': 'millimetre'}})
        if UNIT not in variants:
            changes.append(f'add {UNIT} to supported_variants of {recipe}; ProgramPhases.cs already applies it')
    body = {'schema_version': 1, 'recipe': recipe, 'recipe_sha256': program['recipe_sha256'], 'program_sha256': digest(program),
            'case': {k: case[k] for k in ('recipe', 'parameters')}, 'target': target_name(case), 'native_type': kind, 'saves': states,
            'program_changes': changes, 'unresolved': open_,
            'program_files': {relative(p): Hash(p) for p in (RECIPES / 'RecipeRegistry.py', RECIPES / 'RecipeVariants.py', PROGRAMS / 'ProgramPhases.cs')},
            'accept': ['every save reopens in a fresh process with no error or warning',
                       'the target record is equal in both baseline saves apart from identities and times',
                       'the edited setting reads back with its new value and nothing else in the feature tree changes',
                       'the inch save keeps the same system values as the baseline'],
            'falsify': ['a candidate field differs between the baseline saves', 'a candidate field changes in the inch save',
                        'a candidate field does not follow the driving edit'],
            'native_run': 'not_run', 'capture_authorized': False}
    return dict(result, status='held' if open_ else 'request', request=dict(body, request_sha256=digest(body)))


# ---- a draft for a record no recipe can author

def words(text):
    text = re.sub(r'^(mo|sg|I)(?=[A-Z0-9])|_c$|\d+$', '', text or '')
    return [w.lower() for w in re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+[A-Z]?', text)]


def same_words(wanted, name):
    """Accept a documented name only when it says every wanted word, or an abbreviation of it, and nothing else."""
    have = [w for w in words(name) if w not in ('insert', 'create', 'feature', 'data')]
    alike = lambda a, b: len(min(a, b, key=len)) > 2 and (a.startswith(b) or b.startswith(a))
    return len(have) == len(wanted) and all(any(alike(w, h) for h in have) for w in wanted) and all(any(alike(w, h) for w in wanted) for h in have)


def draft(owner, api):
    """Propose an insert row from the newest documented call that names the native type, or else the class."""
    version = lambda name: int(re.search(r'\d*$', name)[0] or 1)
    for wanted in filter(None, (words(owner['native_type']), words(owner['native_class']))):
        found = [(name, f) for name in ('IFeatureManager', 'IModelDoc2') for f in api[name]
                 if f['invkind'] == 1 and re.match('Insert|Create|Feature', f['name']) and same_words(wanted, f['name'])]
        if found:
            break
    else:
        return None
    name, item = max(found, key=lambda f: (f[0] == 'IFeatureManager', version(f[1]['name']), f[1]['name']))
    call = re.compile(r'\.' + re.escape(re.sub(r'\d+$', '', item['name'])) + r'\d*\(')
    calls = [relative(p) for p in sorted(CAPTURE_TOOLS.rglob('*.cs')) if call.search(p.read_text(encoding='utf-8-sig'))]
    inserts = json.loads((RECIPES / 'FeatureInsertRecipes.json').read_bytes())['recipes']
    calls += [relative(RECIPES / 'FeatureInsertRecipes.json') + '#' + row['id'] for row in inserts
              if call.search('.' + row['member'] + '(') or same_words(wanted, row['type'])]
    body = {'schema_version': 1, 'status': 'draft', 'native_run': 'not_run', 'capture_authorized': False, 'reviewed': False,
            'builder': relative(RECIPES / 'FeatureInsertRecipes.json'), 'owner': name, 'member': item['name'], 'documented_id': item['id'],
            'arguments': {p['name']: {'type': VALUE_TYPES.get(p['type'].get('vartype'), 'object'), 'value': None} for p in item['parameters']},
            'definition_candidates': [n for n in sorted(api) if re.fullmatch(r'I\w+FeatureData\d*', n) and same_words(wanted, n)],
            'other_members': sorted({f[1]['name'] for f in found} - {item['name']}), 'programs_that_call_it': calls,
            'saves': [*BASELINES, 'one driving edit', UNIT],
            'needs': ['the exact seed geometry and selection marks', 'a value for every argument', 'the setting that the driving edit changes',
                      'review and a native run before any use']}
    return dict(body, request_sha256=digest(body))


# ---- the decisions

def live_records(gate, decision, gap, ranking, refused, *, diagnose_folder_manager=False):
    reading_folder = decision.get('decision') == 'read_folder_record'
    if reading_folder:
        import FolderRecords as Records
    else:
        import RecordClasses as Records
    for pin in sorted(set(decision['usable_sources'])):
        listed = ranking['parts'].get(pin) or {}
        if listed.get('split') in ('holdout', 'quarantine'):
            refused.append({'sha256': pin, 'reason': 'the ranking marks it ' + listed['split']})
            continue
        names = listed.get('paths', [])
        accepted, held = gate.check([(pin, next((p for p in (locate(name, gate.intake) for name in names) if p is not None), None))])
        refused += held
        for _, path in accepted:
            raw = path.read_bytes()
            require(TypedStops.digest(raw) == pin, 'source changed after admission')
            feature = None
            diagnostics = {}
            try:
                if reading_folder and diagnose_folder_manager:
                    part = Records.read_source(raw, diagnostics=diagnostics)
                else:
                    part = Records.read(raw)
                features = gap['sources'][pin]['features']
                if reading_folder:
                    require(part.stop is None, f'the typed walk stopped at: {part.stop}')
                    require(features, 'no folder records listed for the source')
                found = []
                for feature in features:
                    record = Records.record(part, int(feature.rsplit(':', 1)[1]))
                    if decision['decision'] == 'identify_class':
                        record.identity = typed_identity(raw, feature, record)
                    found.append((pin, path, feature, record))
            except FAILURES as error:
                if not reading_folder:
                    raise
                kind = type(error).__name__[:80]
                reason = ' '.join(str(error)[:400].split()) or kind
                refused.append(dict(sha256=pin, reason=reason, error=kind, **diagnostics,
                                    feature=feature[:160] if isinstance(feature, str) else None))
                continue
            yield from found


def typed_identity(raw, feature, record):
    import ClassIdentity
    require(feature == f'sldprt:feature:{record.id}', 'feature key differs from the native owner')
    # The provenance span can include the following tag. RecordClasses.record trims that tag.
    owners = [f for f in record.part.model.features if f.object_id == record.id]
    if len(owners) != 1:
        return dict(status='held', reason='ambiguous_native_owner')
    owner, = owners
    span = dict(stream=owner.native_stream, offset=record.start, length=owner.native_end - record.start)
    return ClassIdentity.identify_class(raw, record.id, span)


def identify(gate, records, decision, args, api):
    import RecordClasses
    rows = []
    for pin, _, feature, found in records:
        part = found.part
        walked = [start for start, _, _ in part.roots]
        tag, identity = RecordClasses.own_class(found), found.identity
        proof = identity.get('evidence') or {}
        row = dict(tag, sha256=pin, feature=feature, record=[found.start, found.end], map_base=part.base,
                   walk_stop=part.stop, configuration_stop=part.configuration_stop, matching_roots=len(walked),
                   typed_identity=identity)
        if (part.configuration_stop is not None or identity['status'] != 'identified'
                or not tag['native_class'] or type(tag['schema']) is not int
                or (tag['native_class'], tag['schema']) != (identity['native_class'], identity['schema'])
                or (tag['tag_offset'], tag['defined_at']) != (proof['tag_offset'], proof['defining_offset'])
                or (proof['reference_index'] is not None and tag['map_index'] != proof['reference_index'])):
            row.update(native_class=None, schema=None, observed_tag=tag,
                       reason=identity.get('reason') or tag.get('reason') or 'typed owner and class tag do not agree')
        rows.append(row)
    named = shared(row['native_class'] for row in rows)
    schema = shared(row['schema'] for row in rows)
    finding = {'records': rows, 'native_class': None}
    if {row['sha256'] for row in rows} != set(decision['usable_sources']):
        return finding, 'unresolved', 'some usable sources have no feature records'
    if named is None or schema is None:
        return finding, 'unresolved', 'no common typed class and schema across all records: ' + '; '.join(
            sorted({row.get('reason') or f"{row['native_class']} schema {row['schema']}" for row in rows}))
    finding.update(native_class=named, schema=schema)
    finding['recipes'] = list(Recipes(dict(decision['owner'], native_class=named)))
    first = rows[0]
    after = ('candidate recipes: ' + ', '.join(finding['recipes'])) if finding['recipes'] else 'no recipe route names this class yet'
    return finding, 'resolved', (f"all {len(rows)} record(s) are {named} schema {schema}; for example the tag at offset {first['tag_offset']} "
                                 f"has its class definition at offset {first['defined_at']}; {after}")


def decide(gate, records, decision, args, api):
    compared = compare(gate, decision['recipes'], args.saves)
    selector = compared['selector']
    finding = {'candidates': decision['recipes'], **compared}
    if selector['kind']:
        training = {row['sha256'] for items in compared['saves'].values() for row in items}
        finding['records'] = [dict(choose(selector, found), sha256=pin, feature=feature, also_a_candidate_save=pin in training)
                              for pin, _, feature, found in records]
    if not selector['proven']:
        finding['controls'] = [controls(gate, recipe, api) for recipe in decision['recipes']]
        if selector.get('without_readable_saves'):
            why = 'no readable saves for ' + ', '.join(selector['without_readable_saves'])
        elif selector['kind']:
            why = f"{described(selector)} differs between the retained saves, but that alone does not prove a selecting field"
            if selector.get('against'):
                why = f"{described(selector)} separates the compared saves, but {len(selector['against'])} finding(s) in the listed saves speak against it"
        else:
            why = 'no class position or class fact differs between ' + '; '.join(' and '.join(pair) for pair in selector['unseparated'])
        matched = [lead for lead in selector.get('integer_leads', ()) if lead['equals_readback']]
        if matched:
            why += (f"; the best lead is the integer at {matched[0]['offset']} bytes from the {matched[0]['anchor']}, which equals the measured "
                    f"{', '.join(matched[0]['equals_readback'])} ({', '.join(f'{r} {v}' for r, v in matched[0]['values'].items())}) but needs a third value")
        lacking = [c['recipe'] for c in finding['controls'] if c['status'] != 'complete']
        return finding, 'unresolved', why + (f"; it needs the missing controls of {', '.join(lacking)}" if lacking else '')
    chosen = sorted({recipe for row in finding['records'] for recipe in row['recipes']})
    unmatched = [row for row in finding['records'] if len(row['recipes']) != 1]
    finding['selected'] = chosen
    finding['without_an_edited_save'] = sorted(recipe for recipe, items in compared['saves'].items() if not any(row['drives_target'] for row in items))
    if unmatched:
        values = sorted({json.dumps(row['value'], sort_keys=True) for row in unmatched})
        outcome = f"{len(unmatched)} of {len(finding['records'])} live record(s) hold {', '.join(values)}, which no candidate recipe authors"
    else:
        outcome = f"it selects {', '.join(chosen)} for all {len(finding['records'])} live record(s)"
    caveat = f"; no edited save tests it for {', '.join(finding['without_an_edited_save'])}" if finding['without_an_edited_save'] else ''
    return finding, 'unresolved' if unmatched else 'resolved', f"{described(selector)} differs between all {len(compared['saves'])} candidates; {outcome}{caveat}"


def complete(gate, records, decision, args, api):
    found = controls(gate, decision['recipe'], api)
    if found['status'] == 'request':
        return found, 'request', (f"{decision['recipe']} lacks {' and '.join(found['missing'])}; the frozen request {found['request']['request_sha256'][:16]} "
                                  f"names {len(found['request']['saves'])} saves and {len(found['request']['program_changes'])} program change(s)")
    if found['status'] == 'complete':
        return found, 'resolved', f"{decision['recipe']} already has every control in retained saves"
    return found, 'unresolved', f"{decision['recipe']}: " + '; '.join(found.get('request', {}).get('unresolved') or ['the catalogue cannot compile it'])


def primitive(gate, records, decision, args, api):
    import RecordClasses
    rows, targets, supports = [], set(), set()
    for pin, _, feature, found in records:
        (recipe, refusal), own = gate.author(pin), RecordClasses.own_class(found)
        stop = found.part.stop
        item = {'sha256': pin, 'feature': feature, 'name': found.name, 'native_class': own['native_class'], 'class_tag': own, 'recipe': None, 'role': None,
                'walk_stops_inside': stop if stop and stop['offset'] is not None and stop['root'] == own['tag_offset'] else None}
        case = program_of(recipe) if recipe else None
        if refusal:
            item['refused_save'] = refusal
        if case:
            role = 'target' if found.name == target_name(case) else 'supporting'
            item.update(recipe=recipe, role=role)
            (targets if role == 'target' else supports).add(recipe)
        rows.append(item)
    finding = {'records': rows}
    uncovered = [row for row in rows if row['role'] is None]
    if (supports or targets) and uncovered:
        finding['matched_recipes'] = sorted(supports | targets)
        return finding, 'unresolved', (f"{len(uncovered)} of {len(rows)} live record(s) match no retained save, so {', '.join(finding['matched_recipes'])} "
                                       'cannot answer for the whole gap; it needs a retained save that holds the unmatched record(s)')
    if supports and not targets:
        finding['supported_by'] = sorted(supports)
        example = next(r for r in rows if r['role'] == 'supporting')
        inside = example['walk_stops_inside']
        return finding, 'resolved', (f"{example['name']} is a supporting feature that {', '.join(sorted(supports))} already authors, so no new recipe is needed; "
                                     f"its class is {example['native_class']}" + (f" and the reader stops inside it at offset {inside['offset']}: {inside['reason']}" if inside else ''))
    kinds = {}
    for recipe in sorted(gate.rows):
        case = None if NAMES.search(recipe) else program_of(recipe)
        if case:
            kinds[recipe] = native_type(gate.measured(recipe)[0], target_name(case)) or case['options']['program']['operation'].get('type')
    if targets:
        wanted = {kinds.get(recipe) for recipe in targets} - {None}
        finding['same_native_type'] = sorted(r for r, kind in kinds.items() if kind in wanted)
        candidates = sorted(targets | set(finding['same_native_type']))
    else:
        named = shared(row['native_class'] for row in rows)
        candidates = []
        for recipe in sorted(kinds) if named else ():
            found, _ = saves(gate, recipe, 1)
            if found and RecordClasses.own_class(found[0][1])['native_class'] == named:
                candidates.append(recipe)
    if not candidates:
        proposed = draft(dict(decision['owner'], native_class=shared(row['native_class'] for row in rows)), api)
        if proposed is None:
            return finding, 'unresolved', 'no retained recipe and no documented insert call names this record; it needs a named native feature to build'
        if proposed['programs_that_call_it']:
            finding['existing_calls'] = {'member': proposed['member'], 'programs': proposed['programs_that_call_it']}
            return finding, 'unresolved', (f"{', '.join(Path(p).name for p in proposed['programs_that_call_it'])} already build(s) this native feature, "
                                           'but no retained save shows which recipe authors this record; it needs a retained save of that recipe')
        finding['draft'] = proposed
        return finding, 'draft', (f"no recipe or capture program authors this record; the draft uses {proposed['owner']}.{proposed['member']}, "
                                  'has not run natively and still needs its geometry and arguments')
    finding['candidates'] = candidates
    finding['controls'] = [controls(gate, recipe, api) for recipe in candidates]
    if len(candidates) > 1:
        finding['comparison'] = compare(gate, candidates, args.saves)
    lacking = [c['recipe'] for c in finding['controls'] if c['status'] != 'complete']
    if not targets:
        return finding, 'unresolved', (f"{', '.join(candidates)} author(s) the same recovered class, but a class does not show which recipe made "
                                       'this record; it needs a verified save that holds the record')
    reason = f"existing recipe(s) {', '.join(sorted(targets))} author this record, shown by identical retained saves"
    others = sorted(set(candidates) - targets)
    if others:
        reason += f"; {', '.join(others)} author(s) the same native type"
    if len(candidates) > 1:
        selector = finding['comparison']['selector']
        reason += '; ' + (described(selector) + ' separates them' if selector['proven'] else 'no proven field separates all of them yet')
    return finding, 'resolved', reason + (f"; {len(lacking)} of {len(candidates)} lack controls" if lacking else '; all controls are retained')


def folder(gate, records, decision, args, api, refused=()):
    rows = [dict(sha256=pin, feature=feature, native_class=found.native_class, name=found.name, stream=found.stream, start=found.start,
                 known=found.known, value=found.carried) for pin, _, feature, found in records]
    finding = {'records': rows}
    if refused or not rows:
        finding['refused'] = list(refused)
        return finding, 'unresolved', (f'{len(refused)} of {len(set(decision["usable_sources"]))} usable source(s) could not be read in full. '
                                       f'{len(rows)} record(s) were read from fully read sources. Complete source reads are required to decide this gap')
    shown = f"{len(rows)} record(s) of {', '.join(sorted({row['native_class'] for row in rows}))} in {len({row['sha256'] for row in rows})} part(s)"
    carrying = [row for row in rows if row['value'] or not row['known']]
    if not carrying:
        return finding, 'unused', (f'all {shown} were read to the last byte and equal an unused folder: default name, empty lists and '
                                   'the same constants as every other save; only the id and save stamps differ')
    first = carrying[0]
    stored = '; '.join(f'{path}={json.dumps(value)}' for path, value in first['value'].items())
    return finding, 'unresolved', (f"{len(carrying)} of {shown} store values the reader does not publish, for example {first['name'] or first['feature']}: "
                                   f'{stored[:900]}; the reader must publish them, which needs controls that change each value')


DECISIONS = {'design_decision': decide, 'identify_class': identify, 'incomplete_controls': complete, 'missing_primitive': primitive,
             'read_folder_record': folder}


def markdown(report):
    lines = ['# ' + TITLES[report['decision']], '', f"- Gap: `{report['gap']}` ({report['decision']}), {'still open' if report['gap_status'] == 'open' else 'no owner needed'}", f"- Result: {report['status']}",
             f"- Finding: {report['summary']}", f"- Reader: `{report['reader_revision']}`", '']
    finding = report['finding']
    if finding.get('records'):
        lines += ['## Live records', '']
        for row in finding['records'][:40]:
            shown = {k: row[k] for k in ('native_class', 'tag_offset', 'map_index', 'defined_at', 'recipe', 'role', 'value', 'recipes') if row.get(k) is not None}
            lines.append(f"- `{row['sha256'][:16]}` {row['feature']}: `{json.dumps(shown, sort_keys=True, ensure_ascii=False)}`")
        lines.append('')
    selector = finding.get('selector') or (finding.get('comparison') or {}).get('selector')
    if selector:
        lines += ['## Separating evidence', '', '```json', json.dumps(selector, indent=2, sort_keys=True, ensure_ascii=False), '```', '']
    requests = [c['request'] for c in finding.get('controls', [finding]) if c.get('request')] + ([finding['draft']] if finding.get('draft') else [])
    for request in requests:
        lines += ['## Capture request, not run', '', '```json', json.dumps(request, indent=2, sort_keys=True, ensure_ascii=False), '```', '']
    if report['refused']:
        lines += ['## Refused parts', '']
        for row in report['refused']:
            source = (row.get('sha256') or row.get('recipe', ''))[:16]
            feature = f" `{row['feature']}`" if row.get('feature') else ''
            lines.append(f"- `{source}`{feature}: {row['reason']}")
            if 'manager_pair' in row:
                replay = row['manager_pair']
                detail = (f"{len(replay['pairs'])} pair(s), manager end {replay['manager_end']}"
                          if replay['status'] == 'diagnostic_only' else replay['reason'])
                lines.append(f"  - Manager replay ({replay['status']}): {detail}. The source remains refused.")
        lines.append('')
    return '\n'.join(lines + ['## Limits', '', report['limits'], ''])


def named_for(gate, returned):
    """Require that the queue named this job for the command, files and saves that this run reads."""
    (saves, given), worker = gate.freeze(), os.environ.get('GAP_WORKER')
    if worker:
        command = json.loads(os.environ['GAP_COMMAND'])
        require(worker == digest([fingerprint(command, folders=False), dependencies(command, saves)]),
                'the command, a file it reads or a retained save changed after this job was named')
    if returned:
        require(os.environ['GAP_RETURNED_PIN'] == digest([gate.pins[str(returned)], given]), 'a returned save changed after this job was named')


def execute(args, job, index, selection_path, ranking_path):
    selection_raw, ranking_raw = selection_path.read_bytes(), ranking_path.read_bytes()
    selection, ranking = json.loads(selection_raw), json.loads(ranking_raw)
    require(selection['schema_version'] == ranking['schema_version'] == 1 and selection['capture_authorized'] is False
            and ranking['capture_authorized'] is False and selection['ranking_sha256'] == TypedStops.digest(ranking_raw), 'selection and ranking do not match')
    require(0 <= index < len(selection['decisions']) == len(ranking['ranked']), 'invalid decision index')
    decision, gap = selection['decisions'][index], ranking['ranked'][index]
    require(decision['decision'] in DECISIONS and decision['capture_authorized'] is False and not os.environ.get('GAP_PHASE'),
            'this worker does not serve the decision ' + str(decision['decision']))
    require(all(decision.get(k) == gap.get(k) for k in ('gap', 'stage', 'reason', 'owner', 'files', 'designs', 'blocked', 'usable_sources'))
            and sorted(decision['sources']) == sorted(gap['sources']) and set(decision['usable_sources']) <= set(decision['sources']),
            'decision differs from ranking')
    require(ranking['reader_revision'] == args.reader_revision, 'reader revision differs from ranking')
    returned = Path(os.environ['GAP_RETURNED']) if os.environ.get('GAP_RETURNED') else None
    basis = gap_identity(decision, ranking, selection.get('experiments'), worker=os.environ.get('GAP_WORKER') or None, rerun=os.environ.get('GAP_RERUN') or None,
                         returned=os.environ.get('GAP_RETURNED_PIN') or None)
    require(job == 'gap-' + digest(basis) and bool(returned) == ('returned' in basis), 'job identity does not match selected decision')
    gate, refused = Captures(args.exposure_store, args.intake, args.captures, returned), []
    named_for(gate, returned)
    reader = {'root': str(args.reader_root), 'revision': args.reader_revision}
    CheckedReader(reader)
    sys.path.insert(0, str(args.reader_root / 'src'))
    import convert
    require(Path(convert.__file__).resolve().is_relative_to(args.reader_root.resolve()), 'the pinned reader was not imported')
    records = list(live_records(gate, decision, gap, ranking, refused,
                                diagnose_folder_manager=args.diagnose_folder_manager))
    # Reader failures carry an exception type only after the source passes custody and byte checks.
    folder_diagnostics = decision['decision'] == 'read_folder_record' and (records or any('error' in row for row in refused))
    if folder_diagnostics and refused:
        finding, status, summary = folder(gate, records, decision, args, None, refused=refused)
    elif refused or not records:
        return 'waiting_evidence', f"{len(refused)} usable source(s) of gap {gap['gap']} could not be read: " + '; '.join(
            f"{r['sha256'][:16]} {r['reason']}" for r in refused)[:1400] + '. The gap stays open. ' + LIMIT, []
    else:
        finding, status, summary = DECISIONS[decision['decision']](gate, records, decision, args, documented())
    report = {'schema_version': 1, 'gap': gap['gap'], 'gap_status': 'set_aside' if status == 'unused' else 'open', 'decision': decision['decision'], 'stage': gap['stage'], 'owner': gap['owner'],
              'status': status, 'summary': summary, 'finding': finding, 'reader_revision': args.reader_revision,
              'sources': sorted({pin for pin, _, _, _ in records}), 'refused': finding.pop('refused', []),
              'captures': sorted(gate.pins.values()), 'tools': {relative(p): Hash(p) for p in (Path(__file__), HERE / 'RecordClasses.py',
                  HERE / 'ManagerPairReplay.py', HERE / 'ManagerAppearance.py', HERE / 'ConfigLengthReplay.py', HERE / 'CutListBoundary.py', HERE / 'ClassIdentity.py', HERE / 'FolderRecords.py', API)},
              'capture_authorized': False, 'native_acceptance': 'not_established', 'limits': SET_ASIDE if status == 'unused' else LIMIT}
    with staged(args.output, job) as (output, final):
        atomic(output / 'Decision.json', report)
        (output / 'Decision.md').write_text(markdown(report), encoding='utf-8', newline='\n')
        CheckedReader(reader)
        require(selection_path.read_bytes() == selection_raw and ranking_path.read_bytes() == ranking_raw, 'selection or ranking changed during run')
        named_for(Captures(args.exposure_store, args.intake, args.captures, returned), returned)
        evidence = [{'path': str(final / name), 'sha256': Hash(output / name)} for name in ('Decision.json', 'Decision.md')]
    paths = {str(path): pin for pin, path, _, _ in records} | gate.pins
    evidence += [{'path': path, 'sha256': pin} for path, pin in sorted(paths.items())]
    return ('waiting_evidence' if status == 'unresolved' else 'completed',
            f"{decision['decision']} {status} for gap {gap['gap']}: {summary[:1500]}. {SET_ASIDE if status == 'unused' else 'The gap stays open. ' + LIMIT}", evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--reader-root', type=Path, required=True)
    parser.add_argument('--reader-revision', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--intake', type=Path, help='state folder of the gap intake whose exact part copies may be read')
    parser.add_argument('--captures', type=Path, action='append', default=[], help='training-only capture roster that names retained recipe saves')
    parser.add_argument('--exposure-store', type=Path, help='exposure store whose validation reservations are refused')
    parser.add_argument('--saves', type=int, default=8, help='retained saves compared for each recipe')
    parser.add_argument('--diagnose-folder-manager', action='store_true',
                        help='record a separate manager replay on supported folder read refusals')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    require(all(p is None or p.is_absolute() for p in (args.reader_root, args.output, args.intake, args.exposure_store, *args.captures)), 'paths must be absolute')
    require(2 <= args.saves <= 40, 'saves must be 2 to 40')
    args.intake = args.intake and args.intake.resolve(strict=True)
    job, result_path = os.environ['GAP_JOB'], Path(os.environ['GAP_RESULT'])
    require(re.fullmatch(r'gap-[0-9a-f]{64}', job) is not None and result_path.is_absolute(), 'invalid job identity or result path')
    try:
        outcome, reason, evidence = execute(args, job, int(os.environ['GAP_INDEX']), Path(os.environ['GAP_SELECTION']), Path(os.environ['GAP_RANKING']))
    except (*FAILURES, Changed) as error:
        outcome, reason, evidence = 'waiting_evidence', 'Decision held: ' + (str(error)[:1400] or type(error).__name__) + '. The gap stays open. ' + LIMIT, []
    atomic(result_path, {'job': job, 'outcome': outcome, 'reason': reason, 'evidence': evidence})
    print(json.dumps({'job': job, 'outcome': outcome, 'reason': reason}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
