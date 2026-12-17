# Vendored policy-sentry package paths

The upstream policy-sentry distribution includes a Python package named `bin`. The repository's generic `[Bb]in/` ignore pattern hides it, even though its Python files are required by the package. The exact vendor directory is explicitly unignored; its source inventory and hashes are checked by the path policy. Do not force-add ignored artifacts or generalize the exception to other `bin` directories.
