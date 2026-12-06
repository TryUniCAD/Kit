# Catalogue native retry backoff

Confirmed owned catalogue infrastructure failures now use the existing desktop admission cooldown before a replacement launch.
The first registration timeout is counted without a cooldown. Repeated registration timeouts within 90 seconds reduce admission temporarily.
Other retryable failures apply the existing three-second initial cooldown. Author failures and clean reopen failures have separate counters.

Each failed `Lifetime.json` retains its original `retry_kind`, phase operation and `native_retry_backoff` decision.
The three-attempt group limit, confirmed owned exit requirement, source hashes and independent fresh verification remain enforced.
No option is required. Existing standalone desktop callers retain their previous counter behavior.

CF3 at source `e67d1217541b2f1dc831e460991e154f5c00651b` recorded two owned registration timeouts while its summary reported zero.
The catalogue recovery path did not call the existing capacity backoff. That observation does not establish a native crash cause.
The repair does not claim that later native crashes or registration failures are prevented.

The shared Windows integration selection adds `Retry` to `CommitMarginTests.py`.
Its owned process peers check registration counting, actual delayed admission, author/reopen accounting and unrelated process survival.
The controlled Windows process proof passed in 4.74 seconds without launching CAD.
[Source-bound proof](../../../../../../re/automation/Acceptance/CatalogueRetryBackoff20261205/ProcessProof.json) retains the command, source hashes and checked boundaries.
Native CAD acceptance and conversion qualification remain separate.
