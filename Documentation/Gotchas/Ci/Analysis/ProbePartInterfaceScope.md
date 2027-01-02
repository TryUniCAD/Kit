# The revolution probe can change the inferred document hierarchy

The process probe compiles separately from the capture tools. Its substitute
types still share the interop namespace with the code scanned in the repository.

In the [C# analysis](https://github.com/TryUniCAD/Kit/actions/runs/53316543259/job/165115499345),
making the model document inherit the part type caused 30 unnecessary cast
reports across the capture sources. The actual model document can also be
an assembly or drawing.

Keep the part interface independent. Only the concrete probe part implements
it and inherits the model document. Preserve runtime casts in production
capture paths. Check the selection data and relation operand before use.
The compiled probe passed eight cases and 57 capture sources compiled
against installed interop. Hosted analysis must verify the findings.
