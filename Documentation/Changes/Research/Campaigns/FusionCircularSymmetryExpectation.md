# Use exact circular symmetry for deterministic expectations

The full-circle pattern's independent center-of-mass expectation now uses exact rotational symmetry: equal holes at equally spaced angles have zero transverse centroid for every supported integer count of two through eight. The remaining solid therefore has center `[0, 0, 5]` millimetres. Volume and all native measurement checks remain required.

Previously, summing platform `sin` and `cos` results produced different tiny residuals on Windows and macOS. A native phase-B report passed native geometry checks but failed exact independent expectation reconstruction at the current revision. Using the mathematical identity removes the platform dependency without changing tolerances or accepting mismatched reports.

Evidence: source `af9ffb1294d7323940939c6b07808e54f9147fb7`, circular count four-to-three edit, retained phase-B artifacts in `KitFusionCircularScaleAf9BResult20261204`. Prior expected X residuals were `6.055761952500853e-17` and `8.074349270001139e-17` millimetres. Fresh canonical native verification remains required for this source correction; no complete decoder or feature acceptance is claimed.
