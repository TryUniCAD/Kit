from tests.Convert.Api.ApiTestPaths import KRootPath


# table structure carries the contract while prose and vendor evidence can evolve independently
def ReadMatrix(Heading: str) -> dict[str, dict[str, str]]:
    Source = KRootPath / "Documentation/Reference/Operations/SupportMatrix.md"
    _, Section = Source.read_text(encoding="utf-8").split(f"\n## {Heading}\n")
    Columns, Divider, *TableRows = (
        tuple(Value.strip() for Value in LineText.split("|")[1:-1])
        for LineText in Section.partition("\n## ")[0].splitlines()
        if LineText.startswith("|")
    )
    assert len(Columns) == len(set(Columns)) == len(Divider)
    Matrix = {
        Cells[0]: dict(zip(Columns[1:], Cells[1:], strict=True)) for Cells in TableRows
    }
    assert len(Matrix) == len(TableRows)
    return Matrix
