from tests.Convert.Solidworks.Properties.RunPartText import (
    KPartProbe,
    KProjectPath,
    RunPartText,
)


# measured sketch only reopens must expose empty properties and keep malformed managers unsupported
def TestSketchOnlyProps() -> None:
    Source = (
        KProjectPath
        / "re/automation/PairedCaptures/P02/solidworks-4a9e35f34a39"
    )
    Report = RunPartText(KPartProbe / "CheckSketchOnlyProps.py", Source)
    assert Report["read"] == [
        "P02-solidworks-baseline-a.SLDPRT",
        "P02-solidworks-baseline-b.SLDPRT",
        "P02-solidworks-edit-diameter_mm-16.SLDPRT",
        "P02-solidworks-plane-yz.SLDPRT",
        "P02-solidworks-units-inch.SLDPRT",
    ]
    assert Report["refused"] == [
        "manager policy",
        "trailing data",
        "wrong file owner",
    ]
