# Planning generation on Windows requires UTF-8 input

The planning generator reads text with Python's default encoding. On a Windows installation whose default is a legacy code page, a successful generation can misdecode UTF-8 punctuation and produce different views from the repository's UTF-8 inputs. A later check under UTF-8 then reports stale views.

Run generation and its check with `PYTHONUTF8=1`, and keep hashed source files in canonical LF form. Compare the generated manifest's source hashes against the committed bytes. The generator does not itself establish that its source records are current.
