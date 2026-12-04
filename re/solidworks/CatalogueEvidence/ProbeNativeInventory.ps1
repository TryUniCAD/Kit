param(
    [Parameter(Mandatory)] [string]$ToolRoot,
    [Parameter(Mandatory)] [string]$BundlePath,
    [Parameter(Mandatory)] [string]$OutputDirectory,
    [Parameter(Mandatory)] [string]$InteropAssembly,
    [Parameter(Mandatory)] [string]$ExecutablePath,
    [switch]$CompileOnly
)

$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSEdition -ne 'Desktop' -or -not [Environment]::Is64BitProcess -or
    [Threading.Thread]::CurrentThread.GetApartmentState() -ne 'STA') {
    throw 'Use 64-bit Windows PowerShell 5.1 in STA mode.'
}
$Tools = (Resolve-Path -LiteralPath $ToolRoot).Path
$ToolRevision = (& git -C $Tools rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $ToolRevision -cne '0f151e86505684667b610f03a4f25ca50dbb7fd9') { throw 'Trusted runtime revision differs from the pinned native capture runtime.' }
$ToolChanges = @(& git -C $Tools status --porcelain --untracked-files=no)
if ($LASTEXITCODE -ne 0 -or $ToolChanges.Count -ne 0) { throw 'Trusted runtime has tracked source changes.' }
$Capture = Join-Path $Tools 're/automation/CaptureTools/Catalogue/SolidWorks'
$Executable = Get-Item -LiteralPath $ExecutablePath
$Interop = Get-Item -LiteralPath $InteropAssembly
$Registration = (Get-Item -LiteralPath 'Registry::HKEY_CLASSES_ROOT\SldWorks.Application\CLSID').GetValue('')
$Registered = (Get-Item -LiteralPath "Registry::HKEY_CLASSES_ROOT\CLSID\$Registration\LocalServer32").GetValue('')
if ($Executable.Name -ine 'SLDWORKS.exe' -or $Interop.Name -ine 'SolidWorks.Interop.sldworks.dll' -or
    $Executable.FullName -ine (Get-Item -LiteralPath $Registered).FullName -or
    $Executable.VersionInfo.FileVersion -cne $Interop.VersionInfo.FileVersion) {
    throw 'Use the exact registered executable and matching interop build.'
}
$Destination = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)
if ($Destination -ieq $Tools -or $Destination.StartsWith($Tools + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Select an unused output directory outside the trusted tooling checkout.'
}
$Web = Join-Path ([Runtime.InteropServices.RuntimeEnvironment]::GetRuntimeDirectory()) 'System.Web.Extensions.dll'
Add-Type -Path $Interop.FullName
$Programs = @(Get-ChildItem -LiteralPath (Join-Path $Capture 'Programs') -Filter '*.cs' -File -Recurse | Sort-Object FullName | ForEach-Object FullName)
Add-Type -Path (@((Join-Path $Capture '../../SolidWorksAuthoring/SolidWorksCapture.cs'),
    (Join-Path $Capture 'ConfiguredCapture.cs'), (Join-Path $Capture 'SolidOwner.cs')) + $Programs) -ReferencedAssemblies @($Interop.FullName, 'System.Core.dll', $Web)
. (Join-Path $Capture 'StartOwnedSolid.ps1')
if ($CompileOnly) { Write-Output 'Compiled owned-session dependencies without starting SOLIDWORKS'; return }
if (Test-Path -LiteralPath $Destination) { throw 'Output directory already exists.' }
if ((Get-FileHash -LiteralPath $BundlePath -Algorithm SHA256).Hash.ToLowerInvariant() -cne '4bed216542609130fd883c4fbf9ccc688abdf687d54f790afaf352f93367a430') {
    throw 'The bundle is not the bound accepted capture artifact.'
}
[IO.Directory]::CreateDirectory($Destination) | Out-Null
Add-Type -AssemblyName System.IO.Compression.FileSystem
$Archive = [IO.Compression.ZipFile]::OpenRead((Get-Item -LiteralPath $BundlePath).FullName)
$Source = Join-Path $Destination 'extrude-offset-start-solidworks-baseline-a.SLDPRT'
try {
    $Entries = @($Archive.Entries | Where-Object FullName -CEQ 'extrude-offset-start-solidworks-baseline-a.SLDPRT')
    if ($Entries.Count -ne 1 -or $Entries[0].Length -gt 67108864) { throw 'Expected one bounded source member.' }
    [IO.Compression.ZipFileExtensions]::ExtractToFile($Entries[0], $Source, $false)
} finally { $Archive.Dispose() }
$SourcePin = '46064cd7d7c5f66ae732df7e55512069fc504e9f9dc643dd044e06e26e32d0eb'
if ((Get-FileHash -LiteralPath $Source -Algorithm SHA256).Hash.ToLowerInvariant() -cne $SourcePin) { throw 'Source hash differs.' }

function Read-Features {
    param($Feature, [int]$ParentIndex, [int]$Depth, [bool]$Subfeature, $Rows)
    if ($Depth -gt 128) { throw 'Native feature traversal depth exceeded.' }
    while ($null -ne $Feature) {
        if ($Rows.Count -ge 4096) { throw 'Native feature traversal count exceeded.' }
        $Index = $Rows.Count
        $Rows.Add([ordered]@{ index=$Index; parent=$ParentIndex; depth=$Depth; name=$Feature.Name; type=$Feature.GetTypeName2() })
        Read-Features -Feature $Feature.GetFirstSubFeature() -ParentIndex $Index -Depth ($Depth + 1) -Subfeature $true -Rows $Rows
        if ($Subfeature) { $Feature = $Feature.GetNextSubFeature() }
        else { $Feature = $Feature.GetNextFeature() }
    }
}

function Read-Tree {
    param($Node, [int]$ParentIndex, [int]$Depth, $Rows)
    if ($Depth -gt 128) { throw 'Native UI traversal depth exceeded.' }
    while ($null -ne $Node) {
        if ($Rows.Count -ge 4096) { throw 'Native UI traversal count exceeded.' }
        $Index = $Rows.Count
        $Row = [ordered]@{ index=$Index; parent=$ParentIndex; depth=$Depth; text=$Node.Text; object_type=$Node.ObjectType }
        $Object = $Node.Object
        if ($Object -is [SolidWorks.Interop.sldworks.IFeature]) { $Row.feature_name=$Object.Name; $Row.feature_type=$Object.GetTypeName2() }
        $Rows.Add($Row)
        Read-Tree -Node $Node.GetFirstChild() -ParentIndex $Index -Depth ($Depth + 1) -Rows $Rows
        $Node = $Node.GetNext()
    }
}

$Record = [ordered]@{ source_sha256=$SourcePin; tool_revision=$ToolRevision; probe_sha256=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant(); portable_complete=$false; native_acceptance='not_established'; normal_exit_requested=$false; termination_policy='retain_open_document_then_force_stop_owned_instance' }
$Mutex = [Threading.Mutex]::new($false, 'Local\KitResearchControllerOracle')
$Acquired = $false
$Native = $null
$Application = $null
$Document = $null
$Failure = $null
try {
    try { $Acquired = $Mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $Acquired=$true }
    if (-not $Acquired) { throw 'Another operation owns the SOLIDWORKS oracle.' }
    if (Get-Process -Name SLDWORKS -ErrorAction SilentlyContinue) { throw 'Preserve the existing SOLIDWORKS session.' }
    $Native = Start-OwnedSolid -Executable $Executable -Destination $Destination -Phase 'inventory'
    $Created = $Native.StartTime.ToUniversalTime().ToFileTimeUtc()
    $Record.pid=$Native.Id
    $Record.created=$Created
    $Application = [SolidOwner]::AttachOwned($Native, $Executable.FullName, 120)
    if ($Application.GetDocumentCount() -ne 0) { throw 'The owned application is not empty.' }
    $Application.UserControlBackground=$true
    if (-not $Application.UserControlBackground) { throw 'Background lifetime control unavailable.' }
    $Application.Visible=$true
    $Errors=0
    $Warnings=0
    $Document=$Application.OpenDoc6($Source, 1, 3, '', [ref]$Errors, [ref]$Warnings)
    $Record.open_errors=$Errors
    $Record.open_warnings=$Warnings
    if ($null -eq $Document -or $Errors -ne 0 -or -not $Document.IsOpenedReadOnly() -or $Application.GetDocumentCount() -ne 1) { throw 'Read-only source open failed.' }
    $Rows=[Collections.Generic.List[object]]::new()
    Read-Features -Feature $Document.FirstFeature() -ParentIndex -1 -Depth 0 -Subfeature $false -Rows $Rows
    $Record.features=@($Rows.ToArray())
    $Panes=[ordered]@{}
    foreach ($Pane in @(0,1)) {
        $Rows=[Collections.Generic.List[object]]::new()
        $Root=$Document.FeatureManager.GetFeatureTreeRootItem2($Pane)
        $Available=$null -ne $Root
        Read-Tree -Node $Root -ParentIndex -1 -Depth 0 -Rows $Rows
        $Panes[[string]$Pane]=[ordered]@{ root_available=$Available; nodes=@($Rows.ToArray()) }
    }
    $Record.feature_manager_panes=$Panes
    $Configurations=[Collections.Generic.List[object]]::new()
    $Part=[SolidWorks.Interop.sldworks.IPartDoc]$Document
    foreach ($Name in @($Document.GetConfigurationNames())) {
        $Configurations.Add([ordered]@{ name=$Name; exploded_view_count=$Part.GetExplodedViewCount($Name); exploded_view_names=@($Part.GetExplodedViewNames($Name)) })
    }
    $Record.configurations=@($Configurations.ToArray())
    $Record.document_retained_open=$true
} catch { $Failure=$_; $Record.failure=$_.Exception.ToString() }
finally {
    if ($null -ne $Native) {
        $Native.Refresh()
        $Record.forced_owned_cleanup=$false
        if (-not $Native.HasExited) {
            if ($Native.Id -ne $Record.pid -or $Native.StartTime.ToUniversalTime().ToFileTimeUtc() -ne $Created -or
                $Native.MainModule.FileName -ine $Executable.FullName) { throw 'Refusing to terminate an instance whose ownership changed.' }
            $Record.forced_termination_requested=$true
            $Native.Kill()
            $Record.forced_owned_cleanup=$Native.WaitForExit(10000)
        }
        $Record.owned_process_exit_observed=$Native.WaitForExit(0)
        $Native.Dispose()
    }
    $Document=$null
    $Part=$null
    $Root=$null
    if ($null -ne $Application) {
        try { [Runtime.InteropServices.Marshal]::FinalReleaseComObject($Application) | Out-Null }
        catch { $Record.reference_release_error=$_.Exception.Message }
    }
    [GC]::Collect()
    [Runtime.InteropServices.Marshal]::CleanupUnusedObjectsInCurrentContext()
    $Record.source_unchanged=((Get-FileHash -LiteralPath $Source -Algorithm SHA256).Hash.ToLowerInvariant() -ceq $SourcePin)
    $Record | ConvertTo-Json -Depth 32 | Set-Content -LiteralPath (Join-Path $Destination 'Inventory.json') -Encoding UTF8
    if ($Acquired) { $Mutex.ReleaseMutex() }
    $Mutex.Dispose()
}
if ($null -ne $Failure) { throw $Failure }
if (-not $Record.source_unchanged -or -not $Record.owned_process_exit_observed -or -not $Record.forced_owned_cleanup) { throw 'Native inventory receipt failed source or owned force-stop verification.' }
Write-Output (Join-Path $Destination 'Inventory.json')
