# SPDX-License-Identifier: MIT
[CmdletBinding()]
param([Parameter(Mandatory)][string]$PrimaryInterop, [Parameter(Mandatory)][string]$OutputFile)
$ErrorActionPreference = 'Stop'
$Constants = Get-Item -LiteralPath (Join-Path (Split-Path $PrimaryInterop) 'SolidWorks.Interop.swconst.dll')
$Metadata = [Reflection.Assembly]::ReflectionOnlyLoadFrom($Constants.FullName)
$Expected = @(
    @('swFeatureNameID_e', 'swFmFillet', 1),
    @('swSimpleFilletType_e', 'swConstRadiusFillet', 0),
    @('swFeatureFilletProfileType_e', 'swFeatureFilletCircular', 0),
    @('swFilletOverFlowType_e', 'swFilletOverFlowType_Default', 0)
)
$Values = @()
foreach ($Entry in $Expected) {
    $Type = $Metadata.GetType('SolidWorks.Interop.swconst.' + $Entry[0], $true)
    $Field = $Type.GetField($Entry[1])
    if ($null -eq $Field -or $Field.GetRawConstantValue() -ne $Entry[2]) { throw 'Installed enum metadata differs from the authored API contract.' }
    $Values += [ordered]@{ type = $Entry[0]; member = $Entry[1]; value = $Field.GetRawConstantValue() }
}
$References = @([SolidWorksCapture].Assembly.GetReferencedAssemblies() | ForEach-Object Name)
if ($References -contains 'SolidWorks.Interop.swconst') { throw 'Native compiler retained an unpinned constants dependency.' }
function GetPinnedHash([string]$Path) {
    $Hasher = [Security.Cryptography.SHA256]::Create()
    $Stream = [IO.File]::OpenRead($Path)
    try { return [BitConverter]::ToString($Hasher.ComputeHash($Stream)).Replace('-', '').ToLowerInvariant() }
    finally { $Stream.Dispose(); $Hasher.Dispose() }
}
$Record = [ordered]@{
    schema = 1
    inspection = 'reflection-only public enum metadata; no native application'
    constants_path = $Constants.FullName
    constants_sha256 = (GetPinnedHash $Constants.FullName)
    constants_assembly_identity = $Metadata.FullName
    constants_file_version = $Constants.VersionInfo.FileVersion
    primary_interop_sha256 = (GetPinnedHash $PrimaryInterop)
    native_compiler_references = $References
    constants_runtime_reference = $false
    enums = $Values
}
[IO.File]::WriteAllText($OutputFile, ($Record | ConvertTo-Json -Depth 8), (New-Object Text.UTF8Encoding($false)))
Write-Output 'installed enum metadata matched; native compiler has no swconst reference'
