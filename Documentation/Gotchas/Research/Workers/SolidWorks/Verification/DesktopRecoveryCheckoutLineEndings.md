# Exact checkout bytes for a desktop recovery

A recovery plan binds the Git revision and a digest of the installed research and SDK source files. Two clean Windows worktrees at the same revision can contain different bytes after Git line-ending conversion.

At revision `9ccabd711a73afd597dfe3d474c38c709afa3907`, 13 source files differed between the worktree that staged a selective-retry fixture and the checkout used to launch SOLIDWORKS. Converting CRLF to LF in memory explained every difference. The inventory digests began with `06ef0a38` and `5f6c3f77` respectively. The planner rejected the mismatched checkout before creating the retry campaign.

Start the retry from the original trusted runtime checkout with its original working-file bytes. For a test fixture, capture its plan on the checkout intended for the retry. Preserve the digest and the original campaign. [Retry procedure](../../../../../Changes/Research/Encoder/Desktop/TargetedDesktopVerificationRetries.md)
