import argparse
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TAIL = ROOT / "re/CadCampaign20261204/FusionActTail"
sys.path[:0] = map(str, (HERE, HERE.parent / "ActExtent", TAIL, TAIL / "OwnerBoundary", ROOT / "re/automation", ROOT / "src"))

from AuditAct import audit, require
from Compare import sources
from Corpus import git, open_blob_batch, read_pinned_blob, read_tree
from FusionReader import load_manifest, pinned_asset, read_document, write_private
from Owners import ownership
from Schemas import inspect, resave, substitute
from Storage import boundary, contrast, displacement
from VerifyOwners import encoded
from convert.Formats.Fusion.ContainerCodec.ReadIndexed import ReadIndexed
from convert.Formats.Fusion.DocumentCodec.ReadDocument import ReadDocument
from convert.Formats.Fusion.DocumentCodec.Records.EmitDocSegment import EmitDocSegment


def strict_reason(raw):
    try:
        read_document(raw, False)
    except ValueError as error:
        return str(error)
    raise ValueError("strict reader unexpectedly admitted a negative control")


def replay():
    plan = (HERE / "Predictions.json").read_bytes()
    require(sha256(plan).hexdigest() == "180a2d86795506111953a808fccc07409763ad10bf0cdc4720499fdd4f193705",
            "prediction plan changed")
    plan = json.loads(plan)
    manifest, payload = load_manifest(HERE / "Corpus.json")
    require(sha256(payload).hexdigest() == "76e15fbfe1730d7cfd3c6ad1a5ab156bd4fd2bd9f07efb611186f53272fd13ec"
            and manifest["source_revision"] == plan["base"], "asset inventory changed")
    tree = read_tree(ROOT, plan["base"])
    assets = {}
    with open_blob_batch(ROOT) as process:
        for record in manifest["assets"]:
            path = record["path"]
            row = pinned_asset(manifest, tree, path)
            require(row["split"] in ("discovery", "quarantine"), "protected split")
            assets[path] = read_pinned_blob(process, row)

    def source(path):
        return json.loads(git(ROOT, "cat-file", "blob", tree[path]))

    prior = source("re/Fusion/ActExtent/Evidence/Report.json")["archives"]
    edited = source("re/CadMirrorStrict20261205/Evidence/EditedAct/Report.json")["archives"]
    owners, tails, negatives = {}, {}, {}
    for key, row in prior.items():
        if "refusal" not in row["owner"] and not row["residual_bytes"]:
            continue
        raw = assets[row["path"]]
        model = ReadDocument(raw)
        if "refusal" in row["owner"]:
            owners[key] = ownership(model)
            design, act, browser = model.Segments
            if owners[key]["linked"]:
                contexts = tuple(replace(c, AssetId="") for c in act.Metadata.Contexts)
                altered = replace(act, Metadata=replace(act.Metadata, Contexts=contexts))
                contradictory = replace(model, Segments=(design, altered, browser))
                failure = "linked asset, identifier or tracked roles differ"
            else:
                contradictory = replace(model, Bodies=())
                failure = "body history missing or ambiguous"
            try:
                ownership(contradictory)
            except ValueError as error:
                require(str(error) == failure, "unexpected owner contradiction")
                negatives[key] = failure
            else:
                raise ValueError("contradictory owner accepted")
        if row["residual_bytes"]:
            tails[key] = boundary(raw, model)
            require(tails[key]["residual_sha256"] == row["residual_sha256"], "prior ACT suffix differs")
    for name, row in edited.items():
        raw = assets[row["archive_path"]]
        require(sha256(raw).hexdigest() == row["archive_sha256"], "campaign source differs")
        if not row["final_tail_bytes"]:
            require(read_document(raw, False)[1] == "strict", "positive baseline failed")
            continue
        base, = (r for k, r in edited.items() if k.endswith("Baseline") and name.startswith(k[:-8]))
        reason = strict_reason(raw)
        require("unqualified bulk stream slack" in reason, "unexpected edited refusal")
        tails[name] = dict(**boundary(raw, ReadDocument(raw)), refusal=reason,
                           layout=displacement(audit(assets[base["archive_path"]]), audit(raw)))
    coverage = source("re/Fusion/LocalOracle/ReaderCoverage/NativeAcceptance.json")
    contrasts = {case["name"]: contrast(case, assets) for case in coverage["cases"]}
    transitions = source("re/automation/FusionDiagnosticTransitions.json")
    versions = transitions["mirror_evidence"]["saved_and_required_versions"]
    reflection = {r["identifier"].upper(): r for r in source("re/Fusion/LocalOracle/Reflection/Versions.json")["metatypes"]
                  if r["name"].removesuffix("MetaType") in versions}
    current = prior["AssemblyIds/saved"]["path"]
    original = prior["AssemblyIds"]["path"]
    reference = ReadDocument(assets[current]).Segments[0]
    mirrors = {r["path"]: r["actual"] for r in transitions["transitions"]
               if r["actual"]["strict_rejection"] == "Native Mirror schema is outside its exact documented version"}
    older = [*plan["controls"], original]
    extras = [*older, current, "re/Fusion/LocalOracle/FeatureAuthoring/Controls/MirrorBody.f3d",
              edited["MirrorBodyBaseline"]["archive_path"]]
    require(len(mirrors) == 15 and len({sha256(assets[p]).digest() for p in [*mirrors, *extras]}) == 22,
            "duplicate or missing schema archives")
    historical = source("re/automation/Corpus.json")
    require(historical["source_revision"] == transitions["mirror_evidence"]["corpus_revision"],
            "diagnostic census revision differs")
    previous = read_tree(ROOT, historical["source_revision"])
    changed = []
    with open_blob_batch(ROOT) as process:
        for path, row in mirrors.items():
            entry = pinned_asset(historical, previous, path)
            require(entry["split"] == "discovery" and entry["sha256"] == row["sha256"]
                    and entry["git_blob"] == row["git_blob"], "mirror census source differs")
            if entry["git_blob"] != tree[path]:
                original_raw = read_pinned_blob(process, entry)
                require(ReadIndexed(original_raw)[0].Streams == ReadIndexed(assets[path])[0].Streams
                        and strict_reason(original_raw) == row["strict_rejection"], "historical streams differ")
                changed.append(path)
    schemas = {}
    for path in [*mirrors, *extras]:
        raw = assets[path]
        container, indexes = ReadIndexed(raw)
        design = ReadDocument(raw).Segments[0]
        require(EmitDocSegment(design) == container.Streams[0], "design stream reconstruction differs")
        if path in mirrors:
            row = mirrors[path]
            require(strict_reason(raw) == row["strict_rejection"], "mirror diagnostic or identity differs")
        old = path in mirrors or path in older
        result = {"older": old, "groups": inspect(design, reflection, versions, old)}
        if old:
            result["substitution"] = substitute(design, container.Streams[0], indexes[0], reference, reflection)
        schemas[path] = result
    require(all(r["substitution"]["BaseOccurrencePathValue"] == "same bytes, different fields"
                and all(v.startswith("refused: ") for k, v in r["substitution"].items()
                        if k != "BaseOccurrencePathValue") for r in schemas.values() if r["older"]),
            "unexpected alternate schema outcome")
    changes = resave(ReadDocument(assets[original]).Segments[0], reference, reflection)
    totals = dict(archives=len(assets), resolved=len(owners), maps=sum(o["maps"] for o in owners.values()),
                  linked=sum(o["linked"] for o in owners.values()), boundaries=len(tails), resaves=len(contrasts),
                  prefix_matches=sum(c["equal_prefix"] for c in contrasts.values()),
                  unequal_tails=sum(c["equal_residual"] is False for c in contrasts.values()),
                  old=sum(r["older"] for r in schemas.values()), current=sum(not r["older"] for r in schemas.values()),
                  substitutions=Counter(k for r in schemas.values() for k,v in r.get("substitution",{}).items()
                                        if v == "same bytes, different fields"))
    require(all(r["truncation"] == "Truncated Fusion MetaStream" for r in tails.values()),
            "unexpected truncation failure")
    return dict(totals=totals, sources=plan["base"], owners=owners, owner_refusals=negatives, boundaries=tails, resaves=contrasts,
                schemas=schemas, changed_archives=changed, assembly_resave=changes, native_acceptance=False, residual_values_proven=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expect", type=Path)
    args = parser.parse_args()
    require(sys.version_info >= (3, 14), "use Python 3.14")
    require(not args.output.exists() and not args.output.is_symlink(), "select an unused output directory")
    def identity():
        return dict(**sources(), study={p.name: sha256(p.read_bytes()).hexdigest()
                    for p in [*HERE.glob("*.py"), HERE / "Predictions.json", HERE / "Corpus.json"]})

    initial = identity()
    report = replay()
    data = encoded(report)
    if args.expect:
        require(args.expect.read_bytes() == data, "report differs from expected evidence")
    require(initial == identity(), "reader changed during replay")
    args.output.mkdir(mode=0o700)
    write_private(args.output / "Report.json", data)
    write_private(args.output / "Receipt.json", encoded(dict(**initial, python=sys.version.split()[0],
        report_sha256=sha256(data).hexdigest())))
    print(json.dumps(report["totals"], sort_keys=True))


if __name__ == "__main__":
    main()
