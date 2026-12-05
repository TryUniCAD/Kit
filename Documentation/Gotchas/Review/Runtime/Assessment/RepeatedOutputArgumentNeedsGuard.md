# Repeated output arguments need their own guard

The transport fixture validated `--output-last-message` while emitting an ordinary report. Its malformed-continuation branch then reread the argument and derived another output filename. The path-security preflight reported that second argument-to-path flow; validation inside the earlier writer did not establish the later read's boundary.

Validate the complete destination against the attempt's fixed literal before any transport side effect. The corruption branch writes only the fixed second-attempt path. The guard uses an explicit refusal rather than an assertion, so optimized Python retains it.

Real subprocess checks build the production argument vector and invoke the fixture with traversal, absolute, wrong-phase and optimized-Python destinations. Each refuses before transport bookkeeping and preserves the report and outside-file sentinels. Ordinary and malformed continuation cases remain covered by the existing process suite.

[Repair evidence and limits](../../../../Changes/Review/Runtime/CompleteSourceAssessment.md)
