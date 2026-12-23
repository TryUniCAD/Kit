param([Parameter(Mandatory)][string]$OwnerSource,[Parameter(Mandatory)][string]$LauncherSource,[Parameter(Mandatory)][string]$ParentSource,[Parameter(Mandatory)][string]$InteropAssembly,[Parameter(Mandatory)][string]$Output,[switch]$SkipChildren)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $Output) { throw 'Use an unused audit output.' }
[IO.Directory]::CreateDirectory($Output) | Out-Null
$Tokens = $null
$Errors = $null
$Ast = [Management.Automation.Language.Parser]::ParseFile($LauncherSource, [ref]$Tokens, [ref]$Errors)
if ($Errors.Count -ne 0) { throw 'Candidate PowerShell syntax failed.' }
$ParamNames = @($Ast.ParamBlock.Parameters | ForEach-Object { $_.Name.VariablePath.UserPath })
if ('ObserveLifetime' -cnotin $ParamNames -or 'CompileOnly' -cnotin $ParamNames) { throw 'Required switch absent.' }
$WaitBranches = @($Ast.FindAll({ param($Node) $Node -is [Management.Automation.Language.IfStatementAst] -and $Node.Clauses[0].Item1.Extent.Text -eq '$ObserveLifetime' -and $Node.ElseClause -and $Node.ElseClause.Extent.Text.Contains('$Native.WaitForExit(30000)') }, $true))
if ($WaitBranches.Count -ne 1) { throw 'Exact default/diagnostic wait branch unavailable.' }
$FailureFunctions = @($Ast.FindAll({ param($Node) $Node -is [Management.Automation.Language.FunctionDefinitionAst] -and $Node.Name -eq 'Get-LifetimeError' }, $true))
if ($FailureFunctions.Count -ne 1) { throw 'Exact observation error recorder unavailable.' }
. ([scriptblock]::Create($FailureFunctions[0].Extent.Text))
$WaitCode = [scriptblock]::Create($WaitBranches[0].Extent.Text)
$Catalogue = Join-Path $ParentSource 're/automation/CaptureTools/Catalogue/SolidWorks'
$Sources = @((Join-Path $ParentSource 're/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs'), (Join-Path $Catalogue 'ConfiguredCapture.cs'), (Join-Path $Catalogue 'SolidOwner.cs'))
$Sources += @(Get-ChildItem -LiteralPath (Join-Path $Catalogue 'Programs') -Filter '*.cs' -File -Recurse | Sort-Object FullName | ForEach-Object FullName)
$Sources += @(Get-ChildItem -LiteralPath (Join-Path $Catalogue 'Reference') -Filter '*.cs' -File | Where-Object { $_.Name -cne 'ReferenceOwner.cs' } | Sort-Object FullName | ForEach-Object FullName)
$Sources += $OwnerSource
$SourceHashes = [ordered]@{}
foreach ($File in $Sources) { $SourceHashes[$File] = (Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant() }
Add-Type -Path $InteropAssembly
$Web = Join-Path ([Runtime.InteropServices.RuntimeEnvironment]::GetRuntimeDirectory()) 'System.Web.Extensions.dll'
Add-Type -Path $Sources -ReferencedAssemblies @($InteropAssembly, 'System.Core.dll', $Web)
$Parameters = [ReferenceOwner].GetMethod('Run').GetParameters()
if ($Parameters.Count -ne 8 -or -not $Parameters[6].IsOptional -or $Parameters[6].DefaultValue -ne $false -or -not $Parameters[7].IsOptional -or $null -ne $Parameters[7].DefaultValue) { throw 'Optional public entry contract changed.' }
$OwnerHash = (Get-FileHash -LiteralPath $OwnerSource -Algorithm SHA256).Hash.ToLowerInvariant()
$LauncherHash = (Get-FileHash -LiteralPath $LauncherSource -Algorithm SHA256).Hash.ToLowerInvariant()
$SettingsRefused = $false
try { [ReferenceOwner]::Run($null, '', '', $Output, '', 'first', $true, ('0' * 64)) }
catch { $SettingsRefused = $_.Exception.GetBaseException().GetType().Name -eq 'InvalidOperationException' }
if (-not $SettingsRefused) { throw 'Diagnostic settings were not refused before process attachment.' }
$UnexpectedHashRefused = $false
try { [ReferenceOwner]::Run($null, '', '', $Output, '', 'first', $false, ('0' * 64)) }
catch { $UnexpectedHashRefused = $_.Exception.GetBaseException().GetType().Name -eq 'InvalidOperationException' }
if (-not $UnexpectedHashRefused) { throw 'Settings without diagnostic mode were not refused.' }
$SixArgumentBound = $false
try { [ReferenceOwner]::Run($null, '', '', $Output, '', 'first') }
catch { $SixArgumentBound = $_.Exception.GetBaseException().GetType().Name -eq 'NullReferenceException' }
if (-not $SixArgumentBound) { throw 'Existing six-argument public call no longer binds.' }
$EightArgumentBound = $false
try { [ReferenceOwner]::Run($null, '', '', $Output, '', 'first', $false, $null) }
catch {
    $DefaultCallError = $_.Exception.GetBaseException()
    $EightArgumentBound = $DefaultCallError.GetType().Name -eq 'NullReferenceException'
}
if (-not $EightArgumentBound) {
    $DefaultErrorRecord = Get-LifetimeError $DefaultCallError
    throw ('DefaultBindingFailure type=' + $DefaultErrorRecord.error_type + ' message_sha256=' + $DefaultErrorRecord.message_sha256)
}
$ManifestProbe = Join-Path $Output 'ManifestProbe.json'
[IO.File]::WriteAllText($ManifestProbe, '{}', [Text.UTF8Encoding]::new($false))
$ManifestHash = (Get-FileHash -LiteralPath $ManifestProbe -Algorithm SHA256).Hash.ToLowerInvariant()
$ReceiptProbe = [ordered]@{ schema_version = 1; source_revision = ('a' * 40); manifest_sha256 = $ManifestHash }
$ReceiptProbePath = Join-Path $Output 'SourceReceipt.json'
[IO.File]::WriteAllText($ReceiptProbePath, ($ReceiptProbe | ConvertTo-Json -Compress), [Text.UTF8Encoding]::new($false))
$SettingsProbe = [ordered]@{ schema_version = 1; phase = 'first'; observe_lifetime = $true; exit_wait_seconds = 180; nominal_sample_seconds = @(0,5,10,20,30,45,60,90,120,150,180); maximum_windows = 256; maximum_depth = 8; maximum_enumeration_visits = 8192; maximum_caption_utf16 = 4096; source_revision = ('a' * 40); source_receipt_sha256 = (Get-FileHash -LiteralPath $ReceiptProbePath -Algorithm SHA256).Hash.ToLowerInvariant(); manifest_sha256 = $ManifestHash }
$SettingsProbePath = Join-Path $Output 'first-lifetime-settings.json'
$SettingsEntryChecks = [Collections.Generic.List[object]]::new()
foreach ($Case in @('valid', 'wait_contradiction', 'source_contradiction')) {
    $SettingsProbe.exit_wait_seconds = 180
    $SettingsProbe.source_revision = ('a' * 40)
    if ($Case -eq 'wait_contradiction') { $SettingsProbe.exit_wait_seconds = 179 }
    if ($Case -eq 'source_contradiction') { $SettingsProbe.source_revision = ('b' * 40) }
    [IO.File]::WriteAllText($SettingsProbePath, ($SettingsProbe | ConvertTo-Json -Depth 8 -Compress), [Text.UTF8Encoding]::new($false))
    $ProbeHash = (Get-FileHash -LiteralPath $SettingsProbePath -Algorithm SHA256).Hash.ToLowerInvariant()
    $EntryException = $null
    try { [ReferenceOwner]::Run($null, '', '', $Output, $ManifestProbe, 'first', $true, $ProbeHash) }
    catch { $EntryException = $_.Exception.GetBaseException() }
    $ExpectedType = if ($Case -eq 'valid') { 'NullReferenceException' } else { 'InvalidOperationException' }
    if ($null -eq $EntryException -or $EntryException.GetType().Name -cne $ExpectedType) { throw 'Public entry settings validation boundary differs.' }
    $SettingsEntryChecks.Add([ordered]@{ case = $Case; expected_exception_type = $ExpectedType; actual_exception_type = $EntryException.GetType().Name; before_any_rot_or_vendor_getter = $true })
}
$Runs = [Collections.Generic.List[object]]::new()
$Modes = @($false, $true)
if ($SkipChildren) { $Modes = @() }
foreach ($Enabled in $Modes) {
    $Start = [Diagnostics.ProcessStartInfo]::new((Join-Path $PSHOME 'powershell.exe'), '-NoProfile -NonInteractive -Command [Threading.Thread]::Sleep(4000)')
    $Start.UseShellExecute = $false
    $Start.CreateNoWindow = $true
    $Native = [Diagnostics.Process]::Start($Start)
    $Created = $Native.StartTime.ToUniversalTime().ToFileTimeUtc()
    $Executable = Get-Item -LiteralPath $Start.FileName
    $Session = [Diagnostics.Process]::GetCurrentProcess().SessionId
    try {
        $WrongCreation = [ReferenceOwner]::ObserveWindows($Native, $Executable.FullName, ($Created + 1), $Session)
        $WrongSession = [ReferenceOwner]::ObserveWindows($Native, $Executable.FullName, $Created, ($Session + 1))
        $WrongExecutable = [ReferenceOwner]::ObserveWindows($Native, (Join-Path $PSHOME 'not-owned.exe'), $Created, $Session)
        if (@($WrongCreation['status'], $WrongSession['status'], $WrongExecutable['status'] | Where-Object { $_ -cne 'identity_failed' }).Count -ne 0) { throw 'Process identity contradiction admitted.' }
        if (@($WrongCreation['windows']).Count -ne 0 -or @($WrongSession['windows']).Count -ne 0 -or @($WrongExecutable['windows']).Count -ne 0) { throw 'Rejected identities returned windows.' }
        $ObserveLifetime = $Enabled
        $ExitObserved = $false
        $LifetimeOriginTimestamp = 0L
        $LifetimeOrigin = $null
        $LifetimeFailure = $null
        $Failure = $null
        $LifetimeIdentityFailed = $false
        $LifetimeSchedule = @(0, 5, 10, 20, 30, 45, 60, 90, 120, 150, 180)
        $LifetimeSamples = [Collections.Generic.List[object]]::new()
        $Clock = [Diagnostics.Stopwatch]::StartNew()
        . $WaitCode
        $Clock.Stop()
        if (-not $ExitObserved -or $Failure -or $LifetimeFailure -or $LifetimeIdentityFailed) { throw 'Actual harmless process exit observation failed.' }
        if ($Enabled -and ($LifetimeSamples.Count -lt 1 -or $LifetimeSamples.Count -gt 11 -or $LifetimeOrigin -cne 'phase_return_without_exit_request')) { throw 'Diagnostic wait sample contract changed.' }
        if (-not $Enabled -and $LifetimeSamples.Count -ne 0) { throw 'Ordinary wait collected diagnostic samples.' }
        $After = [ReferenceOwner]::ObserveWindows($Native, $Executable.FullName, $Created, $Session)
        if ($After['status'] -cne 'process_exited') { throw 'Exited original process was not recognized.' }
        $Runs.Add([ordered]@{ pid = $Native.Id; created = $Created; session = $Session; executable_name = $Executable.Name; executable_sha256 = (Get-FileHash -LiteralPath $Executable.FullName -Algorithm SHA256).Hash.ToLowerInvariant(); diagnostic_enabled = $Enabled; actual_owned_exit = $ExitObserved; elapsed_seconds = $Clock.Elapsed.TotalSeconds; sample_count = $LifetimeSamples.Count; creation_session_executable_contradictions_refused = $true; wrong_identity_window_count = 0; exited_identity_observed = $true })
    } finally { if (-not $Native.WaitForExit(10000)) { throw 'The harmless owned process did not self-exit; no kill authorized.' }; $Native.Dispose() }
}
foreach ($File in $Sources) { if ((Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant() -cne $SourceHashes[$File]) { throw 'Compile source changed.' } }
$Report = [ordered]@{ schema_version = 1; status = 'passed'; owner_sha256 = $OwnerHash; launcher_sha256 = $LauncherHash; powershell_version = $PSVersionTable.PSVersion.ToString(); compile_source_count = $Sources.Count; compile_sources_unchanged = $true; parser_errors = 0; optional_parameters_verified = $true; six_argument_source_call_bound = $SixArgumentBound; explicit_eight_argument_default_bound = $EightArgumentBound; settings_entry_checks = @($SettingsEntryChecks.ToArray()); invalid_settings_refused_before_attachment = $SettingsRefused; unrequested_settings_refused = $UnexpectedHashRefused; real_process_runs = @($Runs.ToArray()); cad_processes_launched = 0; cad_api_calls = 0; gui_actions = 0; caption_content_returned = $false; window_caption_runtime_coverage = 'not exercised; no GUI windows created'; live_vendor_getter_runtime_coverage = 'unverified; native dispatch stopped' }
$Raw = [Text.UTF8Encoding]::new($false).GetBytes(($Report | ConvertTo-Json -Depth 12 -Compress) + [Environment]::NewLine)
[IO.File]::WriteAllBytes((Join-Path $Output 'Report.json'), $Raw)
Write-Output ($Report | ConvertTo-Json -Depth 12 -Compress)
