# Scoped review can lose the runtime failure category

The private runtime already classifies selected failure text, but the adaptive finalizer previously retained only the exception class. An early provider failure could therefore report `RuntimeError` without enough information to distinguish its cause. The bounded category receipt retains only fixed classifier outcomes and guarded event codes; unknown input stays unknown and no freeform error text is saved. Failures before this change cannot be reconstructed, and the repair has no effect until deployed through the trusted workflow.
