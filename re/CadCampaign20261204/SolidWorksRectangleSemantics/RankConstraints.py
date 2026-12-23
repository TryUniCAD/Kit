from math import hypot


def rank_constraints(sketch):
    entities = {e.id: e for e in sketch.entities}
    (loop,) = sketch.closed_profile_entity_ids
    endpoints = [(identity, point) for identity in loop for point in ["start", "end"]]
    indices = {key: 2 * i for i, key in enumerate(endpoints)}
    rows = []

    def coordinate(reference, axis):
        entity = entities[reference.entity_id]
        if type(entity.geometry).__name__ == "PointGeometry":
            if not entity.fixed:
                raise ValueError(
                    "constraint rank requires the actual fixed origin proxy"
                )
            return None, getattr(entity.geometry.point, axis)
        point = getattr(entity.geometry, reference.point)
        return indices[(reference.entity_id, reference.point)] + (axis == "y"), getattr(
            point, axis
        )

    def pair_row(first, second, axis):
        row = [0.0] * len(endpoints) * 2
        for reference, sign in [(first, 1), (second, -1)]:
            index, value = coordinate(reference, axis)
            if index is not None:
                row[index] += sign
        return row

    for rule in sketch.constraints:
        if rule.suppressed:
            raise ValueError("suppressed native constraint unsupported")
        if rule.kind in ["horizontal", "vertical"]:
            identity = rule.references[0].entity_id
            row = [0.0] * len(endpoints) * 2
            axis = 1 if rule.kind == "horizontal" else 0
            row[indices[(identity, "start")] + axis] = -1
            row[indices[(identity, "end")] + axis] = 1
            rows.append(row)
        elif rule.kind == "coincident":
            rows.extend(pair_row(*rule.references, axis) for axis in ["x", "y"])
        elif rule.kind == "distance":
            first, second = rule.references
            dx = coordinate(first, "x")[1] - coordinate(second, "x")[1]
            dy = coordinate(first, "y")[1] - coordinate(second, "y")[1]
            norm = hypot(dx, dy)
            if norm <= 0:
                raise ValueError("distance constraint has coincident endpoints")
            rows.append(
                [
                    dx / norm * x + dy / norm * y
                    for x, y in zip(
                        pair_row(first, second, "x"),
                        pair_row(first, second, "y"),
                        strict=True,
                    )
                ]
            )
        else:
            raise ValueError("unsupported actual native constraint kind")
    matrix = [row[:] for row in rows]
    rank = 0
    for column in range(len(endpoints) * 2):
        pivot = next(
            (i for i in range(rank, len(matrix)) if abs(matrix[i][column]) > 1e-10),
            None,
        )
        if pivot is None:
            continue
        matrix[rank], matrix[pivot] = matrix[pivot], matrix[rank]
        value = matrix[rank][column]
        matrix[rank] = [v / value for v in matrix[rank]]
        for i in range(len(matrix)):
            if i != rank:
                value = matrix[i][column]
                matrix[i] = [
                    a - value * b for a, b in zip(matrix[i], matrix[rank], strict=True)
                ]
        rank += 1
    return {
        "native_constraints": sum(
            r.attributes.get("inferred") is not True for r in sketch.constraints
        ),
        "derived_closed_loop_seams": sum(
            r.attributes.get("inferred") is True for r in sketch.constraints
        ),
        "endpoint_coordinate_variables": len(endpoints) * 2,
        "constraint_equations": len(rows),
        "jacobian_rank": rank,
        "free_local_coordinates": len(endpoints) * 2 - rank,
        "state_provenance": "analytic Jacobian of the actual saved native rules and source-proved loop endpoint identities; no public fully_defined field is invented",
    }
