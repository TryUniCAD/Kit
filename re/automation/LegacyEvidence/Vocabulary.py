from copy import deepcopy
from pathlib import Path

from convert.adapters.Fusion.State.EncodeState import EncodeState
from convert.Formats.Fusion.DocumentCodec.Vocabulary.ReadVocabulary import ReadVocabulary


def legacy_vocabulary(state):
    schemas = {
        row.Value.ClassGuid: EncodeState(row.Value)
        for row in ReadVocabulary(Path(__file__).resolve().parents[3] / "src/convert/Formats/Fusion/DocumentCodec/Vocabulary/ApiAttributeClasses.json")
    }
    if len(schemas) != 7:
        raise ValueError("historical vocabulary requires exactly seven added attribute schemas")
    result = deepcopy(state)
    profiles = 0
    for segment in result["fields"]["Segments"]["tuple"]:
        profile = segment["fields"].get("Profile")
        if profile is None:
            continue
        classes = profile["fields"]["Classes"]["tuple"]
        selected = {row["fields"]["ClassGuid"]: row for row in classes if row["fields"]["ClassGuid"] in schemas}
        if not selected:
            continue
        if selected != schemas:
            raise ValueError("historical vocabulary profile schemas differ")
        profile["fields"]["Classes"]["tuple"] = [row for row in classes if row["fields"]["ClassGuid"] not in schemas]
        profiles += 1
    if profiles != 2:
        raise ValueError("historical vocabulary requires two complete profile catalogues")
    return result
