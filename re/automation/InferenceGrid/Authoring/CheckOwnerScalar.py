import json
from pathlib import Path
import sys


def main():
    directory = Path(sys.argv[1])
    if not directory.is_absolute() or directory.resolve(strict=True) != directory:
        raise ValueError("invalid scalar selector")
    sys.path[:0] = [str(directory), str(directory.parent), str(directory.parents[2])]
    from VerifyRules import CheckScalarBinding, CheckScalar, ScalarExclusion

    request = json.load(sys.stdin)
    scalar = ScalarExclusion(Path(request["store"]), request["store_sha256"],
                             Path(request["seal"]), request["seal_sha256"])
    CheckScalarBinding(request["record"], scalar)
    CheckScalar(scalar)
    print("verified")


if __name__ == "__main__":
    main()
