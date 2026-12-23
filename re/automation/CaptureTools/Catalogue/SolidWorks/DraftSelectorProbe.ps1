# SPDX-License-Identifier: LicenseRef-PolyForm-Strict-1.0.0
# SPDX-FileCopyrightText: Copyright (c) 2026 Odin Glynn-Martin, Stephen Harcourt, James Harcourt
#
# This SPDX license identifier and copyright notice must not be
# removed, altered, or obscured. Doing so is a material breach of
# the PolyForm Strict License 1.0.0 and voids all licenses granted
# to you under it immediately and permanently.


$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @"
using System;
using System.Linq;
using System.Reflection;

public static class DraftSelectorBoundary
{
    static double[][][] Faces()
    {
        var Axes=new[]{2,0,0,1,1,2};var Locations=new[]{0.0,0.0,.04,0.0,.02,.01};
        var Result=new double[6][][];
        for(int Index=0;Index<6;Index++) {
            var Points=new System.Collections.Generic.List<double[]>();
            foreach(double X in new[]{0.0,.04}) foreach(double Y in new[]{0.0,.02}) foreach(double Z in new[]{0.0,.01}) {
                var Point=new[]{X,Y,Z};if(Point[Axes[Index]]==Locations[Index]) Points.Add(Point);
            }
            Result[Index]=Points.ToArray();
        }
        return Result;
    }
    public static string Run(Type Capture)
    {
        var Select=Capture.GetMethod("DraftFaceIndices",BindingFlags.NonPublic|BindingFlags.Static);
        if(Select==null) throw new Exception("Missing compiled native draft selector");
        var Result=(int[])Select.Invoke(null,new object[]{Faces()});
        if(!Result.SequenceEqual(new[]{0,1,2,3,4})) throw new Exception("Draft source face roles changed");
        Refuse(Select,null);Refuse(Select,new double[0][][]);
        var Duplicate=Faces();Duplicate[5]=Duplicate[0];Refuse(Select,Duplicate);
        var Shifted=Faces();Shifted[1][0][0]=.0001;Refuse(Select,Shifted);
        var Nonfinite=Faces();Nonfinite[0][0][0]=double.NaN;Refuse(Select,Nonfinite);
        return "unique-seed,missing-refusal,duplicate-refusal,shifted-refusal,nonfinite-refusal";
    }
    static void Refuse(MethodInfo Select,double[][][] Values)
    {
        try { Select.Invoke(null,new object[]{Values}); }
        catch(TargetInvocationException Failure) {
            if(Failure.InnerException!=null && Failure.InnerException.Message.Contains("Draft selector requires")) return;
            throw;
        }
        throw new Exception("Malformed draft selector was accepted");
    }
}
"@
[DraftSelectorBoundary]::Run([SolidWorksCapture])
$Original = [IO.File]::ReadAllText($env:KIT_COMPILE_CASE)
$Faults = @(
    { param($Case) $Case.parameters.angle_deg = $true; $Case.options.program.operation.angle_deg = $true },
    { param($Case) $Case.options.program.operation.inward = $false },
    { param($Case) $Case.options.program.operation.tangent_propagation = $true },
    { param($Case) $Case.options.program.operation.flip_direction = $false },
    { param($Case) $Case.options.program.operation.allow_reduced_angle = $true },
    { param($Case) $Case.options.program.operation.selector.seed_owner = 'OtherFeature' },
    { param($Case) $Case.options.program.profile.width_mm = 39 },
    { param($Case) $Case.options.program.operation.angle_deg = 10.00001 },
    { param($Case) $Case.options.program.operation.effect = 'keeps' },
    { param($Case) $Case.parameters.angle_deg = 3 },
    { param($Case) $Case.options.basis = 'YZ' },
    { param($Case) $Case.options.variant = 'outward' }
)
try {
    foreach ($Fault in $Faults) {
        $Case = ConvertFrom-Json -InputObject $Original
        & $Fault $Case
        [IO.File]::WriteAllText($env:KIT_COMPILE_CASE, (ConvertTo-Json -InputObject $Case -Depth 100), [Text.UTF8Encoding]::new($false))
        $Refused = $false
        try { [SolidWorksCapture]::CheckConfigured($env:KIT_COMPILE_CASE) }
        catch { $Refused = $true }
        if (-not $Refused) { throw 'Malformed native draft configuration was accepted' }
    }
    Write-Output 'native-entrypoint-refusals:12'
} finally {
    [IO.File]::WriteAllText($env:KIT_COMPILE_CASE, $Original, [Text.UTF8Encoding]::new($false))
}
