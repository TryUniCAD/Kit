# Run SOLIDWORKS desktop trials with a saved checkout

The public `kit run solidworks` shortcut can select a desktop reader/writer
batch while using the trusted checkout in the saved SOLIDWORKS preset.
Pass the pinned source, local part template, a new output directory and one
or more depths.

```powershell
kit run solidworks --source $source --template $template --output $output --depth-mm 2.37
```

For a selective retry, pass the same original source and template and choose
a new output directory. Set `--retry-from` to the closed original campaign
and supply its terminal `BatchResult.json` hash with `--retry-sha256`.

Desktop routing forwards the explicit options and the saved checkout.
Catalogue options and the preset's generated catalogue directory apply only
to catalogue runs. The desktop programme supplies the desktop batch defaults.
Explicit `--root` continues to use the chosen checkout directly.

The shortcut requires a trusted checkout exposing the continuous SOLIDWORKS
programme. Existing catalogue invocation, programme controls and the legacy
catalogue path retain their argument rules. See the [programme command](ContinuousSolidworksProgramme.md).
