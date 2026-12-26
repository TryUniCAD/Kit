// SPDX-License-Identifier: MIT
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    const string DirectionSchema = "kit-direction-pairs/1";

    sealed class DirectionPlan
    {
        public readonly string Name, Case, Plane;
        public readonly bool Reverse;
        public readonly double Depth;
        public readonly double[][] Profile;

        public DirectionPlan(Dictionary<string,object> entry)
        {
            Name = TextValue(entry, "save");
            Case = TextValue(entry, "case_id");
            Check(Regex.IsMatch(Case, @"\A[0-9a-f]{16}\z") &&
                (Name == "D" + Case.Substring(0,10) + "Source" || Name == "D" + Case.Substring(0,10) + "EditedControl"),
                "Invalid direction save");
            Plane = TextValue(entry, "sketch_plane");
            Reverse = (bool)entry["reverse_direction"];
            Depth = NumberValue(entry, "depth_mm");
            Profile = Array(entry["profile_mm"]).Select(point =>
                Array(point).Select(v => Convert.ToDouble(v, System.Globalization.CultureInfo.InvariantCulture)).ToArray()).ToArray();
            Check(entry.Count == 6 && new[]{"Front Plane","Top Plane","Right Plane"}.Contains(Plane)
                && Depth >= 2 && Depth <= 60 && Profile.Length >= 5 && Profile.Length <= 8
                && Profile.All(p => p.Length == 2 && p.All(x => !Double.IsNaN(x) && !Double.IsInfinity(x))),
                "Invalid direction geometry");
        }
    }

    static DirectionPlan[] DirectionPlans(string request, string pin)
    {
        Check(Hash(request) == pin, "Direction input changed");
        var root = Json.Deserialize<Dictionary<string,object>>(File.ReadAllText(request));
        Check(TextValue(root,"schema") == DirectionSchema && root.Count == 3 && Hash(request) == pin,
            "Direction request changed");
        var plans = Array(root["saves"]).Select(row => new DirectionPlan(MapValue(row))).ToArray();
        Check(plans.Length == 12 && plans.Select(p => p.Name).Distinct().Count() == 12
            && plans.GroupBy(p => p.Case).Count() == 6 && plans.GroupBy(p => p.Case).All(group =>
                group.Count() == 2 && group.All(p => p.Plane == group.First().Plane && p.Reverse == group.First().Reverse)
                && Math.Abs(group.First().Depth - group.Last().Depth) >= 3)
            && plans.Select(p => p.Plane + p.Reverse).Distinct().Count() == 6, "Incomplete direction pairs");
        return plans;
    }

    public static void CheckDirectionRequest(string request)
    {
        DirectionPlans(request, Hash(request));
    }

    internal static void RunDirectionPhase(ISldWorks app, string repo, string output, string request,
        string pin, string authorPin, bool reopen)
    {
        var plans = DirectionPlans(request, pin);
        var parts = TangentPath(repo, output, "Parts");
        var author = TangentPath(repo, output, "DirectionAuthor.json");
        var destination = reopen ? TangentPath(repo, output, "DirectionReopen.json") : author;
        Check(!File.Exists(destination) && app.GetDocumentCount() == 0, "Direction phase requires a fresh process and output");
        var build = app.RevisionNumber();
        int pid = app.GetProcessID();
        var run = new SolidWorksCapture(app, repo, output);
        var before = run.Control("before principal direction");
        var rows = new List<object>();
        var report = Row("schema",DirectionSchema,"request_sha256",pin,"build",build,"healthy_control_before",before);
        if (!reopen) {
            Check(!Directory.Exists(parts), "Direction saves already exist");
            Directory.CreateDirectory(parts);
            report["authoring_pid"] = pid;
            foreach (var plan in plans) {
                Check(Hash(request) == pin && app.GetDocumentCount() == 0, "Direction author scope changed");
                var path = TangentPath(repo, parts, plan.Name + ".SLDPRT");
                var doc = CreateDirectionPart(app, plan.Plane, plan.Reverse, plan.Depth, plan.Profile);
                Dictionary<string,object> saved;
                try { saved = run.Save(doc, path, false); }
                finally { run.Close(doc); }
                Check(Hash(path) == TextValue(saved,"sha256"), "Direction bytes changed during close");
                rows.Add(saved);
            }
            report["saves"] = rows;
        } else {
            Check(Hash(author) == authorPin, "Direction author receipt changed");
            var first = Json.Deserialize<Dictionary<string,object>>(File.ReadAllText(author));
            var saves = Array(first["saves"]).Select(MapValue).ToArray();
            Check(TextValue(first,"schema") == DirectionSchema && TextValue(first,"build") == build
                && TextValue(first,"request_sha256") == pin && saves.Length == plans.Length
                && Convert.ToInt32(first["authoring_pid"]) != pid, "Expected independent same-build reopen");
            CheckTangentControls(MapValue(first["healthy_control_before"]), before);
            report["authoring_pid"] = first["authoring_pid"];
            report["reopen_pid"] = pid;
            report["author_sha256"] = authorPin;
            for (int i=0; i<plans.Length; i++) {
                var plan = plans[i];
                var file = plan.Name + ".SLDPRT";
                var path = TangentPath(repo, parts, file);
                var digest = TextValue(saves[i],"sha256");
                Check(Hash(request) == pin && TextValue(saves[i],"file") == file && Hash(path) == digest
                    && app.GetDocumentCount() == 0, "Direction input changed before reopen");
                object status;
                var doc = run.Open(path, out status, true);
                Dictionary<string,object> record;
                try {
                    Check(doc.IsOpenedReadOnly() && NumberValue(MapValue(status),"warnings") == 0, "Unhealthy direction reopen");
                    Rebuild(doc);
                    record = MeasureDirectionPart(app, doc, plan.Profile);
                } finally { run.Close(doc); }
                Check(Hash(path) == digest, "Direction archive changed during reopen");
                record["schema_version"] = 1;
                record["source_file"] = file;
                record["source_sha256"] = digest;
                record["case_id"] = plan.Case;
                record["save"] = plan.Name;
                record["synthetic"] = false;
                record["solidworks_revision"] = build;
                record["open_status"] = status;
                record["save_status"] = Row("saved",true,"errors",saves[i]["save_errors"],"warnings",saves[i]["save_warnings"]);
                var sidecar = TangentPath(repo, parts, plan.Name + ".json");
                TangentReceipt(sidecar, record);
                rows.Add(Row("file",file,"sha256",digest,"measurement_sha256",Hash(sidecar)));
            }
            Check(Hash(author) == authorPin, "Direction author changed during reopen");
            report["observations"] = rows;
        }
        var after = run.Control("after principal direction");
        CheckTangentControls(before, after);
        Check(app.GetDocumentCount() == 0 && Hash(request) == pin, "Direction phase scope changed");
        report["healthy_control_after"] = after;
        report["native_acceptance"] = "not_established";
        TangentReceipt(destination, report);
    }
}
