# Isolated Python omits the script directory

An operator can expect a neighboring module import to work when using
`python -I`. Isolated mode removes the script directory from the import path.
The direction profile builder adds the approved capture checkout's resolved
module directory before it imports the existing owner modules. The synthetic
process smoke exercises the builder with `-IB`.
