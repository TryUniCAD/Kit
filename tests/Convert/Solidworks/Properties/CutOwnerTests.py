from tests.Convert.Solidworks.Properties.RunPartText import (
    KPartProbe,
    KProjectPath,
    RunPartText,
)


# native cuts must retain their empty property scope only when both equation lanes are complete
def TestCutOwners() -> None:
    Source = KProjectPath / "re/automation/PairedCaptures/P04/solidworks-c1986308375a"
    Report = RunPartText(KPartProbe / "CheckCutOwners.py", Source)
    assert Report["read"] == 11
    assert Report["refused"] == [
        "Contents/CusProps",
        "Contents/Config-0",
        "Contents/Config-0-ResolvedFeatures",
    ]
