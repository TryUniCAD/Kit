# SPDX-License-Identifier: MIT


def record_backoff(capacity,life):
    if life.get('exit_observed') is not True:
        raise ValueError('catalogue retry backoff requires confirmed owned process exit')
    reason=life['retry_kind']
    operation=life['operation']
    if operation not in {'author','reopen'}:
        raise ValueError('catalogue retry backoff requires a native phase operation')
    decision=capacity.native_retry_backoff(reason,0,operation=operation)
    life['native_retry_backoff']={'reason':reason,'operation':operation,**decision}
    return life['native_retry_backoff']
