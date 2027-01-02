# Check synthetic packing against stock accounting

Packing remains held. No native measurements, unseen validations or original
retries occurred. The first blocker is `known_oracle_identity_missing`.
Independent native capture, a six-phase attestation route and owner review
also remain outstanding.

## Run the offline check

Use the [process checker](../../../../re/tooling/sw2026/CheckSyntheticPacking.py)
with Windows Python 3.14 and trusted local copies of the private six-role
packer and stock accounting tools. These tools, the SDK extraction and the
synthetic evidence are external dependencies. Supply trusted script paths
separately from evidence. Run on stable local storage.

```powershell
& $python -I -B re/tooling/sw2026/CheckSyntheticPacking.py --packer $packSix --accounting $crossCheck --packet $packet --packet-sha256 $packetPin --arguments $arguments --arguments-sha256 $argumentsPin
```

Keep the original absolute observation paths. Supply the portable JSON
argument list without the stage and the exact binary output of `construct`,
including its final LF. Retain the two SHA-256 values independently before
verification. Never replace a failed pin with a digest from submitted data.

The accounting process checks the journal and frozen ledger first. The
checker compares both session and attempt identifiers and requires all six
roles in order. A separate `check` process reads the packet on standard input,
replays the evidence and reconstructs the canonical bytes. Only agreement
on the pinned digest returns a synthetic summary and exit 0. Refusal returns
2 with empty standard output. The command issues no receipt or authority.

## Process evidence

The stock run used owner dispatch revision `e69ab5ad7d` and generator
`d8feb8edf3`. A separate copy of the portable adapter used the full stock
helper inventory. Its bundle digest was
`c8cd011cf1bbd5ca41476d3417072e90c16c36cd11fe82a448fc3ef36b7c0565`.
The original reader and accounting checker stayed unchanged.

For attempt `a8625664`, the inventory came from the pinned stock file list.
The session came from the frozen owner, attempt, phase, terminal and ledger
bindings. The adapter replayed those inputs before construction. The
47,923-byte packet had SHA-256
`68917f9d8b21b9c91106722a713f01913c1bebd3195129d9e2ee5892d841d40c`.
The argument list had SHA-256
`93b91d5b0de8894c6dc2f86ce893f14d6a371dda8ae6888aecdf2d6f7f75a7e2`.

Both processes exited 0 with 81 files, eight decisions, six returned
synthetic charges, 13 states and 278 numeric checks. The
[different attempt](../../../Gotchas/Research/Encoder/StockPackingAttempt.md)
exited 2 with empty standard output. The legacy five-phase packer remains
unchanged. Neither synthetic run proves a native edit, save or reopen.
