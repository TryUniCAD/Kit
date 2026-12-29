# Scalar verification uses the frozen selector checkout

An owner and selector can run from different directories. Calling the owner's
copy of `CheckScalarBinding` for both can reject a valid selector because the
frozen gate includes the locations of the executing verifier files.

A split-checkout rehearsal on `b5b78fd9e5` reproduced the refusal even with
matching verifier bytes. Run `CheckOwnerScalar.py` through the cohort owner.
It imports the verifier from the configured selector in an isolated process.
The owner checks the selector revision and clean worktree before and after
that process. Preserve the frozen paths. Copying verifier files to another
directory does not transfer their binding.
