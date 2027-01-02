# A previous assessment can outlive its controller snapshot

A retained assessment remains on disk while the next gap wake runs.
Use only the current supervisor worker state and its matching report digest.
Never infer current completion from the presence of the output file.
