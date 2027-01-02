# SPDX-License-Identifier: MIT

import argparse
from fractions import Fraction
from pathlib import Path
import re
from types import SimpleNamespace

from CodecPromotion.Evidence import finding_from, settled_records
from InferenceEncoding import Encoding, FORMATS, POWERS, ENDIANS
from Records import label


def rational(text):
    if not isinstance(text, str) or len(text) > 512 or not re.fullmatch(r"-?[0-9]+(?:/[0-9]+)?", text):
        raise ValueError("invalid inference rational")
    try:
        value = Fraction(text)
    except ZeroDivisionError as error:
        raise ValueError("invalid inference denominator") from error
    if str(value) != text:
        raise ValueError("expected a canonical inference rational")
    return value


def decode_encoding(row, controls):
    factors = row["factors"]
    if (row["type"] not in FORMATS or row["endian"] not in ENDIANS
            or not isinstance(factors, dict) or factors.keys() - controls or len(factors) > 2
            or any(type(n) is not int or n not in POWERS for n in [row["power"], *factors.values()])):
        raise ValueError("unsupported numeric encoding")
    encoding = Encoding(row["type"], row["endian"], label(row["unit"]), rational(row["scale"]),
                        rational(row["offset"]), row["power"], tuple(sorted(factors.items())))
    if not encoding.scale or encoding.record() != row:
        raise ValueError("invalid encoding record")
    return encoding


def source(quantity, encoding):
    # Only emit validated identifiers as quoted keys, never observation values or locations.
    terms = [f"Fraction({encoding.scale.numerator}, {encoding.scale.denominator})",
             f"number(model[{quantity!r}]) ** {encoding.power}"]
    for key, power in encoding.factors:
        terms.append(f"number(model[{key!r}]) ** {power}")
    expression = " * ".join(terms) + f" + Fraction({encoding.offset.numerator}, {encoding.offset.denominator})"
    conversion = """    if result.denominator != 1:
        raise ValueError("nonintegral field")
    value = result.numerator"""
    if encoding.floating:
        conversion = "    value = float(result)"
    return f'''def encode_field(model):
    """Encode {quantity} from {encoding.unit} model inputs."""
    from fractions import Fraction
    from struct import pack

    def number(value):
        if type(value) not in (int, float) or not -1e100 <= value <= 1e100:
            raise ValueError("invalid model quantity")
        return Fraction(str(value))

    result = {expression}
{conversion}
    return pack({encoding.codec.format!r}, value)
'''


def learn(records):
    finding, pins = finding_from(records)
    if finding["kind"] != "inference.fields":
        raise ValueError("encoder learning requires a field receipt")
    report = records["assessment"]
    if "automatic_search" not in report:
        raise ValueError("encoder learning requires automatic search, not supplied encodings")
    candidate, = report["hypotheses"]
    quantity = label(records["quantity"])
    controls = {label(key) for key in report["discrimination"]["control_pairs"]}
    if quantity in controls or report["discrimination"]["unresolved_controls"] or not report["discrimination"]["target_pair"]:
        raise ValueError("field axes must be distinct and independently varied")
    encoding = decode_encoding(candidate["encoding"], controls)
    visited = set()
    training = set()
    for split in ("discovery", "holdout", "challenges"):
        samples = report[split]
        rows = candidate[split]
        if len(rows) != len(samples) or {row["sample"] for row in rows} != samples.keys():
            raise ValueError("incomplete field evidence")
        outputs = set()
        for row in rows:
            sample = samples[row["sample"]]
            pin = sample["sha256"]
            if pin in visited or sample["controls"].keys() != controls:
                raise ValueError("repeated source or inconsistent control axes")
            visited.add(pin)
            inputs = SimpleNamespace(value=rational(sample["value"]),
                                     controls={key: rational(v) for key, v in sample["controls"].items()})
            prediction = encoding.expected(inputs, 0)
            if prediction is None or prediction.exact.hex() != row["bytes"]:
                raise ValueError("writer requires exact field predictions on every split")
            outputs.add(prediction.exact)
        if split == "discovery":
            training = outputs
        if split == "holdout" and not outputs - training:
            raise ValueError("require a new held-out field value")
    if len(training) < 2 or visited != pins:
        raise ValueError("incomplete or invariant field evidence")
    rule = source(quantity, encoding)
    if len(rule) > 3200:
        raise ValueError("learned encoder exceeds the writer rule limit")
    return rule, pins


def from_receipt(store, binding, scope):
    if store is None or not isinstance(binding, dict) or set(binding) != {"job", "receipt"}:
        raise ValueError("supply --store and a learned field job and receipt")
    records = settled_records(store, label(binding["job"]), binding["receipt"])
    if records["scope"] != scope:
        raise ValueError("field receipt scope differs from writer scope")
    return learn(records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Emit a standalone numeric field candidate from a settled inference job.")
    parser.add_argument("--store", required=True, type=Path)
    parser.add_argument("--job", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--scope", required=True)
    args = parser.parse_args()
    try:
        rule, _ = from_receipt(args.store, {"job": args.job, "receipt": args.receipt}, args.scope)
        print(rule, end="")
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"encoder refused: {error}\n")
