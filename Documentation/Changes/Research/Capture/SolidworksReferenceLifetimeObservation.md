# Reference lifetime observation

The reference launcher adds optional `-ObserveLifetime`. Ordinary runs retain the
30-second exit wait and make no additional SOLIDWORKS getters or window samples.
The diagnostic switch selects a fixed 180-second exit-wait deadline. It does not
repair or qualify the observed shutdown failures.

Use the existing source-pinned `RunReference.py prepare` followed by the normal
`RunReference.ps1` arguments. Add `-ObserveLifetime` only after a separate native
window authorization. `-CompileOnly` still returns before settings creation or
process launch. Native dispatch remains stopped for this campaign.

The diagnostic launcher creates `<phase>-lifetime-settings.json` once, before
launch. It binds the fixed timing/collection limits to the exact source revision,
source receipt and manifest hashes. `ReferenceOwner` verifies those settings
before diagnostic getters. Native and owner receipts carry the same settings
hash; owner receipt records whether the settings remained unchanged.

The existing owned application supplies primitive process ID, startup-completion,
user-control, background-control, command-in-progress, visibility and document-count
observations. Stages are attachment, `before_capture_call`, after phase or failure,
and immediately before the exit request. `before_capture_call` does not identify
the exact first healthy-control instruction. Getter failures retain explicit
unknown states, exception type, HRESULT and message hash. No additional application
or Frame object is acquired, and existing application setters are unchanged.

Window samples require the original PID, creation time, executable and session.
They retain at most 256 owned windows, child depth eight and 8192 PID-only
enumeration visits per sample. Class names and eligible top-level captions are
hashed. Child/control text and unrelated-window metadata are not read. Records
separate a dialog class from actual modality; no UI action is performed.

The monotonic origin is recorded immediately before `ExitApp`. After the existing
finalizer calls, the launcher waits only the remaining diagnostic interval and
records actual elapsed times separately from nominal sample times. If no exit
request occurred, the receipt names its fallback origin. Existing COM/finalizer
calls can block under the outer phase deadline; the diagnostic interval does not
add per-call deadlines. Normal exit still requires actual process exit. The
original forced-cleanup failure, exact-owned cleanup, source, mutex and unrelated
process gates remain required.

The [new stage packet](../../../../re/CadCampaign20261204/ReferenceNative/LifetimeObservation/Handoff.md)
retains source pins and Windows compiler/parser/public-entry evidence, plus two
ordinary self-exiting process checks. Those checks launch no CAD application and
exercise no vendor getters or GUI captions. Canonical source-pinned preparation
must be rerun after the candidate is committed. Native getter/window qualification
and all feature acceptance remain open. Historical a56/0153 failures and indices
are unchanged.

See the [blocking-limit gotcha](../../../Gotchas/Research/Workers/SolidWorks/Reference/LifetimeWaitDoesNotBoundComCalls.md)
and [PowerShell binding gotcha](../../../Gotchas/Research/Workers/SolidWorks/Reference/PowerShellNullStringBecomesEmpty.md).
