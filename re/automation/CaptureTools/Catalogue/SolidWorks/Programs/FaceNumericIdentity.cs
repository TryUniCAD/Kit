// SPDX-License-Identifier: MIT
using System;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;

public sealed partial class SolidWorksCapture
{
    static object FaceNumericIdentity(IFace2 Face)
    {
        if(Face==null) return Row("status","unavailable");
        try {
            return Row("status","observed","face_id",Face.GetFaceId(),"feature_id",Face.GetFeatureId());
        } catch(COMException) {
            return Row("status","unavailable");
        } catch(InvalidComObjectException) {
            return Row("status","unavailable");
        } catch(InvalidCastException) {
            return Row("status","unavailable");
        }
    }
}
