# A withdrawn state alone does not settle a request budget

A stale request might be expected to release unused capture capacity when its
registry report says `withdrawn`. A report can instead be missing, malformed,
name another request, or contain an impossible charge. Trusting its state alone
can release capacity that the registry may still spend.

Retain the full planned charge until the report identifies the request and its
integer charge is within that request's planned count. The registry publishes the
request id with its ledger count after it has stopped selecting the stale request.
