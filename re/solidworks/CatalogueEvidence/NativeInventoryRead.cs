using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public static class NativeInventoryRead
{
    static void Features(IFeature feature, int parent, int depth, bool subfeature, List<object> rows)
    {
        if (depth > 128) throw new InvalidOperationException("Native feature depth exceeded");
        while (feature != null) {
            if (rows.Count >= 4096) throw new InvalidOperationException("Native feature count exceeded");
            int index = rows.Count;
            rows.Add(new Dictionary<string,object> {{"index",index},{"parent",parent},{"depth",depth},
                {"name",feature.Name},{"type",feature.GetTypeName2()}});
            Features(feature.GetFirstSubFeature() as IFeature,index,depth+1,true,rows);
            feature = (subfeature ? feature.GetNextSubFeature() : feature.GetNextFeature()) as IFeature;
        }
    }

    static void Tree(ITreeControlItem node, int parent, int depth, List<object> rows)
    {
        if (depth > 128) throw new InvalidOperationException("Native UI depth exceeded");
        while (node != null) {
            if (rows.Count >= 4096) throw new InvalidOperationException("Native UI count exceeded");
            int index = rows.Count;
            var row = new Dictionary<string,object> {{"index",index},{"parent",parent},{"depth",depth},
                {"text",node.Text},{"object_type",node.ObjectType}};
            var feature = node.Object as IFeature;
            if (feature != null) { row["feature_name"]=feature.Name; row["feature_type"]=feature.GetTypeName2(); }
            rows.Add(row);
            Tree(node.GetFirstChild() as ITreeControlItem,index,depth+1,rows);
            node=node.GetNext() as ITreeControlItem;
        }
    }

    public static Dictionary<string,object> Read(Process process, string executable, string source)
    {
        var result = new Dictionary<string,object>();
        ISldWorks application=null;
        try {
            application=SolidOwner.AttachOwned(process,executable,120);
            if (application.GetDocumentCount()!=0) throw new InvalidOperationException("Owned application is not empty");
            application.UserControlBackground=true;
            if (!application.UserControlBackground) throw new InvalidOperationException("Background lifetime unavailable");
            application.Visible=true;
            int errors=0,warnings=0;
            var document=application.OpenDoc6(source,1,3,"",ref errors,ref warnings);
            result["open_errors"]=errors;
            result["open_warnings"]=warnings;
            if (document==null || errors!=0 || !document.IsOpenedReadOnly() || application.GetDocumentCount()!=1)
                throw new InvalidOperationException("Read-only source open failed");
            result["document_retained_open"]=true;
            var rows=new List<object>();
            Features(document.FirstFeature() as IFeature,-1,0,false,rows);
            result["features"]=rows;
            var panes=new Dictionary<string,object>();
            result["feature_manager_panes"]=panes;
            for (int pane=0;pane<=1;pane++) {
                rows=new List<object>();
                var root=document.FeatureManager.GetFeatureTreeRootItem2(pane) as ITreeControlItem;
                panes[pane.ToString()]=new Dictionary<string,object> {{"root_available",root!=null},{"nodes",rows}};
                Tree(root,-1,0,rows);
            }
            var configurations=new List<object>();
            result["configurations"]=configurations;
            var part=document as IPartDoc;
            if (part==null) throw new InvalidOperationException("Source is not a part");
            var names=document.GetConfigurationNames() as string[];
            if (names==null) throw new InvalidOperationException("Configuration names unavailable");
            foreach (string name in names) {
                var exploded=part.GetExplodedViewNames(name) as string[];
                configurations.Add(new Dictionary<string,object> {{"name",name},
                    {"exploded_view_count",part.GetExplodedViewCount(name)},
                    {"exploded_view_names",exploded ?? new string[0]}});
            }
        } catch (COMException error) { result["failure"]=error.ToString(); }
        catch (InvalidOperationException error) { result["failure"]=error.ToString(); }
        catch (ExternalException error) { result["failure"]=error.ToString(); }
        catch (InvalidComObjectException error) { result["failure"]=error.ToString(); }
        catch (ArgumentException error) { result["failure"]=error.ToString(); }
        finally {
            if (application!=null) {
                try { Marshal.FinalReleaseComObject(application); }
                catch (COMException error) { result["reference_release_error"]=error.Message; }
                catch (ExternalException error) { result["reference_release_error"]=error.Message; }
                catch (InvalidComObjectException error) { result["reference_release_error"]=error.Message; }
                catch (ArgumentException error) { result["reference_release_error"]=error.Message; }
            }
        }
        return result;
    }
}
