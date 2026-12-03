# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright (c) 2026 Parashell, Odin Glynn-Martin

from argparse import ArgumentParser
from pathlib import Path as FilePath


# fusion preparation and publication need distinct evidence requirements within the shared cli
def AddFusionMut(Candidate: ArgumentParser, Published: ArgumentParser) -> None:
    _ = Candidate.add_argument("Source", type=FilePath, metavar="SOURCE.json")
    _ = Candidate.add_argument("Destination", type=FilePath, metavar="DESTINATION.f3d")
    _ = Candidate.add_argument(
        "--finish-mode",
        dest="FinishMode",
        choices=("shared", "direct-modern-v1"),
        default="shared",
        help="Select the generated Fusion appearance relationship",
    )
    _ = Published.add_argument("Source", type=FilePath, metavar="SOURCE.json")
    _ = Published.add_argument("CandidatePath", type=FilePath, metavar="CANDIDATE.f3d")
    _ = Published.add_argument("ReceiptPath", type=FilePath, metavar="RECEIPT.json")
    _ = Published.add_argument("Destination", type=FilePath, metavar="DESTINATION.f3d")
    _ = Published.add_argument(
        "--evidence",
        dest="EvidencePath",
        type=FilePath,
        required=True,
        metavar="DIRECTORY",
    )
