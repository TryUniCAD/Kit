from hashlib import sha256
from io import BytesIO
from math import nextafter
import json
import sys
from zlib import ZLIB_RUNTIME_VERSION

from CheckPartConversion import (
    FORMAT, HIDDEN, MEASURED, OPTION, RECEIPTS, ProjectPartJson, ReadPartSizes, demand,
    edit_sizes, family_cases, generate, guard, read_text, refused, values_for,
)
from convert import convert, open_document, write_document
from convert.api.EditPartSizes import EditPartSizes

JSON = "interchange.json"
SWEEPS = (
    "fd2aefd501b6d3eccf6db1ca3ff927bb50eead360ba29ccc42d2e80a2e96b3ed",
    "e5c7565141dac97b7a7c331a9c7317a3a1bfdfc217915319ec91af18e4f8b9da",
)


def transfer(source, target, values, expected):
    def send(sink):
        if isinstance(source, bytes):
            return convert(
                BytesIO(source), sink, source_format=FORMAT if target == JSON else JSON,
                destination_format=target, allow_carrier=False, write_values=values,
            )
        return write_document(
            source, sink, destination_format=target, allow_carrier=False, values=values,
        )

    if not expected:
        sink = BytesIO(b"preserve")
        reason = refused(lambda: send(sink), target)
        demand("no unique exact native measurement" in reason, reason)
        demand(sink.getvalue() == b"preserve" and sink.tell() == 0, "refusal mutated output")
        return None
    sink = BytesIO()
    result = send(sink)
    demand(result.vendor_loadable and result.application_usable and not result.dropped, "lost transfer")
    if target == JSON and isinstance(source, bytes) and len(result.document.bodies) == 2:
        output = BytesIO()
        reason = refused(lambda: write_document(
            result.document, output, destination_format=JSON, values=values), "reused cut proof")
        demand("depthless extrusion reconstruction is unqualified" in reason and not output.getvalue(),
               "a measured export granted generic depthless writes")
    return sink.getvalue()


def check_native(model, values, expected):
    for source in (model, model.to_json().encode()):
        result = transfer(source, FORMAT, values, expected is not None)
        demand(result == expected, "SDK restored a different archive")
        if result is not None:
            cold = open_document(result, source_format=FORMAT, include_brep=False, strict=True)
            again = ProjectPartJson(cold, values["final_destination"], values[OPTION]["written_at"])
            demand(ReadPartSizes(again) == ReadPartSizes(model), "incorrect reopened sizes")
            demand([(b.id, b.final_feature_id) for b in again.bodies]
                   == [(b.id, b.final_feature_id) for b in model.bodies], "incorrect reopened bodies")


def check_edits(family, model, values):
    sizes = ReadPartSizes(model)
    before = model.to_json()
    for driver in sizes:
        wanted = edit_sizes(sizes, family, driver)
        edited = EditPartSizes(model, {driver: wanted[driver]})
        demand(ReadPartSizes(edited) == wanted and model.to_json() == before, "edit changed input or siblings")
        demand(edited.metadata == model.metadata, "edit changed the evidence baseline")
        for parameter in edited.parameters:
            if parameter.expression is not None:
                driver_id, = parameter.expression.parameter_ids
                demand(parameter.value.value == wanted[driver_id] / 2, "stale equation result")
                refused(lambda: EditPartSizes(model, {parameter.id: 12.0}), "derived parameter")
        transfer(edited, FORMAT, values, False)
    first = next(iter(sizes))
    for changes in ({}, {"missing": 1.0}, {first: True}, {first: float("nan")}, {first: -1.0}):
        refused(lambda: EditPartSizes(model, changes), "invalid change")
    return len(sizes)


def check_family(family, classic):
    receipt = json.loads((MEASURED / RECEIPTS[family]).read_bytes())
    requests = json.loads((MEASURED / "PartWriterRequests.json").read_bytes())["generated_files"]
    pins = {row["slot"]: {item["sha256"]: item["compressor"] for item in row["files"]}
            for row in requests if row["family"] == ("through-cut" if family == "cut" else family)}
    cases = family_cases(family)
    models, results = [], []
    for slot, (document, locator, epoch) in enumerate(cases):
        values = values_for(receipt, epoch, locator, classic)
        payload = generate(document, locator, epoch, classic)
        digest = sha256(payload).hexdigest()
        pending = pins[slot].get(digest)
        cold = open_document(payload, source_format=FORMAT, include_brep=False, strict=True)
        options = {OPTION: values[OPTION], "solidworks_classic_deflate": classic}
        converted = transfer(payload, JSON, options, not pending)
        written = transfer(cold, JSON, options, not pending)
        demand(converted == written, "SDK projections disagree")
        if pending:
            demand(("zlib-ng" in pending) == (not classic and "zlib-ng" in ZLIB_RUNTIME_VERSION), "unexpected compressor")
            model = ProjectPartJson(cold, locator, epoch)
        else:
            demand(not any(word.encode() in converted for word in HIDDEN), "retained state in JSON")
            model = read_text(converted.decode())
            demand(model.source.sha256 == digest, "changed source digest")
        check_native(model, values, None if pending else payload)
        results.append({"sha256": digest, "pending_compressor": pending,
                        "edits": check_edits(family, model, values)})
        models.append((model, payload, values))
    report = {"family": family, "cases": results, "classic": classic}
    if family == "circle":
        source, _, values = models[0]
        depth, = set(ReadPartSizes(source)).difference(source.sketches[0].parameter_ids)
        canonical = 15.626
        requested = nextafter(canonical, float("inf"))
        demand(requested != canonical and requested * 0.001 == canonical * 0.001, "distinct native length")
        edited = EditPartSizes(source, {depth: requested})
        demand(ReadPartSizes(edited)[depth] == requested, "edit silently rounded before regeneration")
        check_native(edited, values, None)
        report["same_metre"] = requested
    if family == "sweep":
        source = models[0][0]
        target, payload, values = models[1]
        sizes = ReadPartSizes(target)
        section, path = (sketch.parameter_ids[0] for sketch in target.sketches)
        edited = EditPartSizes(source, {section: sizes[section], path: sizes[path]})
        demand(ReadPartSizes(edited) == sizes and len(sizes) == 3, "incorrect section, path or density")
        measured = tuple(row["sha256"] for row in results[:2]) == SWEEPS
        check_native(edited, values, payload if measured else None)
        report["sweep_edit"] = results[1]["sha256"] if measured else "refused"
    return report


if __name__ == "__main__":
    sys.addaudithook(guard)
    print(json.dumps(check_family(sys.argv[1], "--classic" in sys.argv[2:]), indent=2))
