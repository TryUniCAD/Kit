import json
import pathlib
import tempfile

from CheckBundleOps import Fixture
from CheckSeedCoverage import populate


def check(directory):
    fixture=Fixture(directory,'RoutineInstallRefusal')
    populate(fixture)
    baseline=fixture.runtime_bytes()
    for attempt in ('missing','wrong-candidate','missing-native-evidence'):
        receipt=fixture.stage/'RoutineAccepted.json'
        if attempt=='wrong-candidate':
            receipt.write_text(json.dumps({'candidate':'0'*40}))
        if attempt=='missing-native-evidence':
            receipt.write_text(json.dumps({'candidate':fixture.ops.MANIFEST['candidate_pin']}))
        try:
            fixture.ops.install()
        except (FileNotFoundError,ValueError) as error:
            if attempt=='missing' and 'RoutineAccepted.json' not in str(error):
                raise
            if attempt=='wrong-candidate' and 'different candidate' not in str(error):
                raise
            print(attempt, type(error).__name__, str(error))
        else:
            raise RuntimeError('install accepted invalid routine evidence')
        if fixture.runtime_bytes()!=baseline or (fixture.stage/'InstalledArchive').exists():
            raise RuntimeError('install mutated runtime before evidence validation')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as temp:
        check(pathlib.Path(temp))
