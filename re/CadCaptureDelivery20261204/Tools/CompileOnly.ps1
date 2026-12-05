param([Parameter(Mandatory)][string]$Root,[Parameter(Mandatory)][string]$InteropAssembly,[Parameter(Mandatory)][string]$Output)
$ErrorActionPreference='Stop'
if(Test-Path -LiteralPath $Output){throw 'Use an unused audit output.'}
$PinsPath=Join-Path $Root 're/CadCaptureDelivery20261204/CompileSourcePins.json'
$Pins=Get-Content -LiteralPath $PinsPath -Raw | ConvertFrom-Json
$Sources=@()
foreach($Pin in $Pins.sources){
    if($Pin.path -notmatch '^re/automation/CaptureTools/[A-Za-z0-9/]+\.cs$'){throw 'Invalid source roster path.'}
    $File=Get-Item -LiteralPath (Join-Path $Root $Pin.path)
    if($File.Attributes -band [IO.FileAttributes]::ReparsePoint){throw 'Source links are forbidden.'}
    if($File.Length -ne $Pin.size_bytes -or (Get-FileHash -LiteralPath $File.FullName -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Pin.sha256){throw 'Compile source differs from sealed pins.'}
    $Sources+=$File.FullName
}
$Catalogue=Join-Path $Root 're/automation/CaptureTools/Catalogue/SolidWorks'
$Discovered=@((Join-Path $Root 're/automation/CaptureTools/SolidWorksAuthoring/SolidWorksCapture.cs'),(Join-Path $Catalogue 'ConfiguredCapture.cs'),(Join-Path $Catalogue 'SolidOwner.cs'))
$Discovered+=@(Get-ChildItem -LiteralPath (Join-Path $Catalogue 'Programs') -Filter '*.cs' -File -Recurse | ForEach-Object FullName)
$Discovered+=@(Get-ChildItem -LiteralPath (Join-Path $Catalogue 'Reference') -Filter '*.cs' -File | ForEach-Object FullName)
if(@(Compare-Object @($Sources | Sort-Object) @($Discovered | Sort-Object)).Count -ne 0){throw 'Discovered compile set differs from sealed roster.'}
$Parsers=@()
foreach($Name in @('RunSolidWorks.ps1','Reference/RunReference.ps1')){
    $Tokens=$null;$Errors=$null
    $File=Join-Path $Catalogue $Name
    $null=[Management.Automation.Language.Parser]::ParseFile($File,[ref]$Tokens,[ref]$Errors)
    if($Errors.Count -ne 0){throw 'PowerShell parse refusal.'}
    $Parsers+=@{path=$Name;errors=0;sha256=(Get-FileHash -LiteralPath $File -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$Web=Join-Path ([Runtime.InteropServices.RuntimeEnvironment]::GetRuntimeDirectory()) 'System.Web.Extensions.dll'
Add-Type -Path $InteropAssembly
Add-Type -Path $Sources -ReferencedAssemblies @($InteropAssembly,'System.Core.dll',$Web)
foreach($Pin in $Pins.sources){if((Get-FileHash -LiteralPath (Join-Path $Root $Pin.path) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $Pin.sha256){throw 'Compile source changed during audit.'}}
$Result=@{schema_version=1;native_calls=0;compiled=$true;source_count=$Sources.Count;sources=$Pins.sources;parsers=$Parsers;cad_activation=$false;process_inventory_actions=0;mutex_actions=0;interop_sha256=(Get-FileHash -LiteralPath $InteropAssembly -Algorithm SHA256).Hash.ToLowerInvariant();powershell_version=$PSVersionTable.PSVersion.ToString();pins_sha256=(Get-FileHash -LiteralPath $PinsPath -Algorithm SHA256).Hash.ToLowerInvariant()}
$Json=$Result | ConvertTo-Json -Depth 8 -Compress
$Stream=[IO.File]::Open($Output,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try{$Bytes=[Text.UTF8Encoding]::new($false).GetBytes($Json);$Stream.Write($Bytes,0,$Bytes.Length)}finally{$Stream.Dispose()}
$Json
