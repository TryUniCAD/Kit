from typing import TypedDict


# the fixture exposes project field names in the same shape as the api
class FieldName(TypedDict):
    name: str


# individual field values retain their text and field identity
class FieldValue(TypedDict):
    field: FieldName
    text: str


# field values are nested under the project item transport envelope
class FieldValues(TypedDict):
    nodes: list[FieldValue]


# project items carry an identity and their field values
class ProjectItem(TypedDict):
    id: str
    fieldValues: FieldValues


# the process accepts a project url and its complete item inventory
class SnapshotData(TypedDict):
    Project: str
    Items: list[ProjectItem]


# transport shaped fixtures exercise the command boundary without requiring organization credentials
def MakeSnapshot() -> SnapshotData:
    ItemRows: list[ProjectItem] = []
    for AreaName, PrefixName in (("SOLIDWORKS", "sw:"), ("Fusion", "fusion:")):
        for Index, StatusName in enumerate(("Todo", "In Progress", "Done", "Done")):
            FieldData = {
                "Title": "Feature <example> & details",
                "Area": AreaName,
                "Scope ID": PrefixName + str(Index),
                "Scope type": "Decoding scope",
                "Status": StatusName,
            }
            if Index == 1:
                FieldData["Feature progress"] = "Complete"
            if Index == 3:
                FieldData["Feature progress"] = "Verified"
                FieldData["Verification evidence"] = (
                    "https://github.com/TryUniCAD/Kit/blob/" + "a" * 40 + "/Report.md"
                )
            ItemRows.append(
                {
                    "id": AreaName + str(Index),
                    "fieldValues": {
                        "nodes": [
                            {"field": {"name": FieldName}, "text": FieldValue}
                            for FieldName, FieldValue in FieldData.items()
                        ]
                    },
                }
            )
    return {
        "Project": "https://github.com/orgs/TryUniCAD/projects/1",
        "Items": ItemRows,
    }
