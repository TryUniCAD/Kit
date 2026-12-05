# Trigonometric residuals break exact expectation reconstruction

Independent report intake reconstructs the analytic expectation exactly. Equal-angle circular sums using platform `sin` and `cos` returned different tiny residuals on Windows and macOS, despite both native measured geometries passing the declared tolerance checks.

Use the proven rotational-symmetry identity for this full-circle, equal-hole recipe: its transverse centroid is exactly zero. Do not copy a measured residual, round an arbitrary expected result, relax exact report intake, or change geometry tolerances. Other circular configurations require their own analytic derivation.

The mismatch occurred on the count-four to count-three edit at source `af9ffb1294d7323940939c6b07808e54f9147fb7`. Both original reports and failed independent verification remain retained.
