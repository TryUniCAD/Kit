# Codex continuation requires private persisted state

An ephemeral Codex session cannot be resumed after its process exits: Codex 0.171.0 reports that no rollout was found. A restarted source reader also cannot create an existing exclusive receipt.

Keep the session home private across the bounded review containers, resume the exact thread identity, and append only to a receipt bound to the same immutable manifest. Persist rotated account credentials before deleting the entire private home. The loopback process fixture verifies retained context and reads across disposable containers.
