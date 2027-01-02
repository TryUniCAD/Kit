# Schema growth affects dispatch selection

The [queue rank check](https://github.com/TryUniCAD/Kit/actions/runs/53305412519/job/165080863699) counted 525 SQLite instructions for a selection with a 500 instruction limit. The optional admission check scanned the schema on every selection. Adding recovery tables and indexes increased that cost even when no batch reservation existed.

On a Windows ledger with 104 schema entries, the original lookup used 378 instructions. The named main.table_list pragma used five. Check the returned name and table type to distinguish a table from a view. For SQLite before 3.37, filtering sqlite_master by name first used 322 instructions on the same ledger.
