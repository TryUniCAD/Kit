from dataclasses import dataclass as DataClass


# the short keyword reference and indexed path must remain available without opening either location
@DataClass(frozen=True, slots=True)
class SavedView:
    NameValue: str
    ModelPath: str
    Description: str
    IndexedPath: str
    ConfigId: int
