# Windows keys for the ACT contrast preflight

The root's first native ACT contrast attempt refused its helper source pins before controls, documents or exports. The root separately verified that the expected PC source hashes matched. The script's root-relative `str(Path)` keys used Windows backslashes while the accepted keys used forward slashes.

A separate [Windows repair stage](../../../../../re/CadCampaign20261204/FusionActTail/WindowsRepair/README.md) adds `CaptureContrastWindows.py`, changing only the initial source-census key and imported-module source key/lookup to `.as_posix()`. Accepted hashes and native/input/control/ownership checks stay unchanged. The original source-pinned audit packet and historical script remain immutable.

The new copy passed AST parsing, exact expected AST-diff comparison, Black and a Windows/POSIX key normalization check. The original pinned 39-archive audit was rerun after the new stage and reproduced identical report bytes. The new native script has not been executed by this child; retry and acceptance remain root-owned.

Use the new module path and SHA from [the repair receipt](../../../../../re/CadCampaign20261204/FusionActTail/WindowsRepair/Receipt.json) with a new approved dispatch/output. See [the source-key gotcha](../../../../Gotchas/Research/Workers/Verification/FusionPinKeysUsePortableSeparators.md). No production decoder, strict Move guard or qualification flag changes.
