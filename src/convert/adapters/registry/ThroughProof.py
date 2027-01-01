from contextvars import ContextVar

from interchange.document.Models.DocumentModel import CadDocument

# only the regenerated projection and its selected writer may share the through cut proof
KThroughProof = ContextVar[tuple[CadDocument, object] | None](
    "measured_part_projection", default=None
)


# neither equal metadata nor an unrelated nested document establishes native reconstruction
def HasThroughProof(Document: CadDocument, Writer: object) -> bool:
    Current = KThroughProof.get()
    return Current is not None and Current[0] is Document and Current[1] is Writer
