# Fillet API constants must not add an unbound compiler dependency

The initial typed fillet source referenced the external constants assembly even
though native/capture identity pinned only executable and primary interop bytes.
A changed constants assembly could then change compiled API values without a
matching cache-identity change. The repaired builder uses named authored API
constants and only the existing primary interop reference. Reflection-only public
enum inspection retains exact external hash/build identity to establish numeric
knowledge; the compiled assembly reference roster proves no constants dependency.

The isolated compiler environment did not expose `Get-FileHash`, so its metadata
fixture uses disposed .NET SHA256 streams. A JavaScriptSerializer attempt then
encountered PowerShell wrapper cycles; `ConvertTo-Json` correctly serializes that
receipt. Both failed publication attempts remain retained separately from the
successful compiler/selector/enum proof in the fillet evidence directory.

[Exact metadata and repaired process evidence](../../../../re/automation/Acceptance/CatalogueFillet/EnumRepairProof.json)
retain the external hash/build identity and both unsuccessful receipt attempts.
