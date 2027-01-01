import re
from pathlib import Path


def SelectRetained(groups, features, clusters, Result):
    features, clusters = set(features), set(clusters)
    if any(not re.fullmatch('[0-9a-f]{64}', key) for key in clusters):
        raise ValueError('failure clusters must be recorded sha256 identities')
    if features - groups.keys():
        raise ValueError('requested feature has no retained eligible cases')
    selected, found = {}, set()
    for feature, rows in groups.items():
        if features and feature not in features:
            continue
        matches = []
        for row in rows:
            if clusters:
                run, _, _, history = row
                decode = history['jobs'][1]
                records = Result(Path(run) / 'Store', decode, 'catalogue.decode')['result']['records']
                present = {cluster for sample in records['samples'] for cluster in sample.get('failure_clusters', [])}
                overlap = clusters & present
                if not overlap:
                    continue
                found.update(overlap)
            matches.append(row)
        if matches:
            selected[feature] = matches
    if clusters - found:
        raise ValueError('requested failure cluster has no retained eligible cases')
    return selected
