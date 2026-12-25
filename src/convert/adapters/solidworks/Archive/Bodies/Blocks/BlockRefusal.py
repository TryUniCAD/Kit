from convert.adapters.solidworks.Archive.Bodies.BodyUnsupported import BodyUnsupported


# every archived body refusal needs one prefix so callers can separate it from missing classes
def BlockRefusal(ReasonText: str) -> BodyUnsupported:
    return BodyUnsupported(f"unsupported SOLIDWORKS archived body {ReasonText}")
