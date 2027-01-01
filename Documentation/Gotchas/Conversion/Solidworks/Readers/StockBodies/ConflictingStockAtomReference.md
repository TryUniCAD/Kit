# A second stock can point at the first stock's atom

The two stock lists can each contain one solid with the expected owner and still contradict another saved reference. Setting the second boss's `f538` to the first boss's atom used to leave two projected bodies and a cut selection on all three generated cuts.

Check for a null `f538` on both bosses before projecting separate bodies. A later refusal in the sketch reader cannot undo an earlier projection. The `conflicting_stock_reference` case in `CheckThroughCutWriter.py` exercises this conflict on the measured example.
