# Integer matrix comparisons can hide later assertions

A tuple of integer identity rows compares equal to the corresponding floating-point rows in Python. In the [opening Mypy job](https://github.com/TryUniCAD/Kit/actions/runs/53279335123/job/164998184874), comparing the variable-length tuple of three-float rows with nested integer literals caused the following translation assertions to be reported as unreachable. The same issue occurred for the quarter turn.

Use floating-point rows for these binary64 comparisons. Preserve the exact equality of the [expected matrix, translation and direction](../../../../tests/Convert/Solidworks/Drawing/Orientation/ViewTurnTests.py). Run Mypy on the resulting revision and keep the drawing archive cases in shared integration.
