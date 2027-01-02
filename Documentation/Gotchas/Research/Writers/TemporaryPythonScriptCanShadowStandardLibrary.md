# Temporary Python scripts can shadow the standard library

A synthetic writer smoke stored directly in a shared temporary directory can
fail before its own imports run. Python searches the script directory first;
an unrelated `dis.py` there shadowed the standard library module used by
`dataclasses`. Run the smoke from a separate temporary directory instead.
The isolated synthetic subprocess smoke passed with that change.
