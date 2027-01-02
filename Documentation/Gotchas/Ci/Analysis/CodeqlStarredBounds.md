# CodeQL can count a starred group as one tuple element

The joined profile check takes four rectangle coordinates followed by a height. Packing those arguments as `(*Shift, 25.0)` yields five numbers when `Shift` holds the four coordinates. The [Python analysis](https://github.com/TryUniCAD/Kit/actions/runs/53245692194/job/164891356877) on `5b8eac2cfdc3b0348e15e1b7c99794bd846c93bc` reported a two-element source at the [five-variable assignment](../../../../tests/Convert/Solidworks/JoinedSolids/JoinedView.py#L28).

Pass the four indexed coordinates and the height as five explicit values at each call. Keep the fixed-size tuple type, the unpacking and the blocking analysis.
