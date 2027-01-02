from interchange.document.Models.DocumentModel import AssemblyData, CadDocument


# failed nested evidence must leave exactly the original root constraints and their referenced entities
def CheckPartial(
    Document: CadDocument, Baseline: AssemblyData, Linked: bool, Contrast: str
) -> None:
    Assembly = Document.assembly
    assert Assembly is not None and Document.validate() == ()
    assert not Assembly.documents
    assert len(Assembly.mates) == 121 and len(Assembly.mate_entities) == 282
    assert Assembly.mates == tuple(
        Entry
        for Entry in Baseline.mates
        if Entry.owner_definition_id == Baseline.root_definition_id
    )
    assert Assembly.mate_entities == tuple(
        Entry
        for Entry in Baseline.mate_entities
        if Entry.owner_definition_id == Baseline.root_definition_id
    )
    Codes = {Entry.code for Entry in Document.diagnostics}
    Missing = Contrast == "missing"
    assert ("sldasm.nested_mates_missing" in Codes) == Missing
    assert ("sldasm.nested_mates_unmapped" in Codes) == (not Missing)
    assert ("sldasm.component_decode_failed" in Codes) == (Linked and not Missing)
