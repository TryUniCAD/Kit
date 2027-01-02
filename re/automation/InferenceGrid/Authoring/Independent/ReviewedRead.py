# SPDX-License-Identifier: MIT
"""Apply reviewed read bindings inside the isolated working reader."""

from contextlib import ExitStack, contextmanager
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[1]), str(HERE.parents[2])]
from GapKnowledge import Store
from GapRanking import timeline_pin
from ReviewedRuleRoster import freeze
from RuleContract import require, CONDITIONS
from RunRuleReplay import apply_fields, bound, still
from SourceConditions import survey, mismatch


def knowledge_path(reader):
    path = Path(reader["reviewed_rules"])
    require(
        path.is_absolute() and (path / "Knowledge.sqlite3").is_file(),
        "missing reviewed rule store",
    )
    return path


def roster(reader):
    root = Path(reader["root"]).resolve(strict=True)
    store = Store(knowledge_path(reader))
    try:
        store.steady()
        return freeze(store, root, reader["revision"])
    finally:
        store.db.close()


@contextmanager
def locked_roster(reader):
    root = Path(reader["root"]).resolve(strict=True)
    with ExitStack() as stack:
        store = Store(knowledge_path(reader))
        stack.callback(store.db.close)
        store.steady()
        for (rule_id,) in store.db.execute(
            "SELECT rule_id FROM gates ORDER BY rule_id"
        ):
            stack.callback(still(store, rule_id).close)
        yield store, freeze(store, root, reader["revision"])


@contextmanager
def current(reader, expected):
    with locked_roster(reader) as (store, selected):
        require(selected == expected, "reviewed rules changed during working read")
        yield store


def enrich(doc, source, pin, directory, revision, digest):
    reader = dict(root=str(Path.cwd()), revision=revision, reviewed_rules=directory)
    selected = roster(reader)
    require(selected["sha256"] == digest, "reviewed rule roster changed before read")
    original = doc.to_json(indent=None)
    evidence = dict(
        roster_sha256=digest,
        baseline_sha256=sha256(original.encode()).hexdigest(),
        source_sha256=pin,
        applications=[],
        native_acceptance="not_established",
    )
    staged = json.loads(original)
    evidence["timeline_before"] = timeline_pin(staged)
    if not selected["rules"]:
        return doc, evidence
    (part,) = survey(reader["root"], [[str(source.resolve()), pin]])
    require("reason" not in part, "cannot establish source conditions")
    targets = set()
    with current(reader, selected) as store:
        for item in selected["rules"]:
            identity = item["knowledge_sha256"]
            rule = store.object(identity)
            if mismatch(rule["conditions"], part):
                continue
            require(
                set(rule["conditions"]) == CONDITIONS,
                "rule requires additional source conditions",
            )
            binding, binding_hash = bound(rule)
            require(binding_hash == item["binding_sha256"], "reviewed binding changed")
            staged, rows, conflicts = apply_fields(rule, binding, source, pin, staged)
            require(not conflicts, "reviewed rule conflicts with the reader")
            for row in rows:
                require(row["path"] not in targets, "overlapping reviewed rule targets")
                targets.add(row["path"])
            evidence["applications"].append(dict(rule=item, fields=rows))
        if any(
            row["state"] == "added"
            for app in evidence["applications"]
            for row in app["fields"]
        ):
            doc = type(doc).from_dict(staged)
            doc.assert_valid()
            require(
                json.loads(doc.to_json(indent=None)) == staged,
                "reviewed fields did not round trip",
            )
    return doc, evidence
