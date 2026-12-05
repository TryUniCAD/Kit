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
using System.Collections.Generic;
using System.Reflection;

public static class FilletSelectorBoundary
{
    public static string Run(Type Capture)
    {
        var Select=Capture.GetMethod("FilletMatchIndex",BindingFlags.NonPublic|BindingFlags.Static);
        if(Select==null) throw new Exception("Missing compiled native selector");
        var Seed=new Dictionary<string,object> {{"width_mm",40.0},{"depth_mm",20.0},{"height_mm",10.0}};
        var Target=new[]{new[]{.04,.02,0.0},new[]{.04,.02,.01}};
        var Reverse=new[]{Target[1],Target[0]};
        var Other=new[]{new[]{0.0,0.0,0.0},new[]{0.0,0.0,.01}};
        var Near=new[]{new[]{.04+5e-10,.02,0.0},new[]{.04+5e-10,.02,.01}};
        var Outside=new[]{new[]{.04+2e-9,.02,0.0},new[]{.04+2e-9,.02,.01}};
        Check(Select,Seed,new[]{Other,Target},1);
        Check(Select,Seed,new[]{Reverse,Other},0);
        Check(Select,Seed,new[]{Outside,Near},1);
        Refuse(Select,Seed,new double[0][][]);
        Refuse(Select,Seed,new[]{Other,Outside});
        Refuse(Select,Seed,new[]{Target,Near});
        Refuse(Select,Seed,new[]{Target,Target});
        return "unique-ordering,reversed-endpoints,unit-derived-tolerance,missing-refusal,near-ambiguity-refusal,duplicate-refusal";
    }

    static void Check(MethodInfo Select,Dictionary<string,object> Seed,double[][][] Edges,int Expected)
    {
        if((int)Select.Invoke(null,new object[]{Edges,Seed})!=Expected) throw new Exception("Selector changed its topology owner");
    }

    static void Refuse(MethodInfo Select,Dictionary<string,object> Seed,double[][][] Edges)
    {
        try { Select.Invoke(null,new object[]{Edges,Seed}); }
        catch(TargetInvocationException Failure) {
            if(Failure.InnerException!=null && Failure.InnerException.Message.Contains("exactly one topology match")) return;
            throw;
        }
        throw new Exception("Nonunique selector was accepted");
    }
}
"@
[FilletSelectorBoundary]::Run([SolidWorksCapture])
