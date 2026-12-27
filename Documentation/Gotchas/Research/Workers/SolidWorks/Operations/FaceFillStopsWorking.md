# Face fill can stop working for a whole process

Changing a Delete Face feature to the fill option usually works. In some SOLIDWORKS processes `ModifyDefinition` starts to return false, and then every later fill in that process fails too, also in newly opened documents. Reselecting the face, clearing the selection, rebuilding first or writing the definition back unchanged does not help. A fresh process works again.

In one process the fill worked for 15 edits and then failed for the remaining 25. In another process all 40 edits worked. The cause inside SOLIDWORKS is unknown.

Rebuilding a saved part with a Delete Face fill or a filled surface fails in the same way. Three fresh processes each rebuilt copies of two rejected saves 20 times: one failed on every copy and the other two rebuilt every copy. A rejected rebuild of these features therefore does not show that the saved part is bad.

The recipe edit and the rebuild check report `Face fill unavailable in this process`. The capture route treats it like a lost process and repeats the phase in a fresh one, at most three times. This was observed in SOLIDWORKS 34.4.1.
