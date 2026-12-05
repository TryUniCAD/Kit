# Constant-radius fillet selection requires topology evidence

A corner coordinate does not identify a persistent native edge. Edge enumeration
order can change and a coordinate can match multiple candidates within the chosen
tolerance. Selecting the first match can therefore fillet a different owner.

The bounded research builder derives both endpoints from the generated block's
semantic dimensions, requires a straight edge and exactly one endpoint-pair match,
and refuses zero or multiple matches before fillet creation. It records selected
edge geometry again through native definition selection access after save/reopen.
Display-unit changes do not change the metre-valued API coordinates. The explicit
1e-9 m tolerance is challenged on both sides by the compiler-process fixture.

[The scoped contract](../../../../re/automation/Acceptance/CatalogueFillet/README.md)
retains pending native proof and the unsupported profile/domain boundaries.

A separate compiler-provenance trap is adding an external constants assembly when
capture identity pins only executable and primary interop bytes. Even compile-time
enum values can then change without invalidating the capture cache. The builder
uses explicit named API constants and the existing primary interop reference;
it adds no third external runtime/compiler dependency.
