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

public static class HoleSelectorBoundary
{
    public static string Run(Type Capture)
    {
        var Select=Capture.GetMethod("HoleFaceIndex",BindingFlags.NonPublic|BindingFlags.Static);
        if(Select==null) throw new Exception("Missing compiled native hole face selector");
        var Seed=new Dictionary<string,object> {{"width_mm",40.0},{"depth_mm",20.0},{"height_mm",10.0}};
        var Target=new[]{new[]{0.0,0.0,.01},new[]{.04,0.0,.01},new[]{.04,.02,.01},new[]{0.0,.02,.01}};
        var Reverse=new[]{Target[3],Target[2],Target[1],Target[0]};
        var Bottom=new[]{new[]{0.0,0.0,0.0},new[]{.04,0.0,0.0},new[]{.04,.02,0.0},new[]{0.0,.02,0.0}};
        var Near=new[]{new[]{0.0,0.0,.01+5e-10},new[]{.04,0.0,.01+5e-10},new[]{.04,.02,.01+5e-10},new[]{0.0,.02,.01+5e-10}};
        var Outside=new[]{new[]{0.0,0.0,.01+2e-9},new[]{.04,0.0,.01+2e-9},new[]{.04,.02,.01+2e-9},new[]{0.0,.02,.01+2e-9}};
        double Width=(40/25.4)*.0254,Depth=(20/25.4)*.0254,Height=(10/25.4)*.0254;
        var InchEquivalent=new[]{new[]{0.0,0.0,Height},new[]{Width,0.0,Height},new[]{Width,Depth,Height},new[]{0.0,Depth,Height}};
        Check(Select,Seed,new[]{Bottom,Target},1);
        Check(Select,Seed,new[]{Reverse,Bottom},0);
        Check(Select,Seed,new[]{Bottom,InchEquivalent},1);
        Check(Select,Seed,new[]{Outside,Near},1);
        Refuse(Select,Seed,new double[0][][]);
        Refuse(Select,Seed,new[]{Bottom,Outside});
        Refuse(Select,Seed,new[]{Target,Near});
        Refuse(Select,Seed,new[]{Target,Target});
        return "unique-face,vertex-order,inch-equivalence,tolerance-edge,missing-refusal,near-ambiguity-refusal,duplicate-refusal";
    }

    static void Check(MethodInfo Select,Dictionary<string,object> Seed,double[][][] Faces,int Expected)
    {
        if((int)Select.Invoke(null,new object[]{Faces,Seed})!=Expected) throw new Exception("Selector changed its topology owner");
    }

    static void Refuse(MethodInfo Select,Dictionary<string,object> Seed,double[][][] Faces)
    {
        try { Select.Invoke(null,new object[]{Faces,Seed}); }
        catch(TargetInvocationException Failure) {
            if(Failure.InnerException!=null && Failure.InnerException.Message.Contains("exactly one topology match")) return;
            throw;
        }
        throw new Exception("Nonunique face selector was accepted");
    }
}
"@
[HoleSelectorBoundary]::Run([SolidWorksCapture])
