# Mirror body mass selection fault

The installed API documents body-array `IMassProperty2.SelectedItems` for parts. The exact-host mirror pilot nevertheless raised `RPC_E_SERVERFAULT` at that setter after successful construction. This identifies the failing API boundary, not its internal cause or a general unsupported contract.

The capture instead calls `IBody2.GetMassProperties(1.0)` independently on both actual solid bodies, retains each twelve-value SI array and explicit density, and sums measured volume with volume-weighted measured centroids. Analytic expectations remain separate verifier controls. No selected-body assignment or formula-generated observation is used.

The source-bound failing receipt remains under `D:/KitRuns/MirrorBodyPrimaryRun01`; the primary and secondary cleanup failures are both retained. Native repair qualification is pending.
