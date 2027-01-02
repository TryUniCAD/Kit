# A diff can add a line that starts with a plus sign

The [scanner patch scenario](../../../../tests/Policy/ReviewBundle/ScopedEvidence.cjs)
adds a file containing `+change scanner input`. Git prefixes the added line with another
plus sign. The collector rejected the resulting `++change scanner input` as a file header
and reported incomplete input for a one-line change.

Look for a changed line only after the hunk header. Within the hunk, the first sign
marks the change and any remaining signs belong to the content. Retain the original
text in the review packet. A truncated excerpt that ends before a changed line
still provides no usable diff.
