# Closing a job handle ends the process that made it

## Expectation

A Windows job object with "kill on job close" looks like a safe way to end child
processes when their parent is killed.

## Actual boundary

When the parent puts itself in the job, it is a member like its children.
`pywin32` closes the job handle when the Python object is freed. If that happens
while the program still runs, Windows ends the program too, without a Python error.
See [job objects](https://learn.microsoft.com/windows/win32/procthread/job-objects).

## Workaround

Detach the handle from the Python object, as `hold_children` does in the
[rule to reader tool](../../../../re/automation/InferenceGrid/Authoring/Independent/RuleToReader.py).
Windows then closes it when the process exits or is killed, and ends the children.
