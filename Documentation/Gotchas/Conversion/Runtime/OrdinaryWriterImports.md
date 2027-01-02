# Ordinary writes must start with the dispatch code loaded

A write with values can be an ordinary construction request. It can even carry the measurement required for publication without being an editable interchange document.

On candidate `a1b20930e345ef9fe91e47e12abd5744e0f8f742` the first such call opened the commands package while the writer was already under its no-input audit. [Python 3.11 compatibility](https://github.com/TryUniCAD/Kit/actions/runs/53171779062/job/164655412499) and the [complete suite](https://github.com/TryUniCAD/Kit/actions/runs/53171779174/job/164655798062) both recorded that open before the later cleanup errors.

Candidate `6a51ef81d72119a136e066021bdad2c9b26690e2` fixed both [ordinary](https://github.com/TryUniCAD/Kit/actions/runs/53173311706/job/164660213464) [checks](https://github.com/TryUniCAD/Kit/actions/runs/53173311755/job/164660691442). A [separate native readback audit](https://github.com/TryUniCAD/Kit/actions/runs/53173311755/job/164660691365) still observed a file open when a complete part read first loaded the target selector. A native source can go straight back to the native writer.

Load dispatch, target selection and both projection paths with the public write API. Access the already initialized API registry and value builder inside the workflow functions to avoid a circular import when the CLI loads those workflows first. Keep both the [construction audit](../../../../re/tooling/sw2026/CheckScopedPlainWriter.py) and the [readback audit](../../../../re/solidworks/EncoderBoundary/CheckQualifiedPublication.py) in force for the whole call.
