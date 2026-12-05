import argparse,copy,hashlib,json,sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'re/automation'))
from CaptureTools.Catalogue.Recipes.CompileRecipe import CompileRecipe
from CaptureTools.Catalogue.SolidWorks.CheckProfile import CheckProfile
from CaptureTools.Catalogue.SolidWorks.CheckProgramShape import CheckProgramShape


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rejected(case,reading):
    try:
        CheckProfile(case,reading)
    except ValueError:
        return True
    return False


def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--input',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    assert not args.output.exists(),'output receipt must be unused'
    before=digest(args.input)
    data=json.loads(args.input.read_bytes())
    assert data['native_source']=='823aa31e5323b0ed44e83c7c775b04c20f20c8d4'
    assert data['original_native_verified']==0
    rows=data['hole_profiles'];assert len(rows)==48
    profiles=[];whole=[];findings=[];admitted=0
    for index,row in enumerate(rows):
        case=CompileRecipe(row['case']);reading=row['observed']
        try:
            CheckProfile(case,reading)
            profiles.append({'index':index,'label':row['label'],'diameter_mm':case['parameters']['diameter_mm'],'variant':case['options']['variant'],'conditional_profile_verified':True})
        except ValueError as error:
            findings.append({'index':index,'stage':'profile','error':str(error)})
        try:
            CheckProgramShape(case,reading)
            admitted+=1
            findings.append({'index':index,'stage':'whole native','error':'old receipt was incorrectly admitted without new body scope evidence'})
        except ValueError as error:
            whole.append({'index':index,'rejection':str(error)})
            if str(error)!='SOLIDWORKS simple hole lacks its explicit affected body witness':
                findings.append({'index':index,'stage':'whole native','error':str(error)})
    control=data['extrusion_control'];controlcase=CompileRecipe(control['case'])
    CheckProfile(controlcase,control['observed'])
    first=rows[0];firstcase=CompileRecipe(first['case']);negative=[]
    for fault in ['region','boolean region','float region','area','center','radius','open contour','contour owner']:
        reading=copy.deepcopy(first['observed']);sketch=next(x for x in reading['sketches'] if x['name']=='RecipeProfile')
        if fault=='region':sketch['region_count']=2
        elif fault=='boolean region':sketch['region_count']=True
        elif fault=='float region':sketch['region_count']=1.0
        elif fault=='area':sketch['section_area_mm2']*=1.01
        elif fault=='center':sketch['entities'][0]['center_world_mm'][0]+=1
        elif fault=='radius':sketch['entities'][0]['radius_mm']+=.5
        elif fault=='open contour':sketch['contours'][0]['closed']=False
        else:sketch['contours'][0]['segments'][0]['id']=[-1,-1]
        refused=rejected(firstcase,reading);negative.append({'fault':fault,'refused':refused})
        if not refused:findings.append({'stage':'tamper','error':fault})
    wrong=copy.deepcopy(control['observed']);next(x for x in wrong['sketches'] if x['name']=='RecipeProfile')['region_count']=1
    refused=rejected(controlcase,wrong);negative.append({'fault':'extrusion cannot use hole region count','refused':refused})
    if not refused:findings.append({'stage':'extrusion tamper','error':'one region incorrectly accepted'})
    assert digest(args.input)==before,'retained input changed'
    receipt={'schema':1,'native_source':data['native_source'],'original_native_verified':0,'input_sha256':before,'hole_profiles_verified':len(profiles),'extrusion_two_region_controls':1,'tamper_controls':negative,'whole_native_rejections':whole,'old_whole_native_admitted':admitted,'native_oracle_used':False,'original_native_verdicts_changed':False,'profiles':profiles,'sources':{str(p.relative_to(ROOT)):digest(p) for p in [ROOT/'re/automation/CaptureTools/Catalogue/SolidWorks/CheckProfile.py',ROOT/'re/automation/CaptureTools/Catalogue/SolidWorks/CheckFaceLoop.py',ROOT/'re/automation/CaptureTools/Catalogue/SolidWorks/CheckHole.py',Path(__file__)]},'findings':findings}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'conditional_profiles':len(profiles),'extrusion_controls':1,'tamper_refusals':sum(x['refused'] for x in negative),'old_native_admitted':admitted,'findings':findings}))
    if findings:raise SystemExit(1)


if __name__=='__main__':main()
