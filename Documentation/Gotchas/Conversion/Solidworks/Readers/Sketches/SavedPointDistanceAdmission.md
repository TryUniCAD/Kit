# Saved point distance admission also affected the writer

The sized rectangle writer takes two dimension layouts from the reader table.
Putting the generation 19000 check in that shared table made the writer
reject its own dimensions even though all 16 saved sketch checks passed.

Apply the point distance overrides in MakeResolvedCtx only when reading a
saved source. Keep the writer path for the counted dimension array.
The 16 saved sketch cases and the sized writer process check passed together
after this change. These checks cover offline behavior only.
