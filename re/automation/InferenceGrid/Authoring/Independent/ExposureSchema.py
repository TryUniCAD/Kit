# SPDX-License-Identifier: MIT
"""Check the shared exposure store before consuming its contents."""

TABLES = {
    "exposure": [("worker", "TEXT", 0, 1), ("token", "TEXT", 0, 2), ("owner", "TEXT", 0, 0)],
    "frozen": [("identity", "TEXT", 0, 1), ("payload", "TEXT", 1, 0)],
    "refused": [("baseline", "TEXT", 0, 1), ("slot", "TEXT", 0, 2), ("reason", "TEXT", 0, 0)],
}


def CheckSchema(db):
    tables = {
        row[0]
        for row in db.execute(
            "select name from sqlite_master where type='table' and name not like 'sqlite_%'"
        )
    }
    if (
        tables != set(TABLES)
        or db.execute("select 1 from sqlite_master where type in ('trigger','view') limit 1").fetchone()
    ):
        raise ValueError("exposure store schema mismatch")
    for table, expected in TABLES.items():
        actual = [(r[1], r[2].upper(), r[3], r[5]) for r in db.execute("pragma table_info(" + table + ")")]
        if actual != expected:
            raise ValueError("exposure store schema mismatch: " + table)
    if db.execute("pragma integrity_check").fetchall() != [("ok",)]:
        raise ValueError("exposure store integrity check failed")
