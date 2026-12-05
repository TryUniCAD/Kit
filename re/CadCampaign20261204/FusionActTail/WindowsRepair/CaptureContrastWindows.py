import hashlib
import json
from math import isclose, isfinite
import os
from pathlib import Path
import runpy
import sys
import time
import traceback

PINS = {
    "re/automation/PairedCaptures/FusionCapture.py": "afb47d9939aad5892c770ba127e50633cc78349a815849121a8ae66533a3771e",
    "re/automation/PairedCaptures/FusionBindings.py": "bac7b4426fba087cce738e816871b9419c4adecad6c88c9470d9a6d4b0f3e3d9",
    "re/automation/PairedCaptures/FusionFreshProcess.py": "4238a34afd4812a708281fd6865d62d24bc0a3a357595aeeee1eda3feaedcc87",
    "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py": "39965c05a906f111fcceb8b32d281a146827ebf6195077e938faa057b78886be",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_capture(application, output_directory, source_root, input_path, process):
    root, output, source = (
        Path(source_root).resolve(),
        Path(output_directory).resolve(),
        Path(input_path).resolve(),
    )
    require(
        process["pid"] == os.getpid() and process.get("start_unix_seconds") is not None,
        "launcher must bind the actual owned Fusion process",
    )
    require(
        not output.exists()
        and not output.is_relative_to(root)
        and not source.is_relative_to(output),
        "choose unused external native output",
    )
    require(
        application.documents.count == 0,
        "ACT contrast requires the root-owned empty Fusion session",
    )
    input_pin = {
        "sha256": "652b84e01ce5a467a3bd865f47de1b731d0231b5a59d484c23beb7320a7c2bbd",
        "size_bytes": source.stat().st_size,
    }
    require(
        not source.is_symlink() and digest(source) == input_pin["sha256"],
        "native input is not the immutable Move baseline",
    )
    initial = {
        path.relative_to(root).as_posix(): digest(path)
        for path in (root / "re/automation").rglob("*")
        if path.is_file() and path.suffix in (".py", ".json")
    }
    require(
        all(initial.get(name) == value for name, value in PINS.items()),
        "native helper source pins differ",
    )
    sys.path.insert(0, str(root / "re/automation"))
    helper = runpy.run_path(str(root / "re/automation/PairedCaptures/FusionCapture.py"))
    bindings = runpy.run_path(
        str(root / "re/automation/PairedCaptures/FusionBindings.py")
    )
    helper["capture_sketch_bindings"] = bindings["capture_sketch_bindings"]
    fresh = runpy.run_path(
        str(root / "re/automation/PairedCaptures/FusionFreshProcess.py")
    )
    verifier = runpy.run_path(
        str(root / "re/automation/CaptureTools/Catalogue/Fusion/VerifyReport.py")
    )["VerifyControls"]
    control = root / helper["CONTROL"]
    control_pin = {
        "path": helper["CONTROL"],
        "sha256": digest(control),
        "size_bytes": control.stat().st_size,
    }
    require(
        control_pin["sha256"]
        == "09980af5a2c9e03e0fc9246ed0b20e796c8f5574c8838d255c85bdd08ea1aa9c",
        "healthy control differs from campaign control",
    )
    output.mkdir()
    script_hash = digest(Path(__file__))
    owned = []
    report = {
        "schema": 1,
        "task_id": "CadCampaignFusionActTail",
        "source_revision": "57e6d88bf245d9a201e895fd7aea25e36fca307a",
        "application_build": application.version,
        "process": process,
        "script_sha256": script_hash,
        "pins": {"control": control_pin, **PINS},
        "native_input": input_pin,
        "started_unix_seconds": time.time(),
        "api_calls": [],
        "stages": [],
        "errors": [],
        "strict_decode_qualified": False,
        "completed_features": 0,
    }

    def observe(document, label):
        design = helper["design_of"](document)
        require(design.computeAll() is True, "native ACT contrast rebuild failed")
        reading = fresh["measure"](helper, document, label)
        require(
            reading["body_count"] == 1
            and reading["bodies"][0]["solid"] is True
            and reading["design_type"] == "parametric",
            "native ACT contrast lost the owned parametric solid",
        )
        require(
            all(
                row["health"]["state"] == "healthy"
                and not row["suppressed"]
                and not row["rolled_back"]
                for row in reading["feature_tree"]
            ),
            "native ACT contrast feature health failed",
        )
        parameter = design.userParameters.itemByName("dx_mm")
        require(
            parameter is not None
            and parameter.unit == "mm"
            and isfinite(parameter.value),
            "native Move driving parameter missing",
        )
        row = {
            "id": label,
            "document_name": document.name,
            "root_component_name": design.rootComponent.name,
            "parameter": {
                "name": parameter.name,
                "unit": parameter.unit,
                "expression": parameter.expression,
                "value_internal": parameter.value,
            },
            "observed": reading,
        }
        row["archive"] = fresh["save_archive"](helper, document, output, label + ".f3d")
        report["stages"].append(row)
        return row

    try:
        fresh["measure_control"](
            helper, application, control_pin, owned, report, "healthy_control_before"
        )
        document = helper["reopen"](application, source, owned)
        design = helper["design_of"](document)
        parameter = design.userParameters.itemByName("dx_mm")
        require(
            parameter is not None and parameter.unit == "mm" and parameter.value == 1.0,
            "native Move baseline driver differs from recorded truth",
        )
        original_expression, original_value = parameter.expression, parameter.value
        observe(document, "00-current")
        report["api_calls"].append(
            {
                "call": "UserParameter.expression=",
                "name": "dx_mm",
                "value": original_expression,
                "purpose": "same-expression no-op",
            }
        )
        parameter.expression = original_expression
        observe(document, "01-noop")
        changed_expression = format(original_value * 10 + 0.125, ".17g") + " mm"
        report["api_calls"].append(
            {
                "call": "UserParameter.expression=",
                "name": "dx_mm",
                "value": changed_expression,
                "purpose": "independent driving value edit",
            }
        )
        parameter.expression = changed_expression
        require(
            isclose(
                parameter.value, original_value + 0.0125, rel_tol=1e-12, abs_tol=1e-12
            ),
            "native Move value edit did not apply",
        )
        observe(document, "02-value-edit")
        report["api_calls"].append(
            {
                "call": "UserParameter.expression=",
                "name": "dx_mm",
                "value": original_expression,
                "purpose": "exact expression restore",
            }
        )
        parameter.expression = original_expression
        require(
            parameter.value == original_value
            and parameter.expression == original_expression,
            "native Move parameter did not restore exactly",
        )
        restored = observe(document, "03-restored")
        helper["close"](document, owned)
        document = helper["reopen"](
            application, output / restored["archive"]["file"], owned
        )
        reopened = observe(document, "04-restored-reopened")
        require(
            reopened["parameter"] == restored["parameter"],
            "native restored driver changed after reopening",
        )
        helper["close"](document, owned)
    except Exception:
        report["errors"].append(traceback.format_exc())
    finally:
        for document in list(owned):
            try:
                helper["close"](document, owned)
            except Exception:
                report["errors"].append(traceback.format_exc())
        try:
            fresh["measure_control"](
                helper, application, control_pin, owned, report, "healthy_control_after"
            )
            verifier(report)
        except Exception:
            report["errors"].append(traceback.format_exc())
        for document in list(owned):
            try:
                helper["close"](document, owned)
            except Exception:
                report["errors"].append(traceback.format_exc())
        try:
            require(
                digest(source) == input_pin["sha256"]
                and source.stat().st_size == input_pin["size_bytes"],
                "original native input changed",
            )
            require(
                script_hash == digest(Path(__file__)), "native contrast script changed"
            )
            require(
                all(digest(root / name) == value for name, value in initial.items()),
                "native helper source changed",
            )
            require(
                application.documents.count == 0 and not owned,
                "owned native documents remain open",
            )
        except Exception:
            report["errors"].append(traceback.format_exc())
        used = {
            Path(module.__file__)
            .resolve()
            .relative_to(root)
            .as_posix(): initial.get(
                Path(module.__file__).resolve().relative_to(root).as_posix()
            )
            for module in list(sys.modules.values())
            if getattr(module, "__file__", None)
            and Path(module.__file__).resolve().is_relative_to(root / "re/automation")
        }
        report["imported_helper_sources"] = used
        report["ended_unix_seconds"] = time.time()
        report["status"] = (
            "complete"
            if not report["errors"] and len(report["stages"]) == 5
            else "failed"
        )
        payload = (
            json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
        ).encode()
        (output / "Report.json").write_bytes(payload)
        (output / "Receipt.json").write_text(
            json.dumps(
                {
                    "report_sha256": hashlib.sha256(payload).hexdigest(),
                    "script_sha256": script_hash,
                    "strict_decode_qualified": False,
                    "native_capture_complete": report["status"] == "complete",
                },
                sort_keys=True,
                indent=2,
            )
            + "\n"
        )
    return report
