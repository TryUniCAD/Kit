# Open rectangle candidates and split plane ownership

## Open sketch lines

Confirmed on the registry `dim-linked` training and validation roles.
In all 12 baseline or edit archives the native sketch contains two separate
horizontal lines of equal length at different heights. The saved line
markers attach to pairs of points along two opposite sides. The pinned
reader used these four points to synthesize a second set of lines with two
invented sides. The rectangle fallback now checks that the saved coordinate
set is exactly the four corners and that exactly two resolved line records
cover two distinct rectangle sides. An invalid handle pair in the same span
does not identify a line. A separate four-edge marker run retains its profile.
The owner replay compares each native line's endpoints and construction
state and requires the decoded curve count to match.

## Split trim planes

Confirmed for the registry's single-plane Split layout on the
`split-body` training and validation roles. In the 12 baseline or edit
archives, the `moSplit_c` record contains a `moPlaneRef_w` declaration.
At 83 bytes after the class name is the `38 4a 00 00` field prefix,
followed by the unsigned 32-bit plane owner and instance stamp. The stamp
varies between independently captured roles. At least two split-surface
references repeat the split feature ID, the stamp and the plane owner in
that order. The owner resolves to the decoded plane in every archive.
The native graph lists the seed body feature and this plane as parents.

The supported rule requires the wrapper framing, the decoded plane owner
and the repeated surface-reference evidence. Other Split trim-tool
representations remain unverified. These checks use existing native
captures and establish offline reader behavior.
