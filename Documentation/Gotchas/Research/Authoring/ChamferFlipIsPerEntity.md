# Chamfer flip readback requires the selected entity

Treating GetIsFlipped as a zero-argument feature-wide Boolean does not compile
against installed interop 34.4.1.1011. Reflection-only public metadata confirms
Boolean GetIsFlipped(System.Object Entity), with an integer Side for the distance
getter/setter. The one-edge builder gains selection access, requires exactly one
native selected edge, and supplies that edge before releasing access.

[Exact compiler/metadata evidence](../../../../re/automation/Acceptance/CatalogueChamfer/CompilerProof.json)
retains the initial failure and corrected pass. Actual native flag and distance-
side semantics remain unverified until the controlled oracle run.
