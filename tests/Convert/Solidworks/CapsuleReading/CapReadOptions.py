from convert.adapters.base.WriteOptions import WriteOptions
from interchange.document.Models.DocumentModel import CadDocument


# an explicit matching target keeps public refusal independent of the destination requirements for unnamed streams
def CapReadOptions(Source: CadDocument, Quick: bool) -> WriteOptions:
    Encoder = "solidworks_quick_deflate" if Quick else "solidworks_classic_deflate"
    Locator = "C:\\Kit\\Capsules\\" + str(Source.metadata["name"]) + ".SLDPRT"
    return WriteOptions(values={"final_destination": Locator, Encoder: True})
