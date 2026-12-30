# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.

from importlib import import_module
from typing import cast
from hashlib import sha256
from json import dumps
from pathlib import Path
from pytest import MonkeyPatch as PatchType
from sys import path as ModulePaths
from subprocess import run
from sys import executable

from pytest import raises

# replay uses the same public commands as the exported regression
KRootPath = Path(__file__).resolve().parents[3]


# the third input must prove an actual dependency after the isolated controls
def CheckPromotion(TmpPath: Path, MonkeyPatch: PatchType) -> None:
    MonkeyPatch.setattr("sys.path", [str(KRootPath / "re/automation"), *ModulePaths])
    Validate = import_module("CodecPromotion.Contract").validate
    Cases: list[dict[str, object]] = []
    Prefix = "/document/feature_timeline/$tuple/"
    for Shape in ("circle", "rectangle", "cuboid"):
        Sample = f"re/Fusion/LocalOracle/PublicAdapter/{Shape}.authoring.json"
        Cases.append(
            dict(
                file=Sample,
                sha256=sha256((KRootPath / Sample).read_bytes()).hexdigest(),
                expect={
                    "/document/sketches/$tuple/0/entities/$tuple/0/geometry/$type": (
                        "CircleGeometry" if Shape == "circle" else "PointGeometry"
                    ),
                    Prefix + "0/kind/value": "reference",
                    Prefix + "0/sketch_id": "sketch",
                    "/document/sketches/$tuple/0/id": "sketch",
                    Prefix + "0/suppressed": False,
                    "/document/parameters/$tuple/0/value/value": 17.0,
                },
            )
        )
    Checks = cast(dict[str, object], Cases[-1]["expect"])
    Checks.update(
        {
            Prefix + "0/id": "sketch",
            Prefix + "1/id": "extrude",
            Prefix + "1/kind/value": "extrusion",
            Prefix + "1/input_feature_ids/$tuple/0": "sketch",
            Prefix + "1/suppressed": False,
        }
    )
    Contract = dict(
        mode="reader", target_suffix="", cases=Cases[:2], composed_cases=Cases[2:]
    )
    VerifyMeasured(Cases)
    Request = TmpPath / "Contract.json"
    _ = Request.write_text(dumps(Contract))
    Command = [
        executable,
        str(KRootPath / "re/automation/CodecPromotion/CheckContract.py"),
        str(Request),
    ]
    _ = run(Command, check=True)
    for Invalid in (Cases[:0], Cases[:1]):
        with raises(ValueError):
            Validate(dict(Contract, composed_cases=Invalid), ())
    with raises(ValueError):
        Validate(Contract, [Cases[-1]["sha256"]])
    for Field, Value in (
        ("0/sketch_id", "unrelated"),
        ("0/suppressed", True),
        ("1/suppressed", True),
        ("1/id", "sketch"),
        ("1/input_feature_ids/$tuple/0", "other"),
        ("0/kind/value", "datum"),
    ):
        Previous = Checks[Prefix + Field]
        Checks[Prefix + Field] = Value
        with raises(ValueError):
            Validate(Contract, ())
        Checks[Prefix + Field] = Previous
    Checks["/document/parameters/$tuple/0/value/value"] = 42.0
    _ = Request.write_text(dumps(Contract))
    assert (
        "codec regression for " + str(Cases[-1]["file"])
        in run(Command, capture_output=True, text=True).stderr
    )


# measured writer promotion must reject reused archives across the two qualification groups
def VerifyMeasured(Cases: list[dict[str, object]]) -> None:
    Validate = import_module("CodecPromotion.Contract").validate
    Measured: list[dict[str, object]] = []
    for Index, Sample in enumerate(Cases):
        Basename = f"Control{Index}.sldprt"
        Evidence = dict(
            file="re/Measurement.json",
            sha256="d" * 64,
            output_basename=Basename,
            native_locator="C:\\KitSdkCandidates\\" + Basename,
            archive_sha256=str(Index) * 64,
        )
        Measured.append(dict(Sample, native_measurement=Evidence))
    Contract = dict(
        mode="writer",
        target_suffix=".sldprt",
        cases=Measured[:2],
        composed_cases=Measured[2:],
    )
    Validate(Contract, ())
    Measured[-1]["native_measurement"] = Measured[0]["native_measurement"]
    with raises(ValueError, match="distinct measured output archives"):
        Validate(Contract, ())
    del Measured[-1]["native_measurement"]
    with raises(ValueError, match="unexpected qualification case fields"):
        Validate(Contract, ())
