using System;
using System.IO;
using System.Collections.Generic;
using System.Globalization;
using System.Threading;
using System.Web.Script.Serialization;
using System.Reflection;

public static class NumericReplay
{
    public static void Main(string[] Args)
    {
        Thread.CurrentThread.CurrentCulture = CultureInfo.GetCultureInfo(Args[2]);
#if LEGACY
        var Json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
#elif CAPTURE
        var Json = (CaptureJson)typeof(SolidWorksCapture).GetField("Json", BindingFlags.NonPublic | BindingFlags.Static).GetValue(null);
#else
        var Json = new CaptureJson();
#endif
        var Input = Json.Deserialize<Dictionary<string, object>>(File.ReadAllText(Args[0]));
        if (!Input.ContainsKey("values")) {
            File.WriteAllText(Args[1], Json.Serialize(Json.Deserialize<Dictionary<string, object>>(Json.Serialize(Input))));
            return;
        }
        var Values = (System.Collections.IEnumerable)Input["values"];
        var Recorded = new List<object>();
        var Bits = new List<string>();
        foreach (var Value in Values) {
#if CAPTURE
            double Number = (double)typeof(SolidWorksCapture).GetMethod("NumberValue", BindingFlags.NonPublic | BindingFlags.Static)
                .Invoke(null, new object[] { new Dictionary<string, object> { { "value", Value } }, "value" });
#else
            double Number = Convert.ToDouble(Value, CultureInfo.InvariantCulture);
#endif
            Bits.Add(BitConverter.DoubleToInt64Bits(Number).ToString("x16"));
            Recorded.Add(new Dictionary<string, object> { { "value", Number } });
        }
        var Row = new Dictionary<string, object> { { "edits", Recorded }, { "bits", Bits }, { "payload", Input["payload"] } };
#if CAPTURE
        var Write = typeof(SolidWorksCapture).GetMethod("Write", BindingFlags.NonPublic | BindingFlags.Static);
        Write.Invoke(null, new object[] { Args[1], Row });
        string First = File.ReadAllText(Args[1]);
#else
        string First = Json.Serialize(Row);
#endif
        var Reopened = Json.Deserialize<Dictionary<string, object>>(First);
#if CAPTURE
        Write.Invoke(null, new object[] { Args[1], Reopened });
#else
        File.WriteAllText(Args[1], Json.Serialize(Reopened));
#endif
    }
}
