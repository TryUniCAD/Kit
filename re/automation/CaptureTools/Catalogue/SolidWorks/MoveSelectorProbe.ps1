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
using System.Reflection;

public static class MoveSelectorBoundary
{
    public static string Run(Type Capture)
    {
        var Select=Capture.GetMethod("MoveBodyIndex",BindingFlags.NonPublic|BindingFlags.Static);
        if(Select==null) throw new Exception("Missing compiled native body selector");
        if((int)Select.Invoke(null,new object[]{new[]{"SeedBody"}})!=0) throw new Exception("Selector changed the authored body owner");
        Refuse(Select,null);
        Refuse(Select,new string[0]);
        Refuse(Select,new[]{"SeedBody","SeedBody"});
        Refuse(Select,new[]{"OtherBody"});
        Refuse(Select,new[]{"OtherBody","SeedBody"});
        return "unique-seed,missing-refusal,duplicate-refusal,other-body-refusal";
    }

    static void Refuse(MethodInfo Select,string[] Names)
    {
        try { Select.Invoke(null,new object[]{Names}); }
        catch(TargetInvocationException Failure) {
            if(Failure.InnerException!=null && Failure.InnerException.Message.Contains("exactly the unique named seed body")) return;
            throw;
        }
        throw new Exception("Nonunique body selector was accepted");
    }
}
"@
[MoveSelectorBoundary]::Run([SolidWorksCapture])
