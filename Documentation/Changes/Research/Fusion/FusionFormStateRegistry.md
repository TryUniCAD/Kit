# Preserve parsed Fusion form state in native reports

The native document reader already decodes T-spline form records, but `kit decode --layer native` failed when semantic-state serialization reached `TsplineSurf`. The explicit registry omitted five boundary-representation records and fourteen form/cage records that occur in the same parsed document.

The registry now admits those nineteen existing frozen dataclasses by exact type. It retains their declared fields through JSON and restores an equal native model. It adds no general serializer, native grammar, donor payload, writer behavior or strict feature acceptance.

The three existing `PlaneFirst`, `PlaneSecond` and `PlaneReopened` archives exercise the complete saved-model boundary in `tests/Research/Archives/FusionState/FusionFormStateTests.py`. All three passed locally with the task checkout explicitly selected through `PYTHONPATH`. The separate [diagnosis](../../../../re/CadCampaign20261205/PlaneState/Diagnosis.json) records two fresh-process native CLI repeats per archive, exact restored-model equality and unknown-field/type/tail refusals.

These archives are three saves of one design. They are not independent feature holdouts. Strict decoding still refuses the unqualified `DcTSplineFeature`, and the retained ACT bulk tails remain unresolved. No feature family is complete and no native acceptance is claimed. The complete-suite merge-queue planner discovers the integration module through its existing collection path; no separate runner or skip is introduced.
