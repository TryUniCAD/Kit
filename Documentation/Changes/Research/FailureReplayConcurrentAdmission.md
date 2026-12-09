# Concurrent failure replay admission

The research controller prepares the canonical native capture seal outside its SQLite write transaction when running `failure-replay`. It rechecks the original job, native result, receipt, definition and fingerprint before atomically recording the seal, replay job and request. Concurrent requests for the same replay share one job and seal. Existing decoder cache writes can finish while seal preparation is in progress.

An operator can recover a failed sealed replay once by selecting the original decode job and providing the previous failed replay receipt.

```text
kit research controller --store STORE failure-replay --cluster CLUSTER --job ORIGINAL_JOB --retry-receipt FAILED_RECEIPT
```

The previous replay must belong to the same cluster and input, carry the SQLite write-lock failure from recovery, and predate the current replay source fingerprint. The recovery uses the same canonical native capture seal, preserves the failed job and records a separate bounded job. Repeating the recovery returns the existing job.

The Windows process regression ran two concurrent controller requests and a separate recovery cache writer. The cache write settled while both requests waited after seal verification. The requests produced one replay job and one seal. The regression also verified one additive recovery from a preserved failed receipt. The local proof hash is `238cc010cf6efa4b87548c46d46248f009a746e96a431b8ba5e0f76fdfb05672`. The fixture made zero SOLIDWORKS or model calls.
