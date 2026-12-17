# Diameter operands can reuse length handles

The exhaust manifold sketch 133 uses the same class and index pair in
different dimension contexts. A shared lookup sent D14 to a point even
though it drives a diameter. Equal radii cannot disambiguate these circles.
Resolve the operand in its counted circle table and check its measurement.
Preserve separate profile references and leave unsupported owners empty.
