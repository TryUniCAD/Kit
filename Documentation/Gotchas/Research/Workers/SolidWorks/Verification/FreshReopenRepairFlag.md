# A SOLIDWORKS fresh-open repair flag invalidates the measurement

The phased 64-trial run produced 256 saved edits and 224 independently verified fresh reopens. Two other grouped opens returned no document, load error 2,097,152 and zero warnings. Both requested the default configuration. SOLIDWORKS defines this flag as `swFileRequiresRepairError`, referring to non-critical custom property data corruption. The desktop runner retains each error and rejects the affected group. A run that depends on a repaired file cannot attest the original bytes. [SOLIDWORKS 2026 load error enumeration](https://help.solidworks.com/2026/English/api/swconst/SOLIDWORKS.Interop.swconst~SOLIDWORKS.Interop.swconst.swFileLoadError_e.html)

| Staged saved edit | SHA-256 | Minimum available RAM within five seconds | Minimum available commit within five seconds |
| --- | --- | ---: | ---: |
| `Part0087Edit00.SLDPRT` | `a473869e18a60f880e0dea31a5769f8fcf42beb8784d2d9224ec6b5dc1fa0986` | 11.53 GiB | 8.12 GiB |
| `Part0156Edit00.SLDPRT` | `00f7784df17ee244223697855f199ffe2a9dda68da2197e20808b5492a31af85` | 12.16 GiB | 8.64 GiB |

The SHA-256 hashes were recomputed from the staged native bytes. The sample identifies the reported error. Its cause requires separate evidence. Windows did not report exhausted physical or committed memory at those times. SOLIDWORKS uses a different load flag for low resources. The telemetry covers physical RAM and commit and does not measure Windows GDI handles. See the [desktop workload measurements](../../../../../../re/automation/Acceptance/DesktopReaderWriter20261204/Capacity.json).
