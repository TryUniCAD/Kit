# Fillet validation and interop contracts

Configured authoring now explicitly rejects a non-object parameter map before reading its fields.
The written program is obtained with `TryGetValue` and reused for validation.
Fixed seed dimensions and radius bindings use exact equality of already finite numeric values.
No tolerance is added to those identity checks.

Native interface conversions retain their required casts through explicitly declared `System.Object` values.
This keeps typed COM selection, definition, and feature access intact when static extraction lacks the vendor type definitions.
Fillet measurement keeps frame flipping disabled through the equivalent short-circuit condition.
Qualification-only admission and the existing 0.5–5 mm radius domain remain unchanged.

The [failed C# analysis](https://github.com/TryUniCAD/Kit/actions/runs/47556685628/job/145788605656) reported 18 blocking results on head `a9570e1347df99b1f9486013cf5e457c93d9ed45`.
They comprised eleven unknown-type cast reports, four floating-point equality reports, and one report each for null access, repeated dictionary lookup, and a simplifiable condition.
[Artifact 15948337143](https://github.com/TryUniCAD/Kit/actions/runs/47556685628/artifacts/15948337143) retains the original SARIF and classifications.
The declared configuration requested C# query pack 1.9.2, but the executed SARIF and job log identify bundled pack 1.9.1.
The [interop gotcha](../../../Gotchas/Research/Authoring/UnknownFilletInteropTypes.md) records that evidence boundary.

Source inspection confirms retained interface casts, finite-number rejection, exact seed identity, and the original selection and domain guards.
No scanner query, classification, permission, or gate changed.
No native application or unit test ran for this repair.
Fresh C# analysis, compiler-process coverage, current-head CI, configured approval, and queue acceptance remain required.

The [next C# analysis](https://github.com/TryUniCAD/Kit/actions/runs/47557977383/job/145792649938) cleared all eighteen original results.
It identified two redundant parameter null conditions made always true by the explicit entry guard.
Those conditions are removed while the guard remains mandatory for every configuration path.
The [following analysis](https://github.com/TryUniCAD/Kit/actions/runs/47558587047/job/145794697168) exposed one remaining repeated lookup in the ordinary recipe branch.
That branch now obtains the unchanged reviewed parameter roster with `TryGetValue` before comparing its names.
