# Planning generation on Windows requires UTF-8 input

The planning builder reads source pages with Python's default text encoding. On a Windows Python 3.14 installation using a legacy code page, generation completed but misread UTF-8 arrows and punctuation. A later check under UTF-8 reported stale views.

Run `python -X utf8 re/automation/Planning/Build.py` and repeat the command with `--check`. Alternatively, set `PYTHONUTF8=1` for both commands. Keep hashed source files in canonical LF form and compare the generated manifest's source hashes against the committed bytes.

Inspect the diff for the task's generated output before publication. Regeneration leaves historical receipts and native artifacts unchanged. A passing check does not establish that the source records are current.
