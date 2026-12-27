# SPDX-License-Identifier: MIT
"""Synthetic subprocess smoke for sealed field-batch validation reports."""
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def child():
    import sqlite3
    import FieldBatch
    import VerifyRules

    VerifyRules.CheckTraining = lambda db, record: None
    record = {"synthetic": True}
    baseline = VerifyRules.digest(record)
    evidence = [{"source": ["control-a"]}, {"source": ["control-b"]}]
    report = {"observation_version": 1, "baseline": baseline,
              "qualified": {"slot": {"evidence": evidence}}, "held": {}}
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE frozen (identity TEXT, payload TEXT)")
    db.execute("CREATE TABLE refused (baseline TEXT, slot TEXT, reason TEXT)")
    db.execute("INSERT INTO frozen VALUES (?, ?)", (baseline, json.dumps(record)))
    for item in evidence:
        owner = VerifyRules.digest(dict(baseline=baseline, slot="slot", source=item["source"]))
        db.execute("INSERT INTO refused VALUES (?, ?, 'complete')", (baseline, "@projection/" + owner))
    db.execute("INSERT INTO refused VALUES (?, ?, 'complete')", (baseline, VerifyRules.ReportMarker(report)))
    assert FieldBatch.CheckQualification is VerifyRules.CheckQualification
    FieldBatch.CheckQualification(db, report, "slot")
    for changed in (dict(report, observation_version=0), dict(report, held={"slot": "withdrawn"})):
        try:
            FieldBatch.CheckQualification(db, changed, "slot")
        except ValueError:
            pass
        else:
            raise AssertionError("modified report accepted")
    db.execute("INSERT INTO refused VALUES (?, 'slot', 'withdrawn')", (baseline,))
    try:
        FieldBatch.CheckQualification(db, report, "slot")
    except ValueError:
        pass
    else:
        raise AssertionError("withdrawn slot accepted")
    db.execute("DELETE FROM refused WHERE slot='slot'")
    db.execute("DELETE FROM refused WHERE slot=?", (VerifyRules.ReportMarker(report),))
    try:
        FieldBatch.CheckQualification(db, report, "slot")
    except ValueError:
        pass
    else:
        raise AssertionError("unsealed report accepted")

    from tempfile import TemporaryDirectory
    from types import SimpleNamespace
    from hashlib import sha256
    with TemporaryDirectory() as folder:
        validation = Path(folder) / "validation.json"
        coverage = Path(folder) / "coverage.json"
        validation.write_text(json.dumps(report), encoding="utf-8")
        coverage.write_text(json.dumps(dict(validation_sha256=sha256(validation.read_bytes()).hexdigest(),
            baseline=baseline, matched=[dict(slot="slot")], held=[], requested=1, unqualified=[])), encoding="utf-8")
        try:
            FieldBatch.run(SimpleNamespace(coverage=coverage, validation=validation,
                coverage_sha256=sha256(coverage.read_bytes()).hexdigest()), db)
        except ValueError as error:
            assert "unsealed validation report" in str(error), error
        else:
            raise AssertionError("unsealed batch reached the missing snapshot")

    fields = {"depth": {"value": 2.0, "unit": "m"}}
    sample = {"source": "source", "checkpoint": "checkpoint", "native": {"n": 1},
              "measurement": "measurement", "bundle": "bundle", "build": "build"}
    VerifyRules.ProjectCase = lambda *args: fields
    VerifyRules.CaseToken = lambda case: "case-token"
    second = dict(sample, source="source2")
    calls = iter(({"depth": 2}, {"depth": 1}, {"depth": 3}, {"depth": 2}))
    VerifyRules.CompareNative = lambda *args, **kwargs: next(calls)
    proof = VerifyRules.CompareCase({"registry": {"rules": {"slot": {"worker": "worker"}}},
                                     "fields": {"slot": ["depth"]}}, "slot",
                                    {"source": ["case"], "case": {}, "samples": [sample, second]}, None,
                                    provenance=True)
    expected = dict(source=sample["source"], checkpoint=sample["checkpoint"],
                    native=VerifyRules.digest(sample["native"]), fields=fields,
                    measurement=sample["measurement"], bundle=sample["bundle"],
                    measured={"depth": 1}, build=sample["build"])
    assert proof["files"][0] == expected
    print("qualification seal: synthetic pass")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        child()
    else:
        result = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "child"],
                                cwd=HERE, check=True, capture_output=True, text=True)
        print(result.stdout.strip())
