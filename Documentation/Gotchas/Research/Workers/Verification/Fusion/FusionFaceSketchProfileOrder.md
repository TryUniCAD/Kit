# Face-supported sketches include inherited profiles

The campaign's rectangular-pattern builder expected `Sketch.profiles.item(0)` to be its newly drawn circle. On the block's top face, Fusion returned the surrounding face region instead. The seed measured 11,858.628330588454 cubic millimetres rather than the independently expected 8,141.371669411541; the resulting feature pattern could not intersect the original body.

Native direction readback confirmed positive X, count two, and 15 mm spacing. The failed assumption was profile ordering. Select the unique single-loop, single-curve profile whose source entity casts to `SketchCircle`, and reject ambiguous profiles. Retain the independent mass and bounds checks after creation.

Evidence: native job `216ab6f550dcdb1d76eb3c8bf5216553`, source `57e6d88bf245d9a201e895fd7aea25e36fca307a`, `PatternProbe.json` SHA-256 `00b30fe9619a35b97d089ea2fe9abf35ba58d0d1c3e704eff0348201f86c3e4f`. The correction requires a new native capture before qualification.
