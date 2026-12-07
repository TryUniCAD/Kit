def CheckFaceLoop(Profile, Sketch, Entities, *, OperationKind="extrude"):
    if Profile["kind"] != "circle" or Profile["support"] != "seed_top_face" or Sketch["support_type"] != 2:
        raise ValueError("unsupported face profile region ownership")
    contours = Sketch.get("contours")
    if not isinstance(contours, list) or len(contours) != 1 or contours[0].get("closed") is not True:
        raise ValueError("face supported circle requires exactly one closed authored contour")
    segments = contours[0].get("segments")
    if not isinstance(segments, list) or len(segments) != 1 or len(Entities) != 1:
        raise ValueError("face supported circle contour segment roster differs")
    if segments[0].get("construction") is not False or segments[0].get("id") != Entities[0]["id"]:
        raise ValueError("face supported circle contour does not own its authored entity")
    if OperationKind == "simple_hole":
        return 1
    if OperationKind not in ("extrude", "revolve"):
        raise ValueError("unsupported face profile operation ownership")
    return 2
