# Planning builds on Windows need UTF-8 input

## Expectation

Regenerating planning views should preserve source punctuation and labels.

## Observed behavior

The planning builder uses `Path.read_text()` without an explicit encoding for several maintained sources.
On the inspected Windows interpreter, the default locale decoded UTF-8 punctuation incorrectly.
Generated task descriptions then contained corrupted characters.

## Workaround

Run the builder with Python UTF-8 mode, including its check invocation:

```powershell
python -X utf8 -B re/automation/Planning/Build.py
python -X utf8 -B re/automation/Planning/Build.py --check
```

The maximum-worker-defaults task regenerated the affected views with UTF-8 mode before publication.
Source files and their intended text remain unchanged by this workaround.
