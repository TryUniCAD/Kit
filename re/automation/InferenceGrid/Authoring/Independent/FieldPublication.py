# SPDX-License-Identifier: MIT
import os
from OperationFields import Require


def output_path(output,path):
    output=output.parent.resolve(strict=True)/output.name
    name=output.name
    if os.name=="nt":
        name=name.split(":",1)[0].rstrip(" .")
    reserved={os.path.normcase(path.name+suffix) for suffix in ("","-journal","-wal","-shm")}
    Require(not (os.path.normcase(name) in reserved and output.parent.samefile(path.parent)),
            "output is reserved for the exposure store")
    Require(not os.path.lexists(output),"occupied output")
    return output

def publish(db, version, staged, output):
    db.execute("BEGIN IMMEDIATE")
    try:
        Require(db.execute("PRAGMA data_version").fetchone()==version,"exposure store changed during publication")
        os.link(staged,output)
    finally:
        db.execute("ROLLBACK")
