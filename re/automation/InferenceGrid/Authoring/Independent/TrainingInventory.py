# SPDX-License-Identifier: MIT
"""Reconcile a rule baseline with the training rows retained in its exposure store."""
from hashlib import sha256
import json


def TrainingPin(tokens):
    ordered = sorted(tokens)
    raw = json.dumps(ordered, separators=(",", ":")).encode("utf-8")
    return {"count": len(ordered), "sha256": sha256(raw).hexdigest()}


def TrainingRows(db, workers):
    result = {worker: set() for worker in workers}
    for worker, token in db.execute("SELECT worker, token FROM exposure WHERE owner='training'"):
        if worker in result:
            if not isinstance(token, str) or not token or token in result[worker]:
                raise ValueError("invalid training identity")
            result[worker].add(token)
    return result


def CumulativeTraining(db, exposures):
    retained = TrainingRows(db, exposures)
    return {worker: sorted(retained[worker].union(tokens)) for worker, tokens in exposures.items()}


def CheckTraining(db, record):
    active = {rule["worker"] for rule in record["registry"]["rules"].values()} - set(record["held"])
    pins = record["exposures"]
    if not isinstance(pins, dict) or set(pins) != active:
        raise ValueError("incomplete frozen training roster")
    for worker, tokens in TrainingRows(db, active).items():
        pin = pins[worker]
        if not isinstance(pin, dict) or type(pin.get("count")) is not int or TrainingPin(tokens) != pin:
            raise ValueError("training exposure differs from frozen baseline")
