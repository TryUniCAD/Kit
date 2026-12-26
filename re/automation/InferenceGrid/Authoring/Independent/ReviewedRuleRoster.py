# SPDX-License-Identifier: MIT
import json
from pathlib import Path
import sqlite3
import tarfile

from GapKnowledge import Store
from RuleContract import REV, record, require, sha
from RunRuleReplay import bound


def _overlap(left, right):
    """Construct one concrete lookup that can match both condition sets."""
    witness = {}
    for key in sorted(left.keys() | right.keys()):
        first = left.get(key, right.get(key))
        second = right.get(key, first)
        choices = first if isinstance(first, list) else [first]
        rivals = second if isinstance(second, list) else [second]
        shared = [value for value in choices if any(type(value) is type(other) and value == other for other in rivals)]
        if not shared:
            return None
        witness[key] = shared[0]
    return witness


def freeze(store_path, reader_root, reader_revision):
    """Return a deterministic roster from a single knowledge-store snapshot."""
    directory = Path(store_path)
    root = Path(reader_root).resolve()
    require(isinstance(reader_revision, str) and REV.fullmatch(reader_revision), 'full reader revision required')
    require((directory / 'Knowledge.sqlite3').is_file(), 'knowledge store does not exist')
    store = Store(directory)
    rules, held = [], []
    try:
        store.steady()
        candidates = store.db.execute('SELECT hash, rule_id, family FROM candidates ORDER BY rule_id, hash')
        for identity, rule_id, family in candidates:
            entry = dict(knowledge_sha256=identity, rule_id=rule_id, family=family)
            try:
                candidate = record(store.object(identity))
                require((candidate['rule_id'], candidate['family']) == (rule_id, family),
                        'candidate index does not match object')
                require(candidate['reader_revision'] == reader_revision, 'candidate pins another reader revision')
                require(Path(candidate['reader_root']).resolve() == root, 'candidate pins another reader checkout')
                conditions = candidate['conditions']
                selected, verified = store.lookup(family, conditions, purpose='read', evidence_level='blind')
                require(selected == identity, 'blind lookup selects another candidate')
                _, binding_hash = bound(verified)
                for sibling in store.family(family):
                    if sibling == identity:
                        continue
                    witness = _overlap(conditions, record(store.object(sibling))['conditions'])
                    if witness is not None and witness != conditions:
                        selected, _ = store.lookup(family, witness, purpose='read', evidence_level='blind')
                        require(selected == identity, 'blind lookup selects another candidate for overlapping conditions')
                rules.append(dict(entry, binding_sha256=binding_hash, history_sha256=history_digest(store, identity)))
            except (ValueError, TypeError, KeyError, AttributeError, OSError, sqlite3.Error,
                    tarfile.TarError, OverflowError, RecursionError) as error:
                held.append(dict(entry, reason=str(error) or type(error).__name__))
        payload = dict(rules=rules, held=held)
        return dict(payload, sha256=sha(json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()))
    finally:
        store.db.close()


def history_digest(store, identity):
    from RuleGate import versions
    evidence = {}
    def include(key):
        if key in evidence:
            return
        rule = store.object(key)
        path, = store.db.execute('SELECT history FROM gates WHERE rule_id=?', (rule['rule_id'],)).fetchone()
        history = versions(Path(path))
        require(history, 'missing rule history')
        verdicts = sorted(row[0] for row in store.db.execute('SELECT hash FROM verdicts WHERE knowledge_hash=?', (key,)))
        latest = history[-1].get('exchange')
        require(any(store.object(pin) == latest for pin in verdicts), 'rule history changed')
        evidence[key] = dict(verdicts=verdicts, history=history)
        for dependency in rule.get('dependencies', []):
            include(dependency['knowledge_sha256'])
    include(identity)
    return sha(json.dumps(evidence, sort_keys=True, separators=(',', ':'), allow_nan=False).encode())
