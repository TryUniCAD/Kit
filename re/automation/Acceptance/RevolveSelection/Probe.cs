using System;
using System.Linq;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;

namespace SolidWorks.Interop.sldworks {
    public class Feature { public string Name { get; set; } }
    public class SelectionData { public int Mark; }
    public class ISelectionMgr {
        public readonly List<int> Marks = new List<int>();
        public SelectionData CreateSelectData() { return new SelectionData(); }
        public int GetSelectedObjectCount2(int mark) {
            return mark == -1 ? Marks.Count : Marks.FindAll(x => x == mark).Count;
        }
    }
    public class ISketchSegment {
        public bool ConstructionGeometry;
        public ISelectionMgr Manager;
        public bool Select4(bool append, SelectionData data) {
            if (!append || data == null || data.Mark != 4) throw new InvalidOperationException("axis selection");
            Manager.Marks.Add(data.Mark);
            return true;
        }
    }
    public class ISketchLine : ISketchSegment {}
    public class ISketch {
        public ISelectionMgr Manager;
        public object[] GetSketchSegments() {
            return new object[]{new ISketchLine(), new ISketchLine{Manager=Manager, ConstructionGeometry=true}};
        }
    }
    public class IFeature {
        public ISelectionMgr Manager;
        public object GetSpecificFeature2() { return new ISketch{Manager=Manager}; }
        public bool Select2(bool append, int mark) {
            if (append || mark != 0) throw new InvalidOperationException("profile selection");
            Manager.Marks.Add(mark);
            return true;
        }
    }
    public class IBody2 {
        public ISelectionMgr Manager;
        public bool Select2(bool append, SelectionData data) {
            if (!append || data == null || data.Mark != 1) throw new InvalidOperationException("stock selection");
            Manager.Marks.Add(data.Mark);
            return true;
        }
    }
    public interface IPartDoc {
        object[] GetBodies2(int kind, bool visible);
    }
    public sealed class ProbePart : IModelDoc2, IPartDoc {
        public object[] GetBodies2(int kind, bool visible) {
            if (kind != 0 || visible) throw new InvalidOperationException("solid body scope");
            return new object[]{new IBody2{Manager=SelectionManager}};
        }
    }
    public class Manager {
        public IFeature Profile;
        public bool ReturnNull;
        public bool Called;
        public bool ExpectCut;
        public Feature FeatureRevolve2(params object[] args) {
            if (ExpectCut || (bool)args[3] || !Profile.Manager.Marks.SequenceEqual(new[]{0}))
                throw new InvalidOperationException("boss requires only the profile");
            Called = true;
            return ReturnNull ? null : new Feature();
        }
        public Feature FeatureRevolveCut2(params object[] args) {
            if (!ExpectCut || !Profile.Manager.Marks.SequenceEqual(new[]{0,4,1}))
                throw new InvalidOperationException("cut requires profile, axis and stock");
            Called = true;
            return ReturnNull ? null : new Feature();
        }
    }
    public class IModelDoc2 {
        public ISelectionMgr SelectionManager = new ISelectionMgr();
        public Manager FeatureManager = new Manager();
        public void ClearSelection2(bool all) { SelectionManager.Marks.Clear(); }
    }
}

public sealed partial class SolidWorksCapture {
    sealed class Serializer { public string Serialize(object value) { return "probe"; } }
    static readonly Serializer Json = new Serializer();
    static Dictionary<string,object> MapValue(object value) { return (Dictionary<string,object>)value; }
    static string TextValue(Dictionary<string,object> value, string key) { return (string)value[key]; }
    static T NativeCast<T>(object value) { return (T)value; }
    static object[] Array(object value) { return (object[])value; }
    static double NumberValue(Dictionary<string,object> value, string key) { return (double)value[key]; }
    static double Radians(Dictionary<string,object> value, string key) { return 1; }
    static double Millimetres(Dictionary<string,object> value, string key) { return 1; }
    static void Check(bool value, string message) { if (!value) throw new InvalidOperationException(message); }
    static object[] RevolutionSelection(IModelDoc2 document) { return new object[]{document.SelectionManager.Marks.Single()}; }
    object RevolutionProbe(IModelDoc2 document, IFeature profile, object[] selection, Func<bool,Feature> revolve) {
        if (selection.Length != 1 || (int)selection[0] != 0) throw new InvalidOperationException("selection receipt changed");
        if ((revolve != null) != document.FeatureManager.ExpectCut)
            throw new InvalidOperationException("unexpected failure diagnostic");
        return selection;
    }
    static Dictionary<string,object> Operation(string effect, bool thin) {
        return new Dictionary<string,object> {
            {"end",new Dictionary<string,object>{{"kind","blind"}}}, {"thin",thin ? new Dictionary<string,object>{{"side","one"}} : null},
            {"angle2_deg",0.0}, {"effect",effect}, {"feature_name","Revolution"}
        };
    }
    public static void Main() {
        foreach (string effect in new[]{"join","cut"}) foreach (bool thin in new[]{false,true}) foreach (bool fail in new[]{false,true}) {
            var doc = new ProbePart();
            var profile = new IFeature{Manager=doc.SelectionManager};
            var manager = doc.FeatureManager;
            manager.Profile = profile;
            manager.ReturnNull = fail;
            manager.ExpectCut = effect == "cut";
            bool unsupported = manager.ExpectCut && thin;
            try {
                new SolidWorksCapture().RevolveProgram(doc,profile,Operation(effect,thin),false);
                if (fail || unsupported) throw new InvalidOperationException("missing failure");
            } catch (InvalidOperationException error) {
                if (unsupported) {
                    if (manager.Called || error.Message != "Typed revolution cut requires a solid one-direction sweep") throw;
                    continue;
                }
                string expected = manager.ExpectCut ? "Create typed revolution cut with FeatureRevolveCut2" : "Create typed revolution";
                if (!fail || error.Message != expected || !error.Data.Contains("revolution_probe")) throw;
            }
            if (!manager.Called) throw new InvalidOperationException("feature manager not called");
        }
        Console.WriteLine("boss selection, scoped cuts and failure receipts passed for eight cases");
    }
}
