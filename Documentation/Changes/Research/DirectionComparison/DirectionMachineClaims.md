# One direction claim per Windows machine

Every direction owner on one Windows machine must use the same private
claim directory. The dispatcher obtains the common application data path
from Windows and requires the canonical directory
`TryUniCAD\Kit\DirectionClaims` beneath it. The configuration still pins
`direction_claims`. A missing folder, a redirect or a different location
blocks inspection and launch. The dispatcher never provisions this folder.

Before rollout, stop every old dispatcher. Restrict access to the trusted
owner, reconcile earlier split claims and ledgers, and preserve previous
claims byte for byte in the shared directory. Keep the originals. Hold any
split with uncertain history or conflicting claims. Do not retry an
interrupted run with a changed configuration. The check cannot discover
omitted historical directories or coordinate different machines.

Run `python -IB re/automation/InferenceGrid/Authoring/Independent/CheckDirectionClaims.py`.
Separate synthetic processes exercised the actual exclusive claim path
with a temporary machine directory and a stubbed pre-charge check.
An alternate directory and repeat attempts were refused. Only the first
owner could reopen and the claim stayed unchanged. A Windows lookup also
returned the same directory after changing the process ProgramData
variable. No live claims were written or CAD processes started.
