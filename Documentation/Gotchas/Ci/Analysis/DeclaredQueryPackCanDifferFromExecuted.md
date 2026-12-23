# A declared query-pack version does not prove execution

Expected: a trusted CodeQL configuration declaring C# query pack 1.9.2 executes that pack.

Observed: [PR #474 job 145848033690](https://github.com/TryUniCAD/Kit/actions/runs/47575543617/job/145848033690) loaded `JavaResearch.yml` and printed both 1.9.2 suite references, but query recording, query-loading paths and SARIF extension metadata identify 1.9.1. The retained artifact `15956207390` reports one `cs/useless-cast-to-self` finding between unresolved vendor types at `SolidWorksCapture.cs:510`. This was a fresh workflow run, not a failed-job retry. The precise pack-resolution cause is not established by this evidence.

Inspect the executed query paths and original SARIF extension version before claiming an upstream pack repair reached a scan. Preserve required COM conversions and every finding gate. For the documented object-returning retained-control API, an explicit `object` binding makes the actual source boundary visible before the required interface conversion. A fresh complete scan remains required; the declaration alone is insufficient evidence. [API return contract](https://help.solidworks.com/2024/english/api/sldworksapi/solidworks.interop.sldworks~solidworks.interop.sldworks.isldworks~getopendocumentbyname.html).
