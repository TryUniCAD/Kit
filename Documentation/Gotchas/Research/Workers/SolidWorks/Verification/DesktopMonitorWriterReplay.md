# Windows desktop monitoring and native writer replay

The desktop runner samples Windows CPU and memory through `ctypes`. The plain-part constructor installs a Python audit hook to catch attempts to read external state during native byte generation. Python delivers audit events from all threads in that process to the hook.

On the six-runner desktop campaign, SOLIDWORKS passed 40 original measurements and 40 fresh saved-edit reopens. During the fourth trial's receipt attachment, a Windows counter call overlapped construction. The monitor recorded `native preparation attempted external access: ctypes.call_function` and replay rejected the writer input. Replaying the same retained input and locator in a fresh process reproduced the candidate bytes.

Run SDK generation and receipt replay in separate Python processes from the desktop sampler. Keep the audit hook, the exact candidate-byte comparison, and the resource sampler enabled. A native measurement alone cannot replace a failed writer receipt. The [desktop measurement results](../../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json) record the attempted campaign separately.
