# The following member can supply a plausible but wrong point id

The distance between successive marker prefixes includes the next
member's mode and two identifiers. In sketch 106 of the pinned example
the point at marker 85708 owns id 3. Reading at marker plus 138 yields
the next id, 6. Start the cursor ten bytes before the marker and finish
132 bytes after it. Recover the local id from this member. Only assign
a point slot after the typed cursor and table boundary agree.

[Source mutations](../../../../../re/automation/Acceptance/CountedPoints/Challenge.py)
