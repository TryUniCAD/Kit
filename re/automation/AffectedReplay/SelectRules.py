from Records import digest


AXES = {'format','version','record_category','feature_mode','diagnostic','missing_capability'}


def SelectRules(index, rules):
    if not isinstance(rules,list) or not rules:
        raise ValueError('supply a nonempty rule applicability roster')
    selected={}
    for rule in rules:
        if set(rule) != {'id','applicability'} or not isinstance(rule['id'],str) or not rule['id']:
            raise ValueError('rule requires its stable identity and explicit applicability')
        axes=rule['applicability']
        if not isinstance(axes,dict) or not axes or set(axes)-AXES:
            raise ValueError('unknown or empty rule applicability axes')
        if any(not isinstance(values,list) or not values or any(not isinstance(v,str) or not v for v in values) for values in axes.values()):
            raise ValueError('applicability axes require nonempty string lists')
        for case in index['cases']:
            reasons=[]
            for axis, values in sorted(axes.items()):
                observed=case['axes'][axis]
                missing_options=[value for value in values if '=' in value
                                 and not any(item.startswith(value.split('=',1)[0]+'=') for item in observed)] if axis=='feature_mode' else []
                overlap=sorted(set(observed)&set(values))
                if overlap:
                    reasons.append(dict(axis=axis,basis='recorded_match',values=overlap))
                elif missing_options or not observed or axis in case['unknown_axes'] or (case['selection_unknown'] and axis not in {'format','feature_mode'}):
                    reasons.append(dict(axis=axis,basis='unknown_selected_conservatively',values=observed,missing_options=missing_options))
                else:
                    break
            else:
                key=case['case_key']
                entry=selected.setdefault(key,dict(case=case,reasons=[]))
                explanation=dict(sample=case['sample'],rule_id=rule['id'],rule_sha256=digest(rule),axes=reasons)
                if explanation not in entry['reasons']:
                    entry['reasons'].append(explanation)
    return list(selected.values())
