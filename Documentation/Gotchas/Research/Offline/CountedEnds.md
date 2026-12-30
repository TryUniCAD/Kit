# Inferred rectangles can mask counted edges

Four corners can exist even when a chamfer interrupts the rectangle.
Sketch 38 of SOMBRERETE DE BIELA exposed a synthetic right angle at D4
where the counted endpoints give 45 degrees. Verify the ordered endpoints
before keeping the inferred profile. During mutation checks follow the
scalar stream offset because removing a dimension can reassign its label.
