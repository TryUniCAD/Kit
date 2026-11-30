# Review process working directory

A generated-coverage fixture can place its request inside the trusted checkout but still have it rejected when the review process runs from a separate temporary worktree. The input boundary uses the process working directory as its root, independently of `GIT_WORK_TREE`. Run the process from the checkout containing the request while retaining the isolated Git worktree in the environment. On macOS, resolve temporary checkout paths before comparing them with Docker bind arguments because `/var` resolves to `/private/var`.
