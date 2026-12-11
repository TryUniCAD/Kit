# SPDX-License-Identifier: MIT
[CmdletBinding()]
param(
    [string]$CasePath,
    [string]$OutputDirectory,
    [string]$SessionDirectory,
    [string]$InteropAssembly,
    [string]$ExecutablePath,
    [int]$OwnedPid,
    [long]$OwnedCreated,
    [string]$Campaign,
    [string]$Nonce,
    [string]$Phase
)
$ErrorActionPreference='Stop'
if (Test-Path -LiteralPath (Join-Path $OutputDirectory "Unregistered-$OwnedPid")) {
    Start-Sleep -Seconds 4
    throw "Owned SOLIDWORKS automation unavailable owned_rot=575 rejected_calls=0 process_exited=False"
}
$Attached=@{ pid=$OwnedPid; nonce=$Nonce; created=$OwnedCreated }
[IO.File]::WriteAllText((Join-Path $SessionDirectory 'Attached.json'),($Attached | ConvertTo-Json -Compress),[Text.UTF8Encoding]::new($false))
if (-not (Test-Path -LiteralPath (Join-Path $OutputDirectory "Healthy-$OwnedPid"))) {
    Start-Sleep -Seconds 300
    exit 3
}
$Native=@{ pid=$OwnedPid; nonce=$Nonce; documents_at_stop=0; retained_documents=@() }
[IO.File]::WriteAllText((Join-Path $SessionDirectory 'Native.json'),($Native | ConvertTo-Json -Compress),[Text.UTF8Encoding]::new($false))
