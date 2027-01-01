import json
from pathlib import Path

from AffectedReplay.AcceptedJob import AcceptedJob, JobRow
from InferenceGrid.Authoring.ReadNative import ReadBundle
from InferenceGrid.Authoring.ReplayRetained import Object
from Records import digest


def CaseEvidence(run, identity, sample, history, mode):
    store = Path(run).resolve(strict=True) / 'Store'
    decoder = next(job for job in history['jobs'] if job['kind']=='catalogue.decode')
    row, spec = JobRow(store, decoder)
    capture_id = spec['inputs']['native.accepted']['dependency']
    capture = next(job for job in history['jobs'] if job['id']==capture_id)
    _, _, accepted = AcceptedJob(store, capture)
    records=accepted['result']['records']
    if spec['options']['application']!=sample['application'] or records.get('application',sample['application'])!=sample['application']:
        raise ValueError('capture and decoder format declarations differ')
    proof=records.get('cases',{}).get(identity,{}) if 'cases' in records else records
    case_bound='case' in proof
    if case_bound and proof['case']!={k:v for k,v in sample['case'].items() if k!='id'}:
        raise ValueError('native capture case differs from campaign applicability')
    manifest = accepted['output_artifacts']
    sources = {}
    for role, selector in spec['inputs'].items():
        if not isinstance(selector,dict) or selector.get('dependency')!=capture_id or 'artifact' not in selector:
            continue
        artifact = selector['artifact']
        if role!='bundle' and not role.startswith('native.'):
            continue
        if role=='native.report':
            continue
        descriptor=manifest[artifact]
        content=Object(store,descriptor['sha256'],256*1024*1024)
        if len(content)!=descriptor['size_bytes']:
            raise ValueError('retained capture artifact size differs')
        if role=='bundle':
            records=accepted['result']['records']
            expected=records['bundles'][artifact] if 'bundles' in records else records['archives']
            sources.update({name:entry['sha256'] for name,entry in expected.items()})
            ReadBundle(content,expected)
        else:
            sources[role]=descriptor['sha256']
    if not sources:
        raise ValueError('no accepted native source artifacts')
    reports=[]
    if row['state']=='completed':
        _, _, original=AcceptedJob(store, decoder)
        reports=original['result']['records'].get('samples',[])
    if not isinstance(reports,list) or any(not isinstance(report,dict) for report in reports):
        raise ValueError('invalid retained decoder observations')
    if any(report.get('source_sha256') not in set(sources.values()) for report in reports):
        raise ValueError('decoder observations differ from retained native inputs')
    issues=[issue for report in reports for issue in report.get('unresolved',[])]
    if any(not isinstance(issue,dict) for issue in issues):
        raise ValueError('invalid unresolved observation')
    resolved_read=(row['state']=='completed' and len(reports)==len(sources)
        and {report.get('file') for report in reports}==set(sources)
        and all(report.get('source_sha256')==sources[report['file']] and report.get('status')=='read'
                and not report.get('unresolved') for report in reports))
    diagnostics=sorted({str(item[field]) for item in [*issues,*reports] for field in ('reason','diagnostic') if item.get(field)})
    capabilities=sorted({str(issue['missing_capability']) for issue in issues if issue.get('missing_capability')})
    categories=sorted({str(issue['record_category']) for issue in issues if issue.get('record_category')})
    versions=sorted({str(report['format_version']) for report in reports if report.get('format_version') is not None})
    unknown_axes=[]
    if any((not report.get('reason') and not report.get('diagnostic') and not report.get('unresolved'))
           or any(not issue.get('reason') and not issue.get('diagnostic') for issue in report.get('unresolved',[]))
           for report in reports):
        unknown_axes.append('diagnostic')
    for axis,field in (('version','format_version'),('record_category','record_category'),('missing_capability','missing_capability')):
        if axis=='version':
            unknown=any(report.get(field) is None for report in reports)
        else:
            unknown=any(not report.get('unresolved') or any(not issue.get(field) for issue in report['unresolved']) for report in reports)
        if unknown:
            unknown_axes.append(axis)
    kind=sample['case'].get('document_kind','part')
    formats={'solidworks':{'part':'solidworks.sldprt','assembly':'solidworks.sldasm','drawing':'solidworks.slddrw'},
             'fusion':{'part':'fusion.f3d','assembly':'fusion.f3d'}}
    source_format=formats[sample['application']].get(kind,'unknown')
    modes={str(sample['case'].get('recipe','unknown')),str(mode)}
    modes.update(str(key)+'='+str(value) for key,value in sample['case'].get('options',{}).items()
                 if isinstance(value,(str,int,float,bool)))
    return dict(case_key=digest(dict(application=sample['application'],sources=sources,definition={k:v for k,v in spec.items() if k not in {'id','tool_version'}})),
                sample_definition=sample,mode=mode,
                run=str(Path(run).resolve()),sample=identity,source_sha256=sources,capture=capture,decoder=decoder,
                definition=spec,axes=dict(format=sorted({sample['application'],source_format}),version=versions,record_category=categories,
                    feature_mode=sorted(modes) if case_bound else [],
                    diagnostic=diagnostics,missing_capability=capabilities),
                status='decode_unresolved' if history['status']=='read' and not resolved_read else history['status'],
                campaign_status=history['status'],resolved_read=resolved_read,decoder_state=row['state'],unknown_axes=unknown_axes,
                selection_unknown=not case_bound or not reports or any(report.get('status')=='unsupported' for report in reports),
                qualification=dict(native_verified_recorded=history.get('native_verified'),native_acceptance='not_established'))
