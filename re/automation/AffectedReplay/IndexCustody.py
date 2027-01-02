from hashlib import sha256
from pathlib import Path

from NativeAcceptance.Records import ReadBytes


def IndexCustody(index):
    parked=[]
    for run,pins in index['sources'].items():
        try:
            root=Path(run).resolve(strict=True)
            for name,key in (('AuthoringPlan.json','plan'),('CatalogueResult.json','result')):
                if sha256(ReadBytes(root/name)).hexdigest()!=pins[key]:
                    raise ValueError('campaign sources changed during case selection')
        except (ValueError,OSError) as error:
            parked.append(dict(run=run,reason=str(error)))
    return parked
