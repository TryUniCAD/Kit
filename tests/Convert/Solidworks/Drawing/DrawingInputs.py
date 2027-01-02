from hashlib import sha256 as HashBytes
from pathlib import Path as FilePath

# pin each inspected control independently of its location and the report produced by the reader
KDrawingPins = {
    "angled": "69b62cd161d7f6aab7e579a8d9d049319e824372b6e551e18ba73cfcf2d578db",
    "coincident": "6e2fbeaeb9de153b92063aecd4b992debbf376c4db44b8357505638e1c1b0e4c",
    "large": "f74662bab6398bfe88a845c59c94ef79717250089afb695594816018bfecee14",
    "minimal": "7253fefd393bf4c32ee5c59b31ca12eb9d3a4562b67158e0552686ba6318beed",
    "multisheet": "56679cf82f74477080da4e77a1d44a6a9687be9b7cf418350471cebb724435d2",
    "orient-front": "fd570cf3e20bb11a7c4bbd5bfc85a1616e4bc5a9844aef976dab89c6a0a4a800",
    "orient-iso": "fd570cf3e20bb11a7c4bbd5bfc85a1616e4bc5a9844aef976dab89c6a0a4a800",
    "orient-right": "fd570cf3e20bb11a7c4bbd5bfc85a1616e4bc5a9844aef976dab89c6a0a4a800",
    "orient-top": "fd570cf3e20bb11a7c4bbd5bfc85a1616e4bc5a9844aef976dab89c6a0a4a800",
    "projected": "2484e08660cd0e74f22042ff1904932b884af7012aec166700413189d5f310b9",
    "scale3": "fd570cf3e20bb11a7c4bbd5bfc85a1616e4bc5a9844aef976dab89c6a0a4a800",
    "standard": "93f39020dc6a33a182611038f72ef3299962dbbf563e885898aa4d5f23777a75",
}


# the inspection controls retain saved metadata independently of the original private drawing files
def ReadDrawing(CaseName: str) -> bytes:
    Folder = (
        FilePath(__file__).resolve().parents[4]
        / "re/solidworks/SheetInventory/Controls"
    )
    Payload = (Folder / f"{CaseName}.SLDDRW").read_bytes()
    assert HashBytes(Payload).hexdigest() == KDrawingPins[CaseName]
    return Payload
