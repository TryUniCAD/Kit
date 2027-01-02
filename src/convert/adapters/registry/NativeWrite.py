from convert.adapters.registry.NativeHistory import CheckHistory
from convert.adapters.registry.NativeReadOnly import CheckReadOnly
from convert.adapters.registry.ThroughProof import HasThroughProof
from interchange.document.Models.DocumentModel import CadDocument


# direct writers require both native history qualification and inspection export restrictions
def CheckNative(Document: CadDocument, Writer: object | None = None) -> None:
    CheckHistory(Document, WritesThrough=HasThroughProof(Document, Writer))
    CheckReadOnly(Document)
