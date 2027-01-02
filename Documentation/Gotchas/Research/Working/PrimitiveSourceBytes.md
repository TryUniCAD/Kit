# Primitive source bytes

The plan generator compares compiler files directly with the committed blobs.
A clean Git status can hide CRLF translation and the generator then refuses
the source. Write the compiler and collector using LF and retain the pinned
example control when using sparse checkouts. The plan at 854f988097 was
generated after restoring those exact bytes.
