# Withdrawal accounting can stall after the registry drains

An idle wake result means there is no batch to capture. It can still leave
a stale request waiting for its final charge count. The queue retains the
full planned allowance in that case. Use the authorized follow mode or a
normal owner drain to publish withdrawals. The read-only probe intentionally
leaves receipts and charge accounting untouched.
